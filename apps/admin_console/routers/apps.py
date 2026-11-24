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

"""Installed-app inventory for the automation app picker.

Android does not expose an app's display name over adb: ``dumpsys package`` and
``pm dump`` only return a ``labelRes`` resource id (and MIUI strips even that).
So the picker gets the third-party package list from the device and resolves
display names from two sources instead:

- built-in dictionaries in the frontend (i18n / APP_REGISTRY), and
- user-supplied labels persisted here under ``app_label.<package>``.
"""

from __future__ import annotations

import asyncio
import subprocess
import time
from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from artemis.runtime.adb_endpoint import adb_command
from artemis.runtime.app_launcher import launch_package
from artemis.runtime.device_pool import device_pool

try:
    from admin_console.services.settings_service import settings_service
except ImportError:  # pragma: no cover - import path differs when run as a package
    from apps.admin_console.services.settings_service import settings_service


router = APIRouter(prefix="/api/apps", tags=["apps"])

_LABEL_PREFIX = "app_label."
_CACHE_TTL_SECONDS = 300.0
_ADB_TIMEOUT_SECONDS = 20.0
# System packages that still show up under "third-party" on some ROMs.
_SYSTEM_PREFIXES = (
    "com.miui.",
    "com.mediatek.",
    "com.android.internal.",
    "com.android.cts.",
    "com.google.android.syncadapters.",
)
_package_cache: dict[str, tuple[float, list[str]]] = {}


class AppLabelPayload(BaseModel):
    label: str = ""


def _pick_serial() -> str | None:
    try:
        devices = device_pool.get_ready_devices()
    except Exception:
        return None
    return devices[0].serial if devices else None


def _run_pm_list(serial: str, *extra: str) -> list[str]:
    try:
        completed = subprocess.run(
            adb_command(["-s", serial, "shell", "pm", "list", "packages", *extra]),
            capture_output=True,
            text=True,
            timeout=_ADB_TIMEOUT_SECONDS,
        )
    except Exception:
        return []
    return [
        line.split("package:", 1)[1].strip()
        for line in (completed.stdout or "").splitlines()
        if line.startswith("package:") and line.split("package:", 1)[1].strip()
    ]


def _packages(serial: str | None, refresh: bool = False) -> dict[str, list[str]]:
    """Every installed package plus the third-party subset.

    The picker needs the full list: some ROMs ship the messaging apps the user
    cares about as system packages, so restricting to ``-3`` hides them.
    """
    empty = {"apps": [], "third_party": []}
    if not serial:
        return empty
    cached = _package_cache.get(serial)
    if cached and not refresh and time.time() - cached[0] < _CACHE_TTL_SECONDS:
        return cached[1]
    apps = _run_pm_list(serial)
    third = _run_pm_list(serial, "-3")
    # Some ROMs report system components under "-3"; drop them from the
    # "third-party" hint but keep them in the full list.
    third = [p for p in third if not p.startswith(_SYSTEM_PREFIXES)]
    payload = {"apps": apps, "third_party": third}
    _package_cache[serial] = (time.time(), payload)
    return payload


@router.get("")
async def list_apps(refresh: bool = False):
    """Every installed package, the third-party subset, and user labels."""
    serial = await asyncio.to_thread(_pick_serial)
    packages = await asyncio.to_thread(_packages, serial, refresh)
    settings: dict[str, Any] = await asyncio.to_thread(settings_service.get_all)
    labels = {
        key[len(_LABEL_PREFIX) :]: value
        for key, value in settings.items()
        if key.startswith(_LABEL_PREFIX) and isinstance(value, str) and value.strip()
    }
    return {
        "device_serial": serial,
        "apps": packages["apps"],
        "third_party": packages["third_party"],
        "labels": labels,
    }


@router.put("/labels/{package}")
async def set_app_label(package: str, payload: AppLabelPayload):
    """Save a display name for a package; an empty label clears the override."""
    label = payload.label.strip()
    await asyncio.to_thread(settings_service.update, {f"{_LABEL_PREFIX}{package}": label})
    return {"package": package, "label": label}


@router.post("/{package}/launch")
async def launch_app(package: str):
    """Open an installed app on the phone so the user can confirm what it is."""
    serial = await asyncio.to_thread(_pick_serial)
    if not serial:
        raise HTTPException(status_code=400, detail="No device is connected.")
    launched = await asyncio.to_thread(launch_package, serial, package)
    if not launched:
        raise HTTPException(status_code=400, detail=f"Could not launch {package}.")
    return {"package": package, "launched": True}
