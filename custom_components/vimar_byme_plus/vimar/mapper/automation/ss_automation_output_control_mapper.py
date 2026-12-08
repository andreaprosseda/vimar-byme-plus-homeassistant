from decimal import Decimal, InvalidOperation

from ...model.component.vimar_component import VimarComponent
from ...model.component.vimar_number import VimarNumber
from ...model.enum.sfetype_enum import SfeType
from ...model.enum.sstype_enum import SsType
from ...model.repository.user_component import UserComponent
from .ss_automation_on_off_mapper import SsAutomationOnOffMapper


class SsAutomationOutputControlMapper(SsAutomationOnOffMapper):
    """An analogue output: a switch for the load, a number for its level.

    Two entities and not one, because the spec is explicit that SFE_Cmd_Value
    "does not allow load on/off, performs only a load control function". The
    switch that SsAutomationOnOffMapper already produced stays exactly as it
    is; the level is new (issue #101).
    """

    SSTYPE = SsType.AUTOMATION_OUTPUT_CONTROL.value

    def from_obj(self, component: UserComponent, *args) -> list[VimarComponent]:
        values: list[VimarComponent] = list(super().from_obj(component, *args))
        level = self._level_from_obj(component)
        if level:
            values.append(level)
        return values

    def _level_from_obj(self, component: UserComponent) -> VimarNumber | None:
        """Created only where the gateway takes the command.

        Range and step come from the spec for SFE_Cmd_Value: integer, min 0,
        max 100, step 1, expressed in %.
        """
        if not component.is_enabled(SfeType.CMD_VALUE):
            return None
        return VimarNumber(
            id=str(component.idsf) + "_value",
            name=component.name + " - " + "Level",
            device_group=component.sftype,
            device_name=component.sstype,
            device_class=None,
            area=component.ambient.name,
            main_id=component.idsf,
            native_value=self.level_value(component),
            native_min_value=self.minimum_value(component),
            native_max_value=100,
            native_step=1,
            unit_of_measurement=None,
            decimal_precision=0,
        )

    def level_value(self, component: UserComponent) -> Decimal | None:
        """SFE_State_Value is not only a number.

        The spec admits `Change up` and `Change down` as well, sent while a
        ramp is running to "show value modification in progress". Those are
        not a level, so the value is unknown until the ramp settles - and the
        entity has to survive them, which a bare Decimal() would not.
        """
        value = component.get_value(SfeType.STATE_VALUE)
        if not value:
            return None
        try:
            return Decimal(value)
        except InvalidOperation:
            return None

    def minimum_value(self, component: UserComponent) -> float:
        """SFE_State_MinimumDimmingValue is optional (integer, min 1, max 100).

        Where the gateway declares it, that is the lowest value it accepts;
        where it does not, the floor is 0.
        """
        value = component.get_value(SfeType.STATE_MINIMUM_DIMMING_VALUE)
        if not value:
            return 0
        try:
            return float(value)
        except ValueError:
            return 0
