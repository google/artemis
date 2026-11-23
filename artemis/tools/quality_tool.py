"""Quality detectors as evidence-producing tools, shared by Pro and Flash.

No ML runtime is imported here. Node-local workers own model weights and policy.
"""

from __future__ import annotations

import asyncio
import hashlib
import json
import os
from pathlib import Path
import time
from typing import Literal
from uuid import uuid4

import httpx
from pydantic import BaseModel, Field, model_validator

from artemis.tools.base import ArtemisTool

QUALITY_TOOL_NAMES = frozenset({"check_visual_quality", "check_audio_quality"})
MAX_MEDIA_BYTES = 32 * 1024 * 1024


class VisualQualityArgs(BaseModel):
    source: Literal["screenshot", "recording"] = "screenshot"
    purpose: str = Field(
        min_length=1,
        max_length=800,
        description="The case expectation being checked; explain intentional black/silent intervals.",
    )
    checks: list[str] = Field(
        min_length=1,
        max_length=10,
        description="Required anomaly classes. Unsupported classes are inconclusive, never silently ignored.",
    )
    start_seconds: float = Field(default=0, ge=0, allow_inf_nan=False)
    end_seconds: float = Field(
        default=0,
        ge=0,
        allow_inf_nan=False,
        description="Session-relative end time. Recording ranges must be positive and at most 60 seconds; split longer checks.",
    )

    @model_validator(mode="after")
    def range_valid(self):
        if self.source == "recording" and not 0 < self.end_seconds - self.start_seconds <= 60:
            raise ValueError("Recording range must be positive and at most 60 seconds")
        return self


class AudioQualityArgs(BaseModel):
    purpose: str = Field(
        min_length=1,
        max_length=800,
        description="Expected audible content during this interval. Do not request silence_loss during intentional silence.",
    )
    checks: list[str] = Field(min_length=1, max_length=7)
    start_seconds: float = Field(ge=0, allow_inf_nan=False)
    end_seconds: float = Field(ge=0, allow_inf_nan=False)

    @model_validator(mode="after")
    def range_valid(self):
        if not 0 < self.end_seconds - self.start_seconds <= 60:
            raise ValueError("Recording range must be positive and at most 60 seconds")
        return self


def quality_directory(ctx) -> Path:
    engine = getattr(ctx, "data_engine", None)
    if engine is None or not engine.current_session_id:
        raise ValueError("An active evidence session is required")
    directory = Path(engine.base_dir) / "quality"
    directory.mkdir(parents=True, exist_ok=True)
    return directory


def read_quality_results(directory: Path) -> list[dict]:
    if not directory.is_dir():
        return []
    return sorted(
        [json.loads(p.read_text()) for p in directory.glob("*.json")], key=lambda r: r["created_at"]
    )[:200]


def configured_quality_tools():
    selected = json.loads(os.getenv("ARTEMIS_QUALITY_TOOLS", '["visual", "audio"]'))
    return [
        tool
        for tool in QUALITY_TOOLS
        if tool.kind in selected and os.getenv(tool.env_name, "").strip()
    ]


def quality_guidance() -> str:
    names = [t.name for t in configured_quality_tools()]
    if not names:
        return ""
    return (
        "\nQuality tools available: " + ", ".join(names) + ". "
        "For explicit visual/audio technical quality expectations, plan and execute these checks. "
        "Use original screenshots or the existing continuous recording; times are relative to the execution session start. "
        "Check after the required media interval has elapsed, in ranges <=60 seconds, covering the full required interval. "
        "A screenshot cannot prove absence of a transient fault over time. Select supported anomaly classes from tool descriptions. "
        "Do not substitute UI observation for an explicit audio quality check. "
        "An unavailable/error result, missing audio, unsampled intervals, or advisory policy cannot establish PASS. "
        "Record the result ID and covered interval in the check evidence. "
        "Exclude intentional black/silent intervals only when justified by the case. "
        "Model scores are detector outputs, not calibrated certainty or proof of product failure."
    )


class QualityTool(ArtemisTool):
    def __init__(self, kind):
        self.kind = kind
        self.env_name = "FRAMEGUARD_URL" if kind == "visual" else "AUDIOGUARD_URL"
        classes = (
            "screen_corruption, black_screen, green_screen, blocking_artifact, mosaic, color_space_error"
            if kind == "visual"
            else "noise, harsh, clip_intermittent, distortion, hum, silence_loss, loudness_anomaly"
        )
        super().__init__(
            name=f"check_{kind}_quality",
            args_schema=VisualQualityArgs if kind == "visual" else AudioQualityArgs,
            description=f"[QUALITY] Check technical {kind} defects with a trained detector. Classes: {classes}. "
            "Returns persisted evidence, model identity, covered interval and advisory/enforced verdict. "
            "Call after capture; missing recording/audio/configuration is inconclusive. "
            "Video sampling cannot rule out defects shorter than its sampling interval. No content understanding or AV-sync measurement.",
            category="perception",
        )

    async def execute(self, driver=None, ctx=None, state=None, **kwargs):
        args = self.args_schema.model_validate(kwargs)
        directory = quality_directory(ctx)
        if len(list(directory.glob("*.json"))) >= 200:
            raise ValueError("Quality evidence limit reached (200 checks)")
        result = dict(
            id=uuid4().hex,
            tool=self.name,
            criterion=args.purpose,
            status="unavailable",
            verdict="inconclusive",
            detector="FrameGuard" if self.kind == "visual" else "AudioGuard",
            model_sha256="",
            policy="advisory",
            checks=args.checks,
            events=[],
            reason="",
            evidence_digest=None,
            evidence_type=None,
            start_seconds=args.start_seconds,
            end_seconds=args.end_seconds,
            sample_interval_seconds=None,
            step_number=getattr(getattr(ctx, "data_engine", None), "current_step_number", None),
            created_at=time.time(),
        )
        try:
            endpoint = os.getenv(self.env_name, "").strip()
            if not endpoint:
                raise ValueError(f"{self.kind} detector is not configured")
            if self.kind == "visual" and args.source == "screenshot":
                # This is the original capture, before instruction overlays.
                if driver is not None:
                    media = (await driver.get_screen_data(skip_settling=True)).screenshot_bytes
                elif state and state.latest_screenshot:
                    media = Path(state.latest_screenshot).read_bytes()
                else:
                    raise ValueError("No original screenshot available")
                from io import BytesIO
                from PIL import Image

                buf = BytesIO()
                with Image.open(BytesIO(media)) as image:
                    image.convert("RGB").save(buf, "JPEG", quality=95)
                media, media_type = buf.getvalue(), "image/jpeg"
            else:
                from artemis.controllers.controller_factory import get_controller

                segment = await get_controller(ctx).extract_quality_segment(
                    args.start_seconds, args.end_seconds
                )
                if not segment.success or not segment.video_path:
                    raise ValueError(
                        segment.message or "No recording available for requested interval"
                    )
                path = Path(segment.video_path)
                try:
                    if path.stat().st_size > MAX_MEDIA_BYTES:
                        raise ValueError("Recording exceeds 32 MiB; request a shorter interval")
                    media, media_type = path.read_bytes(), "video/mp4"
                finally:
                    path.unlink(missing_ok=True)
                    path.parent.rmdir()
            if not media or len(media) > MAX_MEDIA_BYTES:
                raise ValueError("Empty media or media exceeds 32 MiB")
            digest = hashlib.sha256(media).hexdigest()
            asset = directory / digest
            if not asset.exists():
                asset.write_bytes(media)
            result.update(evidence_digest=digest, evidence_type=media_type)
            async with httpx.AsyncClient(timeout=120, trust_env=False) as client:
                response = await client.post(
                    endpoint.rstrip("/") + "/detect",
                    content=media,
                    params={"checks": ",".join(args.checks), "kind": self.kind},
                    headers={"Content-Type": media_type},
                )
                if response.status_code == 422:
                    raise ValueError(
                        str(response.json().get("error", "Detector rejected media"))[:600]
                    )
                response.raise_for_status()
                body = response.json()
            # Strict normalized worker envelope. Do not trust a response's claimed verdict.
            from artemis.tools.quality_types import DetectorResult

            detection = DetectorResult.model_validate(body)
            if detection.detector != result["detector"] or set(detection.checks) != set(
                args.checks
            ):
                raise ValueError("Detector response does not match this request")
            result.update(detection.model_dump())
            if self.kind == "audio" or args.source == "recording":
                if abs(detection.analyzed_seconds - (args.end_seconds - args.start_seconds)) > 0.5:
                    result.update(
                        status="inconclusive",
                        reason="Requested media interval was not fully analyzed",
                    )
            if any(
                event.kind not in args.checks
                or event.end_seconds > detection.analyzed_seconds + 0.5
                for event in detection.events
            ):
                raise ValueError("Detector returned invalid event labels or time bounds")
            if result["status"] == "completed" and detection.policy == "enforced":
                result["verdict"] = "failed" if detection.events else "passed"
            else:
                result["verdict"] = "inconclusive"
        except asyncio.CancelledError:
            result.update(status="error", reason="Detection cancelled; no conclusion")
            _save(directory, result)
            raise
        except Exception as exc:
            # Do not expose endpoint URLs/credentials in network exceptions.
            reason = str(exc) if isinstance(exc, ValueError) else type(exc).__name__
            result.update(status="error", reason=reason[:600])
        _save(directory, result)
        return result


def _save(directory, result):
    target = directory / f"{result['id']}.json"
    temporary = target.with_suffix(".tmp")
    temporary.write_text(json.dumps(result, ensure_ascii=False))
    temporary.replace(target)


QUALITY_TOOLS = [QualityTool("visual"), QualityTool("audio")]
