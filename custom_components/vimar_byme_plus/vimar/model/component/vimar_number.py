from dataclasses import dataclass
from decimal import Decimal

from .vimar_component import VimarComponent
from .vimar_sensor import SensorMeasurementUnit


@dataclass
class VimarNumber(VimarComponent):
    """A numeric value the gateway lets us both read and write.

    Deliberately NOT a subclass of VimarSensor: `VimarData.get_sensors()`
    selects by isinstance, so inheriting would make every number show up as a
    sensor too and the same value would reach Home Assistant twice.

    `device_class` comes from VimarComponent, like it does for VimarSensor.
    """

    main_id: str | None
    native_value: Decimal | None
    native_min_value: float
    native_max_value: float
    native_step: float
    unit_of_measurement: SensorMeasurementUnit | None
    decimal_precision: int | None

    @staticmethod
    def get_table_header() -> list:
        return ["Area", "Name", "Type", "Value"]

    def to_table(self) -> list:
        return [self.area, self.name, self.device_name, self.native_value]
