"""Section registry for the OptionsFlow."""

from .base import OptionsSection
from .counters import CountersSection
from .output_control import OutputControlSection
from .realtime import RealtimeSection

SECTIONS: tuple[type[OptionsSection], ...] = (
    CountersSection,
    RealtimeSection,
    OutputControlSection,
)

__all__ = ["SECTIONS", "OptionsSection"]
