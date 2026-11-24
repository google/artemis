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

"""Launch an installed package on the device.

Shared by the keep-alive scheduler and the console's "open this app" button.
Pure adb: resolve the launcher activity, then ``am start`` it.
"""

from __future__ import annotations

import subprocess

from artemis.runtime.adb_endpoint import adb_command

_TIMEOUT_SECONDS = 20.0


def launch_package(serial: str | None, package: str) -> bool:
    """Start the package's launcher activity; True when adb accepted it."""
    base = ["-s", serial] if serial else []
    try:
        resolved = subprocess.run(
            adb_command(
                [*base, "shell", "cmd", "package", "resolve-activity", "--brief", package]
            ),
            capture_output=True,
            text=True,
            timeout=_TIMEOUT_SECONDS,
        )
    except Exception:
        return False

    component = ""
    for line in (resolved.stdout or "").splitlines():
        line = line.strip()
        if "/" in line:
            component = line
    if not component:
        return False

    try:
        started = subprocess.run(
            adb_command([*base, "shell", "am", "start", "-n", component]),
            capture_output=True,
            text=True,
            timeout=_TIMEOUT_SECONDS,
        )
    except Exception:
        return False
    output = f"{started.stdout or ''}{started.stderr or ''}"
    return started.returncode == 0 and "Error" not in output
