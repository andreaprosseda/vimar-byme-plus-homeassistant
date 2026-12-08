from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

from .....model.component.vimar_action import VimarAction
from .....model.component.vimar_component import VimarComponent
from .....model.enum.action_type import ActionType
from .....model.enum.sfetype_enum import SfeType
from .....model.enum.sstype_enum import SsType
from .ss_automation_on_off_action_handler import SsAutomationOnOffActionHandler

LEVEL = SfeType.CMD_VALUE


class SsAutomationOutputControlActionHandler(SsAutomationOnOffActionHandler):
    SSTYPE = SsType.AUTOMATION_OUTPUT_CONTROL.value

    def get_actions(
        self, component: VimarComponent, action_type: ActionType, *args
    ) -> list[VimarAction]:
        if action_type == ActionType.SET_NUMBER_VALUE:
            return self.get_set_value_actions(component, *args)
        return super().get_actions(component, action_type, *args)

    def get_set_value_actions(
        self, component: VimarComponent, value
    ) -> list[VimarAction]:
        """The level of the analogue output (issue #101)."""
        return [
            VimarAction(
                idsf=component.main_id,
                sfetype=LEVEL.value,
                value=self._format_level(component, value),
            )
        ]

    @staticmethod
    def _format_level(component: VimarComponent, value) -> str:
        """A whole number, never below the declared floor.

        The spec gives SFE_Cmd_Value type integer with step 1, so "50.5" on an
        element declared integer makes the gateway answer
        IP_CONNECTOR_ERR_ELEMENT_VALUE. The floor comes from the component -
        SFE_State_MinimumDimmingValue where the gateway declares it, 0
        otherwise - and not from a fresh read of the database: this handler
        builds the message, it does not interrogate the gateway.
        """
        try:
            # ROUND_HALF_UP e non round(): il round di Python arrotonda al pari
            # (50.5 -> 50), che qui sarebbe solo da ricordarsi a memoria.
            livello = int(Decimal(str(value)).quantize(Decimal(1), ROUND_HALF_UP))
        except (TypeError, ValueError, InvalidOperation):
            return str(value)
        minimo = round(float(getattr(component, "native_min_value", 0) or 0))
        return str(max(livello, minimo))
