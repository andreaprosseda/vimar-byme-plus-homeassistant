from ...model.enum.sfetype_enum import SfeType
from ...model.enum.sstype_enum import SsType
from .ss_automation_on_off_mapper import SsAutomationOnOffMapper


class SsAutomationOutputControlMapper(SsAutomationOnOffMapper):
    SSTYPE = SsType.AUTOMATION_OUTPUT_CONTROL.value

    def _from_obj(self, component, *args):
        result = super()._from_obj(component, *args)

        result.percentage = self._parse_percentage(
            component.get_value(SfeType.STATE_VALUE)
        )

        result.minimum_percentage = self._parse_percentage(
            component.get_value(
                SfeType.STATE_MINIMUM_DIMMING_VALUE
            )
        )

        return result

    @staticmethod
    def _parse_percentage(value):
        try:
            percentage = int(float(value))
            return percentage if 0 <= percentage <= 100 else None
        except (TypeError, ValueError, OverflowError):
            return None
