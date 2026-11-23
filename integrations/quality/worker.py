"""Run with the detector repository's Python; no engine imports or model copies.

One model per process, bounded single-flight inference. POST /detect accepts media
bytes, never caller-controlled paths, commands or checkpoint locations.
"""

from __future__ import annotations
import argparse
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
from urllib.parse import parse_qs, urlparse

MAX_BYTES = 32 * 1024 * 1024


class Detector:
    def __init__(self, args):
        sys.path.insert(0, str(Path(args.repo).resolve()))
        import torch

        torch.set_num_threads(args.threads)
        self.args = args
        self.sha = hashlib.sha256(Path(args.checkpoint).read_bytes()).hexdigest()
        self.device = torch.device("cpu")
        if args.kind == "visual":
            from src.predict import config_for_checkpoint, load_model, build_inference_transform

            config = config_for_checkpoint(args.checkpoint, None)
            self.model = load_model(args.checkpoint, config, self.device)
            self.transform = build_inference_transform(
                tuple(config.data.image_size),
                tuple(config.data.mean),
                tuple(config.data.std),
                bool(getattr(config.data, "letterbox", False)),
            )
            names = config.model.class_names
            if hasattr(names, "_data"):
                names = names._data
            self.names = {int(k): v for k, v in names.items()}
            self.classes = set(self.names.values()) - {"normal"}
        else:
            from src.inference.offline import load_checkpoint

            self.config, self.model, self.thresholds, self.clip_thresholds = load_checkpoint(
                args.checkpoint, self.device
            )
            self.classes = set(self.config["classes"])

    def detect(self, media, media_type, checks):
        if not checks or set(checks) - self.classes:
            raise ValueError(
                "Unsupported or empty checks: " + ",".join(sorted(set(checks) - self.classes))
            )
        result = dict(
            detector="FrameGuard" if self.args.kind == "visual" else "AudioGuard",
            status="completed",
            model_sha256=self.sha,
            policy="enforced" if self.args.enforce else "advisory",
            checks=checks,
            events=[],
            reason="Experimental model; validate on independent device samples before enforcing.",
            sample_interval_seconds=None,
            analyzed_seconds=0,
            threshold=None,
        )
        with tempfile.TemporaryDirectory(prefix="quality-") as tmp:
            path = Path(tmp) / ("input.jpg" if media_type == "image/jpeg" else "input.mp4")
            path.write_bytes(media)
            if self.args.kind == "visual":
                from src.predict import predict_image, predict_video

                if media_type == "image/jpeg":
                    frames = [
                        predict_image(
                            str(path), self.model, self.transform, self.device, self.names
                        )
                    ]
                else:
                    data = predict_video(
                        str(path),
                        self.model,
                        self.transform,
                        self.device,
                        self.names,
                        max_frames=300,
                        frame_interval_sec=self.args.interval,
                    )
                    frames = data["frame_results"]
                    from src.predict import get_video_info

                    result["analyzed_seconds"] = float(get_video_info(str(path))[2])
                    result["sample_interval_seconds"] = self.args.interval
                    if not frames:
                        raise ValueError("No decodable video frames")
                    # Sampling cap or decode gaps must not produce a clean verdict.
                    duration = result["analyzed_seconds"]
                    if (
                        duration <= 0
                        or frames[-1].get("timestamp", 0) + self.args.interval + 0.1 < duration
                    ):
                        result.update(
                            status="inconclusive",
                            reason="Video sample coverage is incomplete; use a shorter interval.",
                        )
                result["threshold"] = self.args.threshold
                for frame in frames:
                    label = frame["class_name"]
                    score = float(frame["confidence"])
                    if label in checks and score >= self.args.threshold:
                        at = float(frame.get("timestamp", 0))
                        result["events"].append(
                            dict(kind=label, start_seconds=at, end_seconds=at, score=score)
                        )
                # Single-label predictions: report sampled points, not invented continuous durations.
            else:
                if media_type != "video/mp4":
                    raise ValueError("Audio check requires a recording with an audio track")
                wav = Path(tmp) / "audio.wav"
                converted = subprocess.run(
                    [
                        "ffmpeg",
                        "-nostdin",
                        "-v",
                        "error",
                        "-i",
                        str(path),
                        "-map",
                        "0:a:0",
                        "-vn",
                        "-ac",
                        "1",
                        "-ar",
                        str(self.config["audio"]["sample_rate"]),
                        "-t",
                        "61",
                        str(wav),
                    ],
                    capture_output=True,
                    timeout=45,
                )
                if converted.returncode:
                    raise ValueError(
                        "No usable audio track; capture was unavailable, not silent playback"
                    )
                from src.inference.offline import infer_file

                data = infer_file(
                    str(wav),
                    self.config,
                    self.model,
                    self.thresholds,
                    self.device,
                    clip_thresholds=self.clip_thresholds,
                )
                result["analyzed_seconds"] = data["duration_s"]
                if data["duration_s"] <= 0 or data["duration_s"] > 60.5:
                    raise ValueError("Audio duration outside supported range")
                for segment in data["anomaly_segments"]:
                    if segment["class_name"] in checks:
                        result["events"].append(
                            dict(
                                kind=segment["class_name"],
                                start_seconds=segment["start_s"],
                                end_seconds=segment["end_s"],
                                score=None,
                            )
                        )
            if len(result["events"]) > 300:
                result.update(
                    status="inconclusive", reason="Event limit reached; inspect a shorter interval."
                )
                result["events"] = result["events"][:300]
        return result


def serve(detector, host, port):
    lock = threading.Lock()

    class Handler(BaseHTTPRequestHandler):
        def reply(self, status, data):
            payload = json.dumps(data, ensure_ascii=False, allow_nan=False).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        def do_GET(self):
            if self.path != "/health":
                return self.reply(404, {"error": "Not found"})
            self.reply(
                200,
                {
                    "kind": detector.args.kind,
                    "model_sha256": detector.sha,
                    "policy": "enforced" if detector.args.enforce else "advisory",
                },
            )

        def do_POST(self):
            parsed = urlparse(self.path)
            if parsed.path != "/detect":
                return self.reply(404, {"error": "Not found"})
            query = parse_qs(parsed.query)
            if query.get("kind", [""])[0] != detector.args.kind:
                return self.reply(422, {"error": "Wrong detector kind"})
            content_type = self.headers.get("Content-Type")
            if content_type not in {"image/jpeg", "video/mp4"}:
                return self.reply(415, {"error": "Unsupported media"})
            try:
                size = int(self.headers.get("Content-Length", "0"))
            except ValueError:
                size = 0
            if not 0 < size <= MAX_BYTES:
                return self.reply(413, {"error": "Media must be 1 byte to 32 MiB"})
            if not lock.acquire(blocking=False):
                return self.reply(
                    503, {"error": "Detector busy; retry analysis without repeating device actions"}
                )
            try:
                self.connection.settimeout(120)
                media = self.rfile.read(size)
                if len(media) != size:
                    raise ValueError("Incomplete upload")
                self.reply(
                    200,
                    detector.detect(media, content_type, query.get("checks", [""])[0].split(",")),
                )
            except Exception as exc:
                self.reply(
                    422,
                    {
                        "error": str(exc)[:500]
                        if isinstance(exc, ValueError)
                        else type(exc).__name__
                    },
                )
            finally:
                lock.release()

    ThreadingHTTPServer((host, port), Handler).serve_forever()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--kind", choices=["visual", "audio"], required=True)
    parser.add_argument("--repo", required=True)
    parser.add_argument("--checkpoint", required=True)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, required=True)
    parser.add_argument("--threads", type=int, default=1)
    parser.add_argument("--interval", type=float, default=0.2)
    parser.add_argument("--threshold", type=float, default=0.85)
    parser.add_argument(
        "--enforce",
        action="store_true",
        help="Only after independent validation and policy calibration",
    )
    args = parser.parse_args()
    if not 0 < args.interval <= 1 or not 0 <= args.threshold <= 1 or args.threads < 1:
        parser.error("Invalid interval, threshold or thread count")
    serve(Detector(args), args.host, args.port)
