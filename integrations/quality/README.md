# Quality detector tools

The execution engine exposes `check_visual_quality` and `check_audio_quality` to both Pro and Flash. These are evidence tools; no PyTorch dependency is added to the engine. The planner receives capability guidance; the Checker can read persisted checks with the read-only `read_quality_checks` tool.

## Node setup

Install FrameGuard and AudioGuard in separate directories and install each repository's dependencies in its own Python environment. Provide compatible trained checkpoints; source repositories do not distribute weights. Run one worker per detector:

```sh
/srv/frameguard/.venv/bin/python /srv/engine/integrations/quality/worker.py \
  --kind visual --repo /srv/frameguard \
  --checkpoint /srv/models/frameguard.pth --port 8071
/srv/audioguard/.venv/bin/python /srv/engine/integrations/quality/worker.py \
  --kind audio --repo /srv/audioguard \
  --checkpoint /srv/models/audioguard.pt --port 8072
```

Set these in the execution engine's local `.env` or service environment and restart its admin server before new tasks:

```dotenv
FRAMEGUARD_URL=http://127.0.0.1:8071
AUDIOGUARD_URL=http://127.0.0.1:8072
```

Workers bind loopback by default, load weights once, use one CPU thread by default, and allow one in-flight analysis each. Busy workers return 503. Retry analysis rather than repeating device operations. Use a process supervisor for Linux deployment. No API keys or node tokens are needed. Do not publish workers on the Internet.

Workers use the repository's checkpoint-compatible preprocessing. Both are offline inference paths; AudioGuard's historical per-clip-normalized checkpoint is not silently used as a streaming model. Worker requests are bounded to 32 MiB and contain media bytes, never arbitrary file paths or shell commands. `/health` reports the weight digest and policy.

## Per-execution selection

`POST /api/run` accepts `quality_tools: ["visual", "audio"]`; `[]` disables both. Omission retains standalone engine behavior (tools configured by node URLs). Each child process receives its own selection, so concurrent devices do not share mutable inference state. Kraken freezes this list in the batch definition and passes it through execution commands.

Tool parameters express the testing intent and anomaly categories, not model URLs, weights, or thresholds. A natural-language case can say: “Play the sample and verify there is no black screen or unexpected audio interruption.”

- Visual: `source=screenshot` captures original pixels before action overlays; `source=recording` analyzes a requested interval.
- Audio: analyzes an existing recording's actual audio track. No usable track is an error, not proof of silent playback.
- **Times are relative to execution session start**, matching the session history. A request must span 0–60 seconds; longer checks are split into bounded intervals after each has finished capturing.
- Continuous recording must be enabled before the relevant actions (the existing video-recording option). Tools do not retroactively manufacture missing recordings.
- Quality extraction is separate from the general video analyzer: native dimensions, no synthetic black gap fill, lossless audio re-encoding. Rotations/restarts crossing segment boundaries are inconclusive and require separate continuous segments. Frame extraction still involves video re-encoding; do not equate every codec artifact with a device rendering failure.
- FrameGuard inspects samples (default 0.2 s, maximum 300 samples). It returns anomaly sample times, not invented continuous durations; sub-interval faults can be missed. It uses per-frame predictions, not the video's majority label.
- AudioGuard returns detected anomaly intervals. Internal capture measures the digital audio chain, not physical speaker quality; external microphones/channel-to-SN assignment are not implemented here.

## Verdict and evidence

`status` describes analysis execution, independently of `verdict`. The default `advisory` policy always yields `inconclusive`, including when no selected anomaly is found. Use `--enforce` only after independent data validation and threshold calibration. Under enforced policy, complete analyzed samples with events are `failed`, without events `passed`; these are bounded observations, not proof outside the sampled interval. Match them against the case's expected state; intentional black/silent intervals must not be treated as failures.

The final Checker is instructed to require recorded evidence for explicit quality expectations, match the full requested interval, and reject missing/advisory/incomplete checks as proof of PASS. This is evidence guidance in the existing agent judgment loop, **not a deterministic natural-language requirement parser or a guarantee that an LLM always invokes a tool**. The platform records individual quality verdicts separately from the engine's final functional verdict.

Results are atomically saved under `<session>/quality/<check-id>.json`, media under its SHA-256 digest. Results include criterion, model SHA-256, policy, threshold, capture interval, sampling interval, events and step association. API:

- `GET /api/sessions/{session_id}/quality`
- `GET /api/sessions/{session_id}/quality/media/{digest}`

Kraken uploads both to the control plane, tied to an accepted physical execution command. Historical reports retain their original model/check data. The report shows original screenshots, playable clips, anomaly time navigation and the separate effect verdict.

## Verification

Unit tests: `tests/unit/tools/test_quality_tool.py` cover shared declarations, advisory/enforced semantics, invalid intervals, missing recordings, incomplete coverage, persistence and selection isolation. Task, agent and tool-manifest regressions also apply. Synthetic media + real checkpoints verify the integration path only; they are not a real-device accuracy benchmark.
