"""iOS actions through the shared controller, without Android shell fallbacks."""

from artemis.mcp.action_types import ActionResult
from artemis.mcp.actuators.adb import AdbActuator


class IOSActuator(AdbActuator):
    # The inherited coordinate operations delegate to the platform driver.
    unsupported_tools = frozenset(
        {
            "run_adb_command",
            "manage_task",
            "video_analyzer",
            "check_visual_quality",
            "check_audio_quality",
        }
    )

    def capabilities(self):
        return frozenset(
            {
                "click",
                "click_sequence",
                "long_press",
                "swipe",
                "perform_gesture",
                "press_key",
                "input_text",
                "manage_app",
                "wait_for_delay",
                "wait_for_text",
                "observe_screen",
                "take_screenshot",
                "get_ui_hierarchy",
            }
        )

    async def input_text(self, text, target=None, clear_exist=True):
        if target:
            result = await self.click(*target)
            if not result.ok:
                return result
        await self.controller.type_text(text, clear_existing=clear_exist)
        return ActionResult.success("input_text", "Text entered. Observe the screen to verify it.")

    async def manage_app(self, action, app_name):
        # Accept an explicit bundle ID; never infer an Android package or retry a mutation.
        if action.lower() == "launch":
            await self.controller.launch_app(app_name)
        elif action.lower() == "stop":
            await self.controller.terminate_app(app_name)
        else:
            return ActionResult.failure("manage_app", "Use launch or stop with an iOS bundle ID")
        return ActionResult.success("manage_app", "App command accepted. Verify its screen state.")
