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

"""Automation (scheduled / device-watch) management API."""

from __future__ import annotations

from datetime import datetime
import re
from typing import Any

from fastapi import APIRouter, HTTPException

try:
    from admin_console.services.automation_scheduler import (
        build_probe_argv,
        compute_next_run,
    )
    from admin_console.services.automation_store import TRIGGER_TYPES, automation_store
    from admin_console.services.task_queue_service import task_queue_service
except ImportError:  # pragma: no cover
    from apps.admin_console.services.automation_scheduler import (
        build_probe_argv,
        compute_next_run,
    )
    from apps.admin_console.services.automation_store import TRIGGER_TYPES, automation_store
    from apps.admin_console.services.task_queue_service import task_queue_service


router = APIRouter(prefix="/api/automations", tags=["automations"])

_TIME_RE = re.compile(r"^(\d{1,2}):(\d{2})$")
_PACKAGE_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_]*(\.[A-Za-z0-9_]+)+$")


def _is_valid_time(value: Any) -> bool:
    """True for a 'HH:MM' clock time within 00:00-23:59."""
    match = _TIME_RE.match(str(value).strip())
    if not match:
        return False
    hour, minute = int(match.group(1)), int(match.group(2))
    return 0 <= hour <= 23 and 0 <= minute <= 59


def _validate_payload(payload: dict[str, Any], *, partial: dict[str, Any] | None = None) -> None:
    """Validate a create/update payload, merging over an existing record for updates."""
    merged = {**(partial or {}), **payload}
    trigger_type = merged.get("trigger_type")
    if trigger_type not in TRIGGER_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"trigger_type must be one of {', '.join(TRIGGER_TYPES)}.",
        )
    goal = (merged.get("goal") or "").strip()
    if not goal:
        raise HTTPException(status_code=400, detail="goal must not be empty.")
    if merged.get("profile") not in (None, "flash", "pro"):
        raise HTTPException(status_code=400, detail="profile must be 'flash' or 'pro'.")

    config = merged.get("trigger_config") or {}
    if trigger_type == "daily":
        raw_times = config.get("times") or []
        invalid = [t for t in raw_times if not _is_valid_time(t)]
        if invalid:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid time(s) {invalid!r}: expected 'HH:MM' between 00:00 and 23:59.",
            )
        if not raw_times:
            raise HTTPException(
                status_code=400, detail="daily trigger needs at least one 'HH:MM' time."
            )
    elif trigger_type == "interval":
        try:
            if int(config.get("minutes", 0)) < 1:
                raise ValueError
        except (TypeError, ValueError):
            raise HTTPException(
                status_code=400, detail="interval trigger needs 'minutes' >= 1."
            ) from None
    elif trigger_type == "watch":
        try:
            build_probe_argv(str(config.get("probe") or ""), config.get("params") or {})
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        pattern = config.get("pattern")
        if not pattern:
            raise HTTPException(status_code=400, detail="watch trigger needs a 'pattern' regex.")
        try:
            re.compile(str(pattern))
        except re.error as exc:
            raise HTTPException(status_code=400, detail=f"Invalid pattern regex: {exc}") from exc
    elif trigger_type == "notification":
        packages = config.get("packages") or []
        if not isinstance(packages, list):
            raise HTTPException(
                status_code=400, detail="notification trigger 'packages' must be a list."
            )
        invalid = [p for p in packages if not _PACKAGE_RE.match(str(p))]
        if invalid:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid package name(s) {invalid!r}: expected e.g. 'com.tencent.mm'.",
            )
        pattern = config.get("pattern")
        if pattern:
            try:
                re.compile(str(pattern))
            except re.error as exc:
                raise HTTPException(
                    status_code=400, detail=f"Invalid pattern regex: {exc}"
                ) from exc
        try:
            if float(config.get("cooldown_seconds", 60)) < 0:
                raise ValueError
        except (TypeError, ValueError):
            raise HTTPException(
                status_code=400, detail="notification trigger 'cooldown_seconds' must be >= 0."
            ) from None
        if config.get("keep_alive"):
            try:
                if int(config.get("keep_alive_interval_seconds", 60)) < 30:
                    raise ValueError
            except (TypeError, ValueError):
                raise HTTPException(
                    status_code=400,
                    detail="notification trigger 'keep_alive_interval_seconds' must be >= 30.",
                ) from None
    elif trigger_type == "app_alive":
        packages = config.get("packages") or []
        if not isinstance(packages, list) or not packages:
            raise HTTPException(
                status_code=400,
                detail="app_alive trigger needs a non-empty 'packages' list.",
            )
        invalid = [p for p in packages if not _PACKAGE_RE.match(str(p))]
        if invalid:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid package name(s) {invalid!r}: expected e.g. 'com.tencent.mm'.",
            )
        try:
            if int(config.get("interval_seconds", 60)) < 30:
                raise ValueError
        except (TypeError, ValueError):
            raise HTTPException(
                status_code=400,
                detail="app_alive trigger 'interval_seconds' must be >= 30.",
            ) from None
        if str(config.get("on_dead") or "restart") not in ("restart", "alert"):
            raise HTTPException(
                status_code=400, detail="app_alive trigger 'on_dead' must be 'restart' or 'alert'."
            )


def _prepare(payload: dict[str, Any], *, is_new: bool) -> dict[str, Any]:
    cleaned = {
        "name": (payload.get("name") or "").strip(),
        "enabled": bool(payload.get("enabled", True)),
        "trigger_type": payload["trigger_type"],
        "trigger_config": payload.get("trigger_config") or {},
        "goal": payload["goal"].strip(),
        "profile": payload.get("profile") or "flash",
        "device_serial": payload.get("device_serial") or None,
    }
    if is_new or "trigger_type" in payload or "trigger_config" in payload:
        cleaned["next_run_at"] = compute_next_run(
            cleaned["trigger_type"], cleaned["trigger_config"], datetime.now()
        )
    return cleaned


@router.get("")
async def list_automations():
    return {"automations": automation_store.list()}


@router.post("")
async def create_automation(payload: dict):
    _validate_payload(payload)
    return automation_store.create(_prepare(payload, is_new=True))


@router.get("/{automation_id}")
async def get_automation(automation_id: str):
    automation = automation_store.get(automation_id)
    if automation is None:
        raise HTTPException(status_code=404, detail="Automation not found.")
    return automation


@router.put("/{automation_id}")
async def update_automation(automation_id: str, payload: dict):
    current = automation_store.get(automation_id)
    if current is None:
        raise HTTPException(status_code=404, detail="Automation not found.")
    _validate_payload(payload, partial=current)
    updated = automation_store.update(automation_id, _prepare({**current, **payload}, is_new=False))
    return updated


@router.delete("/{automation_id}")
async def delete_automation(automation_id: str):
    if not automation_store.delete(automation_id):
        raise HTTPException(status_code=404, detail="Automation not found.")
    return {"status": "deleted", "automation_id": automation_id}


@router.post("/{automation_id}/run-now")
async def run_automation_now(automation_id: str):
    """Submit the automation's goal immediately, bypassing its schedule."""
    automation = automation_store.get(automation_id)
    if automation is None:
        raise HTTPException(status_code=404, detail="Automation not found.")
    result = await task_queue_service.enqueue_tasks(
        [automation["goal"]],
        profile=automation.get("profile") or "flash",
        device_serial=automation.get("device_serial"),
        ingress="automation",
    )
    tasks = result.get("tasks") or []
    session_id = str(tasks[0].get("session_id") or "") if tasks else ""
    return {"status": "queued", "session_id": session_id, "automation_id": automation_id}
