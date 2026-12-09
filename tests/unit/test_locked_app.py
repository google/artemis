# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

import pytest

from artemis.agents.flash.runner import FlashRunner
from artemis.agents.validator.execution_loop import _attempt_local_execution
from artemis.utils import app_launch_utils
from third_party.mobile_use.context import AppLaunchResult, ExecutionSetupBase
from third_party.mobile_use.sdk import agent
from third_party.mobile_use.sdk.types.exceptions import AppLockError


PACKAGE = "com.example.locked"


def make_context(locked: bool = True):
    status = (
        AppLaunchResult(
            locked_app_package=PACKAGE,
            locked_app_initial_launch_success=True,
            locked_app_initial_launch_error=None,
        )
        if locked
        else None
    )
    return SimpleNamespace(execution_setup=ExecutionSetupBase(app_lock_status=status))


@pytest.mark.parametrize("foreground", ["com.example.other", None])
def test_foreground_must_match_locked_package(monkeypatch, foreground):
    monkeypatch.setattr(
        app_launch_utils, "get_current_foreground_package", Mock(return_value=foreground)
    )

    with pytest.raises(AppLockError, match=r"com\.example\.locked"):
        asyncio.run(app_launch_utils.require_locked_app_foreground(make_context()))


def test_unlocked_task_skips_foreground_probe(monkeypatch):
    probe = Mock()
    monkeypatch.setattr(app_launch_utils, "get_current_foreground_package", probe)

    asyncio.run(app_launch_utils.require_locked_app_foreground(make_context(locked=False)))

    probe.assert_not_called()


def test_initial_launch_failure_stops_task(monkeypatch):
    launch = AsyncMock(
        return_value=AppLaunchResult(
            locked_app_package=PACKAGE,
            locked_app_initial_launch_success=False,
            locked_app_initial_launch_error="package unavailable",
        )
    )
    monkeypatch.setattr(agent, "_handle_initial_app_launch", launch)
    task = SimpleNamespace(
        request=SimpleNamespace(locked_app_package=PACKAGE), get_name=lambda: "locked task"
    )

    with pytest.raises(AppLockError, match="package unavailable"):
        asyncio.run(agent.AgentBase._prepare_app_lock(None, task, make_context()))


def test_flash_stops_before_dispatching_second_action(monkeypatch):
    monkeypatch.setattr(
        app_launch_utils,
        "get_current_foreground_package",
        Mock(side_effect=[PACKAGE, "com.example.other"]),
    )
    dispatch = AsyncMock(return_value=(None, None, 0))
    runner = SimpleNamespace(
        ctx=make_context(),
        executor=SimpleNamespace(action_tool_names={"click"}),
        _turn_index_snapshot=lambda _state: [],
        _execute_and_record_action=dispatch,
    )
    calls = [dict(name="click", id=str(i)) for i in range(2)]

    with pytest.raises(AppLockError, match="com.example.other"):
        asyncio.run(
            FlashRunner._process_tool_calls(
                runner, calls, SimpleNamespace(), [], "", {}, None, None, 0, None
            )
        )

    dispatch.assert_awaited_once()


def test_pro_does_not_retry_after_foreground_loss(monkeypatch):
    monkeypatch.setattr(
        app_launch_utils,
        "get_current_foreground_package",
        Mock(side_effect=[PACKAGE, "com.example.other"]),
    )
    dispatch = AsyncMock(return_value=(False, "action failed"))
    node = SimpleNamespace(ctx=make_context(), _exec_action=dispatch)

    with pytest.raises(AppLockError, match="com.example.other"):
        asyncio.run(_attempt_local_execution(node, None, {}, "click", [], max_local_retries=2))

    dispatch.assert_awaited_once()
