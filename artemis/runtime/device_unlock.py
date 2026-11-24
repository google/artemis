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

"""Lock-screen inspection and PIN unlock over adb.

Shared by the agent (which refuses to run while the keyguard is up) and the
console's "test unlock" button. The PIN always comes from the operator's
settings; nothing here guesses or brute-forces credentials.
"""

from __future__ import annotations

import re
import subprocess
import time

from artemis.runtime.adb_endpoint import adb_command

_TIMEOUT_SECONDS = 15.0
_STEP_SETTLE_SECONDS = 0.7
_VERIFY_ATTEMPTS = 6
_VERIFY_INTERVAL_SECONDS = 0.5

_LOCKED_RE = re.compile(r"\bdeviceLocked=(true|1|false|0)\b", re.IGNORECASE)
_SIZE_RE = re.compile(r"(?:Override|Physical) size:\s*(\d+)x(\d+)")


def _shell(serial: str | None, *args: str) -> str:
    base = ["-s", serial] if serial else []
    try:
        completed = subprocess.run(
            adb_command([*base, "shell", *args]),
            capture_output=True,
            text=True,
            timeout=_TIMEOUT_SECONDS,
        )
    except Exception:
        return ""
    return completed.stdout or ""


def is_device_locked(serial: str | None) -> bool:
    """True when the current Android user's secure keyguard is showing."""
    # The first deviceLocked value belongs to the current user; later entries
    # may describe a separately locked work profile.
    match = _LOCKED_RE.search(_shell(serial, "dumpsys", "trust"))
    if match is None:
        return False
    return match.group(1).lower() in {"true", "1"}


def _screen_size(serial: str | None) -> tuple[int, int]:
    match = _SIZE_RE.search(_shell(serial, "wm", "size"))
    if match is None:
        return 1080, 2400
    return int(match.group(1)), int(match.group(2))


def unlock_with_pin(serial: str | None, pin: str) -> bool:
    """Wake the screen, reveal the PIN pad, type ``pin`` and verify."""
    pin = (pin or "").strip()
    if not pin:
        return False

    width, height = _screen_size(serial)
    steps = [
        ("input", "keyevent", "KEYCODE_WAKEUP"),
        ("wm", "dismiss-keyguard"),
        (
            "input",
            "swipe",
            str(width // 2),
            str(int(height * 0.85)),
            str(width // 2),
            str(int(height * 0.35)),
            "200",
        ),
        ("input", "text", pin),
        ("input", "keyevent", "KEYCODE_ENTER"),
    ]
    for step in steps:
        _shell(serial, *step)
        time.sleep(_STEP_SETTLE_SECONDS)

    for _ in range(_VERIFY_ATTEMPTS):
        if not is_device_locked(serial):
            return True
        time.sleep(_VERIFY_INTERVAL_SECONDS)
    return False
