import base64
import io
from unittest.mock import AsyncMock

import pytest
from PIL import Image

from artemis.context import ArtemisContext, DeviceContext, DevicePlatform
from artemis.drivers.ios import appium_driver


@pytest.fixture
def ios(monkeypatch):
    monkeypatch.setenv("IOS_UDID", "MOCK-IOS-0001")
    output = io.BytesIO()
    Image.new("RGB", (780, 1688), "blue").save(output, "PNG")
    frame = dict(
        png=base64.b64encode(output.getvalue()).decode(), width=780, height=1688, viewport="a" * 24
    )
    calls = []

    class Client:
        def attach(self):
            calls.append("attach")

        def screenshot(self):
            return frame.copy()

        def source(self):
            return '<App><Button name="settings" label="Settings" type="XCUIElementTypeButton" x="10" y="20" width="30" height="40" visible="true" enabled="true"/></App>'

        def geometry(self):
            return dict(width=390, height=844, viewport=frame["viewport"])

        def execute(self, payload):
            calls.append(payload)

        def request(self, method, path, data=None):
            calls.append((method, path, data))
            if path.endswith("is_locked"):
                return False
            return {"element-6066-11e4-a52e-4f735466cecf": "field"}

        def actions(self, actions):
            calls.append(actions)

        def mobile(self, name):
            return {"bundleId": "com.example.test"}

        def info(self):
            return {"model": "Mock iPhone"}

        def close(self):
            calls.append("close")

    monkeypatch.setattr(appium_driver, "client_for", lambda serial: Client())
    return calls, frame


@pytest.mark.asyncio
async def test_ios_driver_capture_coordinates_and_continuous_touch(ios):
    calls, frame = ios
    d = appium_driver.IOSAppiumDriver("MOCK-IOS-0001")
    screen = await d.get_screen_data()
    assert screen.platform == "ios" and screen.ui_elements[0]["bounds"] == "[20,40][80,120]"
    await d.tap(390, 844)
    assert calls[-1]["x"] == 0.5 and calls[-1]["y"] == 0.5
    await d.input_text("中文🙂")
    assert calls[-1]["text"] == "中文🙂"
    result = await d.perform_gesture(
        [
            {
                "kind": "long_press_drag",
                "start": [500, 900],
                "end": [500, 500],
                "hold_ms": 600,
                "release_delay_ms": 800,
            }
        ]
    )
    assert result["release_confirmed"] is True
    actions = calls[-1]
    assert actions[2]["duration"] == 600 and actions[-2]["duration"] == 800
    assert actions[-1]["type"] == "pointerUp"
    frame["viewport"] = "b" * 24
    with pytest.raises(RuntimeError, match="orientation"):
        await d.perform_gesture(
            [{"kind": "long_press_drag", "start": [500, 900], "end": [500, 500]}]
        )
    with pytest.raises(NotImplementedError):
        await d.execute_shell("input keyevent 3")


@pytest.mark.asyncio
async def test_sdk_ios_init_bypasses_android_and_uses_platform_driver(ios, monkeypatch):
    from artemis.drivers.factory import create_driver
    from artemis.sdk.agent import Agent
    from third_party.mobile_use.sdk.agent import AgentBase

    fail = AsyncMock(side_effect=AssertionError("Android initialization called"))
    monkeypatch.setattr(AgentBase, "init", fail)
    monkeypatch.setattr(Agent, "_prewarm_llm_connections", AsyncMock())
    from artemis.sdk.builders import Builders

    agent = Agent(
        device_serial="MOCK-IOS-0001", config=Builders.AgentConfig.build(validate_profiles=False)
    )
    await agent.init()
    assert agent._device_context.mobile_platform == DevicePlatform.IOS
    assert agent._adb_client is None and not agent._config.video_recording_tools_enabled
    ctx = ArtemisContext(device=agent._device_context)
    assert isinstance(create_driver(ctx), appium_driver.IOSAppiumDriver)
    assert not fail.called
    await agent.clean()


@pytest.mark.asyncio
async def test_ios_actuator_uses_unicode_input_without_android_clear(ios):
    from artemis.mcp.action_manifest import filter_declarations, validate_actuator
    from artemis.mcp.actuators.ios import IOSActuator

    ctx = ArtemisContext(
        device=DeviceContext(device_id="MOCK-IOS-0001", mobile_platform=DevicePlatform.IOS)
    )
    a = IOSActuator(ctx)
    validate_actuator(a)
    await a.input_text("测试", clear_exist=True)
    assert ios[0][-1]["kind"] == "text"
    declarations = [{"name": n} for n in ("click", "open_link", "run_adb_command", "manage_app")]
    assert [t["name"] for t in filter_declarations(declarations, a, "flash")] == [
        "click",
        "manage_app",
    ]


def test_ios_pool_reports_unavailable_when_session_cannot_be_verified(monkeypatch):
    from artemis.runtime.device_pool import DevicePool

    monkeypatch.setenv("IOS_UDID", "MOCK-IOS-0001")
    monkeypatch.setattr(
        appium_driver, "probe_ios", lambda serial: (_ for _ in ()).throw(RuntimeError("not ready"))
    )
    pool = DevicePool()
    monkeypatch.setattr(pool, "_enumerate_sync", lambda: None)
    assert pool.try_list_devices()[0].state == "offline"
    assert pool.validate_explicit_serial("MOCK-IOS-0001")


@pytest.mark.asyncio
async def test_ios_observation_flows_through_mcp_and_writes_evidence(ios, monkeypatch, tmp_path):
    import artemis.mcp.observation as observation
    from artemis.mcp.action_session import get_action_session
    from artemis.mcp.actuators.ios import IOSActuator

    monkeypatch.setattr(observation, "get_temp_dir", lambda name: tmp_path)
    ctx = ArtemisContext(
        device=DeviceContext(device_id="MOCK-IOS-0001", mobile_platform=DevicePlatform.IOS)
    )
    ctx.actuator = IOSActuator(ctx)
    async with ctx:
        session = await get_action_session(ctx)
        observed = await session.observe(settle_ms=0)
        assert observed.ok and observed.hierarchy_ok
        assert observed.width == 780 and observed.height == 1688
        assert observed.elements and "Settings" in observed.elements_text
        from pathlib import Path

        assert Path(observed.screenshot_path).is_file()


@pytest.mark.asyncio
async def test_ios_app_foreground_and_initial_app_scope(ios):
    from artemis.sdk.agent import Agent
    from artemis.sdk.builders import Builders
    from artemis.context import ExecutionSetup
    from third_party.mobile_use.controllers.platform_specific_commands_controller import (
        get_current_foreground_package_async,
    )

    agent = Agent(
        device_serial="MOCK-IOS-0001", config=Builders.AgentConfig.build(validate_profiles=False)
    )
    ctx = ArtemisContext(
        device=DeviceContext(device_id="MOCK-IOS-0001", mobile_platform=DevicePlatform.IOS),
        execution_setup=ExecutionSetup(),
    )
    assert await get_current_foreground_package_async(ctx) == "com.example.test"
    from types import SimpleNamespace

    task = SimpleNamespace(request=SimpleNamespace(locked_app_package="com.example.test"))
    await agent._prepare_app_lock(task, ctx)
    assert ctx.execution_setup.app_lock_status.locked_app_initial_launch_success
