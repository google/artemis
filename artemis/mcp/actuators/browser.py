"""Semantic browser tools exposed to the planner, operator and checker."""

from typing import Literal
from mcp.types import CallToolResult, TextContent

from artemis.drivers.browser import BrowserConfig
from artemis.drivers.factory import get_driver
from artemis.mcp.action_manifest import ExtensionTool
from artemis.mcp.action_types import ActionResult
from artemis.mcp.actuators.ios import IOSActuator


class BrowserActuator(IOSActuator):
    unsupported_tools = IOSActuator.unsupported_tools | {"manage_app", "press_key", "open_link"}

    def capabilities(self):
        return super().capabilities() - {"manage_app", "press_key", "perform_gesture"}

    def extensions(self):
        return [
            ExtensionTool(
                name="browser_action",
                description="Operate this attempt's isolated browser. Prefer semantic locators: by=role with role and name, label, text, placeholder or test_id; use css only when needed. frame is an optional iframe CSS selector. Actions: navigate (HTTP(S) value), click, fill (value), select (value), press (keyboard value), hover, check/uncheck, observe (URL, title, accessibility tree), tabs, switch_tab (index), dialog (value accept/dismiss, text for prompt), diagnostics. Actions are not assertions: use assert/check tools against the resulting page and screenshot. Never use mobile app, ADB or phone keys for browser tests. Ambiguous locators fail instead of clicking an arbitrary match.",
                input_schema={
                    "type": "object",
                    "properties": {
                        "action": {
                            "type": "string",
                            "enum": [
                                "navigate",
                                "click",
                                "fill",
                                "select",
                                "press",
                                "hover",
                                "check",
                                "uncheck",
                                "observe",
                                "tabs",
                                "switch_tab",
                                "dialog",
                                "diagnostics",
                            ],
                        },
                        "by": {
                            "type": "string",
                            "enum": ["role", "label", "text", "placeholder", "test_id", "css"],
                        },
                        "name": {"type": "string"},
                        "role": {"type": "string"},
                        "value": {"type": "string"},
                        "frame": {"type": "string"},
                        "index": {"type": "integer"},
                        "text": {"type": "string"},
                    },
                    "required": ["action"],
                },
                handler=self.browser_action,
            )
        ]

    async def browser_action(
        self,
        action: Literal[
            "navigate",
            "click",
            "fill",
            "select",
            "press",
            "hover",
            "check",
            "uncheck",
            "observe",
            "tabs",
            "switch_tab",
            "dialog",
            "diagnostics",
        ],
        by: Literal["role", "label", "text", "placeholder", "test_id", "css"] = "role",
        name: str = "",
        role: str = "button",
        value: str = "",
        frame: str = "",
        index: int = 0,
        text: str = "",
    ) -> CallToolResult:
        driver = get_driver(self.ctx)
        try:
            await driver.connect()
            page = driver.page
            coordinates = None
            if action == "navigate":
                BrowserConfig.valid_url(value)
                await page.goto(value, wait_until="domcontentloaded")
                message = f"Navigated to {page.url}"
            elif action == "observe":
                message = f"URL: {page.url}\nTitle: {await page.title()}\n{(await page.locator('body').aria_snapshot())[:20000]}"
            elif action == "diagnostics":
                import json

                message = json.dumps(driver.events, ensure_ascii=False)
            elif action == "tabs":
                message = "\n".join(f"{i}: {p.url}" for i, p in enumerate(driver.context.pages))
            elif action == "switch_tab":
                if index < 0 or index >= len(driver.context.pages):
                    raise ValueError("Unknown tab index; use tabs first")
                driver.page = driver.context.pages[index]
                message = f"Selected tab {index}: {driver.page.url}"
            elif action == "dialog":
                if value not in {"accept", "dismiss"}:
                    raise ValueError("Dialog value must be accept or dismiss")
                driver.next_dialog = value, text
                message = f"Next native dialog will {value}; trigger it in a subsequent action"
            else:
                scope = page.frame_locator(frame) if frame else page
                if by == "role":
                    locator = scope.get_by_role(role, name=name, exact=True)
                elif by == "css":
                    locator = scope.locator(name)
                else:
                    locator = getattr(scope, f"get_by_{by}")(
                        name, **({} if by == "test_id" else {"exact": True})
                    )
                await locator.scroll_into_view_if_needed()
                box = await locator.bounding_box()
                if box:
                    coordinates = [
                        round((box["x"] + box["width"] / 2) * 1000 / driver.options.width),
                        round((box["y"] + box["height"] / 2) * 1000 / driver.options.height),
                    ]
                method = "select_option" if action == "select" else action
                await getattr(locator, method)(value) if action in {
                    "fill",
                    "select",
                    "press",
                } else await getattr(locator, method)()
                message = f"{action}: {by}={name}. Verify the resulting page against the expected outcome."
            result = ActionResult.success(
                "browser_action", message, normalized_coordinates=coordinates
            )
        except Exception as exc:
            result = ActionResult.failure(
                "browser_action", f"Browser action {action} failed: {str(exc)[:1000]}"
            )
        return CallToolResult(
            content=[TextContent(type="text", text=result.message)],
            structuredContent=result.model_dump(mode="json"),
            isError=False,
        )
