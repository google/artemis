import asyncio
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock

import httpx
from PIL import Image
import pytest

from artemis.tools.quality_tool import (
    QUALITY_TOOLS,
    AudioQualityArgs,
    VisualQualityArgs,
    configured_quality_tools,
    quality_guidance,
)


@pytest.fixture
def setup(tmp_path, monkeypatch):
    monkeypatch.delenv("ARTEMIS_QUALITY_TOOLS", raising=False)
    monkeypatch.delenv("FRAMEGUARD_URL", raising=False)
    monkeypatch.delenv("AUDIOGUARD_URL", raising=False)
    image = tmp_path / "screen.png"
    Image.new("RGB", (32, 64), "black").save(image)
    ctx = SimpleNamespace(
        data_engine=SimpleNamespace(
            base_dir=tmp_path, current_session_id="fixture", current_step_number=3
        )
    )
    return ctx, SimpleNamespace(latest_screenshot=str(image))


def result(**changes):
    return dict(
        detector="FrameGuard",
        status="completed",
        model_sha256="a" * 64,
        policy="advisory",
        checks=["black_screen"],
        events=[],
        reason="fixture",
        sample_interval_seconds=None,
        analyzed_seconds=0,
        threshold=0.85,
        **changes,
    )


def mock_worker(monkeypatch, body):
    real_client = httpx.AsyncClient

    def handle(request):
        assert request.url.path == "/detect"
        assert request.headers["content-type"] == "image/jpeg"
        assert request.content.startswith(b"\xff\xd8\xff")
        return httpx.Response(200, json=body)

    monkeypatch.setenv("FRAMEGUARD_URL", "http://fixture")
    monkeypatch.setattr(
        "artemis.tools.quality_tool.httpx.AsyncClient",
        lambda **kw: real_client(transport=httpx.MockTransport(handle), **kw),
    )


@pytest.mark.asyncio
async def test_unconfigured_is_recorded_inconclusive(setup):
    ctx, state = setup
    assert not configured_quality_tools() and not quality_guidance()
    outcome = await QUALITY_TOOLS[0].execute(
        ctx=ctx, state=state, purpose="无黑屏", checks=["black_screen"]
    )
    assert outcome["verdict"] == "inconclusive"
    assert outcome["status"] == "error"
    assert (
        json.loads(next((Path(ctx.data_engine.base_dir) / "quality").glob("*.json")).read_text())
        == outcome
    )


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "policy,event,verdict",
    [
        ("advisory", False, "inconclusive"),
        ("advisory", True, "inconclusive"),
        ("enforced", False, "passed"),
        ("enforced", True, "failed"),
    ],
)
async def test_policy_evidence_and_model_identity(setup, monkeypatch, policy, event, verdict):
    ctx, state = setup
    body = result()
    body["policy"] = policy
    if event:
        body["events"] = [dict(kind="black_screen", start_seconds=0, end_seconds=0, score=0.99)]
    mock_worker(monkeypatch, body)
    outcome = await QUALITY_TOOLS[0].execute(
        ctx=ctx, state=state, purpose="无黑屏", checks=["black_screen"]
    )
    assert outcome["verdict"] == verdict
    asset = Path(ctx.data_engine.base_dir) / "quality" / outcome["evidence_digest"]
    assert hashlib.sha256(asset.read_bytes()).hexdigest() == outcome["evidence_digest"]
    assert outcome["step_number"] == 3 and outcome["model_sha256"] == "a" * 64
    assert configured_quality_tools() == [QUALITY_TOOLS[0]]


@pytest.mark.asyncio
async def test_wrong_class_or_model_cannot_pass(setup, monkeypatch):
    ctx, state = setup
    body = result()
    body.update(policy="enforced", checks=["mosaic"])
    mock_worker(monkeypatch, body)
    outcome = await QUALITY_TOOLS[0].execute(
        ctx=ctx, state=state, purpose="无黑屏", checks=["black_screen"]
    )
    assert outcome["status"] == "error" and outcome["verdict"] == "inconclusive"


@pytest.mark.parametrize(
    "schema,extra", [(AudioQualityArgs, {}), (VisualQualityArgs, {"source": "recording"})]
)
def test_bounded_intervals(schema, extra):
    for start, end in ((3, 2), (0, 61), (0, float("nan"))):
        with pytest.raises(ValueError):
            schema(
                purpose="fixture",
                checks=["black_screen"],
                start_seconds=start,
                end_seconds=end,
                **extra,
            )


def test_tool_declarations_share_schema(setup):
    ctx, _ = setup
    for tool in QUALITY_TOOLS:
        declaration = tool.to_tool_declaration()
        assert declaration.name == tool.to_langchain_tool(ctx).name
        assert set(declaration.parameters["properties"]) == set(tool.args_schema.model_fields)


@pytest.mark.asyncio
async def test_absent_recording_never_claims_audio_clean(setup, monkeypatch):
    ctx, state = setup
    monkeypatch.setenv("AUDIOGUARD_URL", "http://fixture")
    controller = SimpleNamespace(
        extract_quality_segment=AsyncMock(
            return_value=SimpleNamespace(success=False, video_path=None, message="Recording gap")
        )
    )
    monkeypatch.setattr(
        "artemis.controllers.controller_factory.get_controller", lambda _: controller
    )
    outcome = await QUALITY_TOOLS[1].execute(
        ctx=ctx,
        state=state,
        purpose="播放时无中断",
        checks=["silence_loss"],
        start_seconds=2,
        end_seconds=6,
    )
    assert outcome["verdict"] == "inconclusive" and outcome["evidence_digest"] is None


@pytest.mark.asyncio
async def test_quality_capture_rejects_gaps_and_future_intervals(tmp_path, monkeypatch):
    import time
    from artemis.controllers.unified_controller import UnifiedMobileController
    from artemis.controllers import unified_controller as module

    movie = tmp_path / "active.mkv"
    movie.write_bytes(b"fixture")
    started = time.time() - 20
    session = SimpleNamespace(
        local_video_path=movie,
        start_time=started,
        data_engine_start_time=started,
        android_segment_started_at=started + 10,
        android_segment_records=[],
    )
    controller = object.__new__(UnifiedMobileController)
    monkeypatch.setattr(controller, "_get_device_id", lambda: "fixture")
    monkeypatch.setattr(module, "get_active_session", lambda _: session)
    assert not (await controller.extract_quality_segment(0, 8)).success
    assert not (await controller.extract_quality_segment(15, 25)).success
    assert not (await controller.extract_quality_segment(-1, 3)).success


@pytest.mark.asyncio
async def test_recording_partial_coverage_cannot_pass(setup, monkeypatch, tmp_path):
    ctx, state = setup
    directory = tmp_path / "capture"
    directory.mkdir()
    movie = directory / "clip.mp4"
    movie.write_bytes(b"\x00\x00\x00\x20ftypfixture")
    controller = SimpleNamespace(
        extract_quality_segment=AsyncMock(
            return_value=SimpleNamespace(success=True, video_path=movie)
        )
    )
    monkeypatch.setattr(
        "artemis.controllers.controller_factory.get_controller", lambda _: controller
    )
    real_client = httpx.AsyncClient
    body = result()
    body.update(
        detector="AudioGuard", checks=["silence_loss"], policy="enforced", analyzed_seconds=1
    )
    monkeypatch.setenv("AUDIOGUARD_URL", "http://fixture")
    monkeypatch.setattr(
        "artemis.tools.quality_tool.httpx.AsyncClient",
        lambda **kw: real_client(
            transport=httpx.MockTransport(lambda _: httpx.Response(200, json=body)), **kw
        ),
    )
    outcome = await QUALITY_TOOLS[1].execute(
        ctx=ctx,
        state=state,
        purpose="无中断",
        checks=["silence_loss"],
        start_seconds=2,
        end_seconds=6,
    )
    assert outcome["verdict"] == "inconclusive" and outcome["status"] == "inconclusive"
    assert not directory.exists()


def test_flash_declares_tools_when_configured(setup, monkeypatch):
    from artemis.agents.flash.runner import FlashRunner

    monkeypatch.setenv("FRAMEGUARD_URL", "http://fixture")
    runner = object.__new__(FlashRunner)
    runner.ctx = SimpleNamespace(data_engine=None, execution_setup=None, actuator=None)
    names = {t.name for t in runner._get_tools()}
    assert "check_visual_quality" in names
    assert "check_audio_quality" not in names


def test_per_run_selection_does_not_enable_other_detectors(setup, monkeypatch):
    monkeypatch.setenv("FRAMEGUARD_URL", "http://fixture")
    monkeypatch.setenv("AUDIOGUARD_URL", "http://fixture")
    monkeypatch.setenv("ARTEMIS_QUALITY_TOOLS", '["audio"]')
    assert [t.kind for t in configured_quality_tools()] == ["audio"]
    monkeypatch.setenv("ARTEMIS_QUALITY_TOOLS", "[]")
    assert configured_quality_tools() == []


def test_worker_selection_is_frozen_per_launch(monkeypatch):
    from apps.admin_console.services.task_queue_service import TaskQueueService
    from artemis.runtime.adb_endpoint import AdbEndpoint, AdbTarget

    monkeypatch.setenv("ARTEMIS_QUALITY_TOOLS", '["audio"]')
    target = AdbTarget(AdbEndpoint("127.0.0.1", 5037), "fixture")
    for selected in (["visual"], [], None):
        task = {} if selected is None else {"quality_tools": selected}
        _, env = TaskQueueService._build_worker_invocation(
            task, "fixture", None, "offline fixture", "default", target
        )
        if selected is None:
            assert "ARTEMIS_QUALITY_TOOLS" not in env
        else:
            assert json.loads(env["ARTEMIS_QUALITY_TOOLS"]) == selected
    import os

    assert json.loads(os.environ["ARTEMIS_QUALITY_TOOLS"]) == ["audio"]
