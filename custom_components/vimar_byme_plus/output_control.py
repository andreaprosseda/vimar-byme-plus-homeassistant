"""Home Assistant domain selection for analog output controls."""

from collections.abc import Mapping

from .vimar.model.enum.sstype_enum import SsType

SECTION_OUTPUT_CONTROL = "output_control_domains"
DEFAULT_OUTPUT_CONTROL_DOMAIN = "switch"
OUTPUT_CONTROL_DOMAINS = ("fan", "switch")


def get_output_control_domain(component, options):
    if component.device_name != SsType.AUTOMATION_OUTPUT_CONTROL.value:
        return None
    overrides = options.get(SECTION_OUTPUT_CONTROL, {})
    if not isinstance(overrides, Mapping):
        overrides = {}
    domain = overrides.get(str(component.id), DEFAULT_OUTPUT_CONTROL_DOMAIN)
    return domain if domain in OUTPUT_CONTROL_DOMAINS else DEFAULT_OUTPUT_CONTROL_DOMAIN
