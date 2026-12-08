from .....model.component.vimar_action import VimarAction
from .....model.component.vimar_button import VimarButton
from .....model.component.vimar_component import VimarComponent
from .....model.enum.action_type import ActionType
from .....model.enum.sfetype_enum import SfeType

REAL_TIME = SfeType.CMD_TIMED_DYNAMIC_MODE
HUMIDITY_SETPOINT = SfeType.CMD_HUMIDITY_SETPOINT


class SensorActionHandler:
    def __init__(self, gateway_id: str) -> None:
        self._gateway_id = gateway_id

    def get_actions(
        self, component: VimarComponent, action_type: ActionType, *args
    ) -> list[VimarAction]:
        if action_type == ActionType.PRESS:
            return self.get_press_actions(component)
        if action_type == ActionType.SET_NUMBER_VALUE:
            return self.get_set_value_actions(component, *args)
        raise NotImplementedError

    def get_set_value_actions(
        self, component: VimarComponent, value
    ) -> list[VimarAction]:
        """The humidity threshold (issue #95).

        Formatting lives here and not in the platform because this is where
        the message is built: `_action` only applies `str()`, so whatever
        arrives is what the gateway reads.
        """
        return [
            VimarAction(
                idsf=component.main_id,
                sfetype=HUMIDITY_SETPOINT.value,
                value=self._format_setpoint(value),
            )
        ]

    @staticmethod
    def _format_setpoint(value) -> str:
        """One decimal, because the spec gives SFE_Cmd_HumiditySetpoint step
        0.1.

        Same defect as issue #87 on the climate setpoint: Home Assistant
        rounds to the step and hands over 50.000000000000001, which the
        gateway rejects with IP_CONNECTOR_ERR_ELEMENT_VALUE.
        """
        try:
            return f"{float(value):.1f}"
        except (TypeError, ValueError):
            return str(value)

    def get_press_actions(self, component: VimarButton) -> list[VimarAction]:
        if "real_time" in str(component.id):
            return [
                VimarAction(
                    idsf=component.main_id, sfetype=REAL_TIME.value, value="Start"
                )
            ]
        raise NotImplementedError
