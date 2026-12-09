"""Section registry for the OptionsFlow."""

from .base import OptionsSection
from .counters import CountersSection
from .realtime import RealtimeSection
from .output_control import OutputControlSection

SECTIONS: tuple[type[OptionsSection], ...] = (
    CountersSection,
    RealtimeSection,
    OutputControlSection,
)

__all__ = ["SECTIONS", "OptionsSection"]
