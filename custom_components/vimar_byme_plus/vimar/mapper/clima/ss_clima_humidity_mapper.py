from ...model.enum.sstype_enum import SsType
from ..sensor.ss_sensor_humidity_mapper import SsSensorHumidityMapper


class SsClimaHumidityMapper(SsSensorHumidityMapper):
    """The humidity component as it appears under SF_Clima.

    The Vimar spec gives SS_Clima_Humidity and SS_Sensor_Humidity the very same
    seven elements - one mandatory (SFE_State_Humidity) and six optional, the
    reading, the threshold and its command among them. Same elements, same
    entities: the only thing that differs is the function group it is filed
    under, which is why this is a subclass and not a second implementation.

    It used to sit among the unmapped types and produced no entity at all, so a
    plant whose humidity sensors are filed under Clima saw nothing (issue #95).
    """

    SSTYPE = SsType.CLIMA_HUMIDITY.value
