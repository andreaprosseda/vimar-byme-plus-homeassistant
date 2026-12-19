"""Section registry for the OptionsFlow."""

from .base import OptionsSection
from .climate_card import ClimateCardSection
from .counters import CountersSection
from .realtime import RealtimeSection

SECTIONS: tuple[type[OptionsSection], ...] = (
    ClimateCardSection,
    CountersSection,
    RealtimeSection,
)

__all__ = ["SECTIONS", "OptionsSection"]
