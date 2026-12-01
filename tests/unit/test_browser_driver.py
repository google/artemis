"""Real browser tests against a local fixture; no LLM or external site."""

import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from pydantic import ValidationError

from artemis.context import ArtemisContext, DeviceContext, DevicePlatform
from artemis.drivers.browser import BrowserConfig, BrowserDriver
from artemis.drivers.factory import create_driver
from artemis.mcp.actuators.browser import BrowserActuator
from artemis.mcp.action_manifest import validate_actuator
from artemis.mcp.action_executor import McpActionExecutor


@pytest.fixture
def website():
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(
                b"""<!doctype html><html><title>Browser fixture</title><body>
            <label>Name<input id="name"></label><button onclick="document.querySelector('#result').textContent='Welcome '+document.querySelector('input').value; localStorage.setItem('submitted','yes')">Submit</button>
            <p id="result">Ready</p><button onclick="window.open('/second')">New tab</button>
            <iframe title="Embedded" srcdoc="<button>Frame action</button>"></iframe>
            <script>console.error('fixture diagnostic');</script></body></html>"""
            )

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_port}/"
    server.shutdown()
    server.server_close()
    thread.join()


def test_browser_options_reject_non_web_and_credentials():
    for url in ["file:///tmp/test", "javascript:alert(1)", "https://user:pass@example.com"]:
        with pytest.raises(ValidationError):
            BrowserConfig(url=url)


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "headless",
    [
        True,
        pytest.param(
            False,
            marks=pytest.mark.skipif(
                sys.platform == "linux" and not os.getenv("DISPLAY"),
                reason="Real headed browser requires a desktop DISPLAY",
            ),
        ),
    ],
)
async def test_browser_real_actions_screenshots_isolation_and_mcp(
    website, monkeypatch, tmp_path, headless
):
    monkeypatch.setenv(
        "ARTEMIS_BROWSER_CONFIG",
        json.dumps({"url": website, "width": 1000, "height": 700, "headless": headless}),
    )
    ctx = ArtemisContext(
        device=DeviceContext(
            mobile_platform=DevicePlatform.BROWSER,
            device_id="browser-test",
            device_width=1000,
            device_height=700,
        )
    )
    actuator = BrowserActuator(ctx)
    ctx.actuator = actuator
    validate_actuator(actuator)
    assert "run_adb_command" in actuator.unsupported_tools
    assert "manage_app" not in actuator.capabilities()
    driver = ctx._active_driver
    other = BrowserDriver("browser-other", BrowserConfig(url=website, headless=headless))
    executor = McpActionExecutor(ctx, actuator=actuator)
    state = SimpleNamespace(indexed_points=[], indexed_elements=[], latest_screenshot=None)
    try:
        await driver.connect()
        driver.context.set_default_timeout(500)
        result = await executor.execute(
            "browser_action",
            {"action": "fill", "by": "label", "name": "Name", "value": "中文用户"},
            "fill",
            state,
        )
        assert result.status == "success", result.text_summary
        assert result.screenshot_bytes.startswith(b"\x89PNG")
        result = await executor.execute(
            "browser_action", {"action": "click", "by": "role", "name": "Submit"}, "submit", state
        )
        assert result.status == "success", result.text_summary
        assert result.metadata["normalized_coordinates"]
        assert await driver.page.locator("#result").inner_text() == "Welcome 中文用户"
        screen = await driver.get_screen_data()
        assert screen.platform == "browser" and screen.width == 1000
        assert "Welcome 中文用户" in screen.ui_hierarchy_xml
        assert any(e["kind"] == "console" for e in driver.events)
        await other.connect()
        assert await other.page.evaluate("localStorage.getItem('submitted')") is None
        result = await executor.execute(
            "browser_action", {"action": "click", "name": "Missing button"}, "missing", state
        )
        assert (
            result.status == "error" and result.screenshot_bytes
        )  # Failure is never success; keep evidence.
        # Pro follows Operator -> Validator rather than the Flash executor.
        from artemis.agents.operator.operator import OperatorNode
        from artemis.agents.validator.action_execution import exec_action

        operator = object.__new__(OperatorNode)
        operator.ctx = ctx
        actions, error = operator._translate_and_validate_tool(
            {"name": "browser_action", "args": {"action": "click", "name": "Submit"}}, state
        )
        assert not error and actions[0]["action"] == "browser_action"
        success, detail = await exec_action(ctx, executor._session, actions[0])
        assert success, detail
        assert actions[0]["normalized_coordinates"]
        frame = await actuator.browser_action("click", name="Frame action", frame="iframe")
        assert frame.structuredContent["ok"]
        async with driver.context.expect_page():
            await actuator.browser_action("click", name="New tab")
        tabs = await actuator.browser_action("tabs")
        assert "1:" in tabs.content[0].text
        await actuator.browser_action("switch_tab", index=1)
        assert driver.page == driver.context.pages[1]
    finally:
        if executor._session:
            await executor._session.aclose()
        await driver.disconnect()
        await other.disconnect()
    assert driver.browser is None


@pytest.mark.asyncio
async def test_browser_sdk_bypasses_android(monkeypatch):
    from artemis.sdk.agent import Agent
    from artemis.sdk.builders import Builders
    from third_party.mobile_use.sdk.agent import AgentBase

    monkeypatch.setenv("ARTEMIS_BROWSER_CONFIG", '{"url":"http://localhost/"}')
    monkeypatch.setattr(AgentBase, "init", AsyncMock(side_effect=AssertionError("Android init")))
    agent = Agent(
        config=Builders.AgentConfig.build(validate_profiles=False), device_serial="browser-test"
    )
    assert await agent.init()
    assert agent._device_context.mobile_platform == DevicePlatform.BROWSER
    await agent._ensure_device_unlocked()
    ctx = ArtemisContext(device=agent._device_context)
    assert isinstance(create_driver(ctx), BrowserDriver)
    await agent.clean()


@pytest.mark.asyncio
@pytest.mark.parametrize("headless", [True, False])
async def test_browser_admission_and_worker_config_skip_mobile_probes(monkeypatch, headless):
    from uuid import uuid4
    from apps.admin_console.routers import tasks
    from apps.admin_console.schemas.task_schema import RunRequest
    from apps.admin_console.services.task_queue_service import TaskQueueService
    from artemis.drivers import browser

    monkeypatch.setenv("ARTEMIS_BROWSER_SLOTS", "browser-test")
    monkeypatch.setenv("ARTEMIS_BROWSER_HEADED_SLOTS", "" if headless else "browser-test")
    monkeypatch.setenv("DISPLAY", ":99")
    monkeypatch.setattr(browser, "installed_engines", lambda: ["chromium"])
    monkeypatch.setattr(tasks.session_repo, "get_session_by_id", lambda _: None)
    monkeypatch.setattr(
        tasks.device_pool, "validate_explicit_serial_async", AsyncMock(return_value=None)
    )
    monkeypatch.setattr(
        tasks.readiness_engine,
        "run_device_submission_probe",
        AsyncMock(side_effect=AssertionError("Android probe")),
    )
    enqueue = AsyncMock(return_value={"status": "queued"})
    monkeypatch.setattr(tasks.task_queue_service, "enqueue_tasks", enqueue)
    request = RunRequest(
        goal="Verify page",
        session_id=str(uuid4()),
        device_platform="browser",
        device_serial="browser-test",
        browser={"url": "http://localhost/", "headless": headless},
    )
    assert await tasks.run_task(request) == {"status": "queued"}
    assert enqueue.call_args.kwargs["browser"]["url"] == "http://localhost/"
    item = {"device_serial": "browser-test", "browser": request.browser.model_dump()}
    command, env = TaskQueueService._build_worker_invocation(
        item, "test", str(uuid4()), "Verify page", "pro", TaskQueueService._task_target(item)
    )
    assert json.loads(env["ARTEMIS_BROWSER_CONFIG"])["engine"] == "chromium"
    assert json.loads(env["ARTEMIS_BROWSER_CONFIG"])["headless"] is headless
    from fastapi import HTTPException

    request.browser.headless = not headless
    with pytest.raises(HTTPException, match="mode"):
        await tasks.run_task(request)
    assert enqueue.await_count == 1
    assert "browser-test" in command
    from artemis.runtime.device_pool import DevicePool, DeviceStatus

    pool = DevicePool()
    assert (
        pool._pick_device(
            [DeviceStatus(serial="browser-test", state="device", product="browser")], None
        )
        is None
    )


def test_linux_headed_slots_need_display_and_invalid_subset_rejected(monkeypatch):
    from artemis.drivers import browser

    monkeypatch.setenv("ARTEMIS_BROWSER_SLOTS", "browser-hl,browser-gui")
    monkeypatch.setenv("ARTEMIS_BROWSER_HEADED_SLOTS", "browser-gui")
    monkeypatch.setattr(browser.sys, "platform", "linux")
    monkeypatch.delenv("DISPLAY", raising=False)
    assert browser.slot_available("browser-hl")
    assert not browser.slot_available("browser-gui")
    monkeypatch.setenv("DISPLAY", ":99")
    assert browser.slot_available("browser-gui")
    monkeypatch.setenv("ARTEMIS_BROWSER_HEADED_SLOTS", "browser-missing")
    with pytest.raises(ValueError, match="Headed slots"):
        browser.headed_slots()
