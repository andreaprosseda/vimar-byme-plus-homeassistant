from .....model.enum.sfetype_enum import SfeType
from .....model.enum.sstype_enum import SsType
from .....model.enum.action_type import ActionType
from .ss_automation_on_off_action_handler import SsAutomationOnOffActionHandler


class SsAutomationOutputControlActionHandler(SsAutomationOnOffActionHandler):
    SSTYPE = SsType.AUTOMATION_OUTPUT_CONTROL.value

    def get_actions(self, component, action_type, *args):
        if action_type == ActionType.SET_LEVEL:
            percentage = int(args[0])

            if not 0 <= percentage <= 100:
                raise ValueError("Invalid output percentage")

            return [
                self._action(
                    component.id,
                    SfeType.CMD_VALUE,
                    percentage,
                )
            ]

        return super().get_actions(
            component, action_type, *args
        )
