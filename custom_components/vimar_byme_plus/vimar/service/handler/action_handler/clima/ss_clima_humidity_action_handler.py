from .....model.enum.sstype_enum import SsType
from ..sensor.sensor_action_handler import SensorActionHandler


class SsClimaHumidityActionHandler(SensorActionHandler):
    """I comandi dell'umidita' filata sotto SF_Clima (issue #95).

    `SS_Clima_Humidity` e `SS_Sensor_Humidity` hanno gli stessi elementi - le
    specifiche ne danno sette a entrambi - e lo stesso comando,
    SFE_Cmd_HumiditySetpoint. Cambia solo il gruppo sotto cui l'impianto li
    ha filati, ed e' per questo che anche qui si eredita invece di riscrivere.

    Serve perche' il dispatch degli action handler sceglie per `device_group`
    e non per sstype: sotto SF_Clima un SET_NUMBER_VALUE finiva in
    ClimaActionHandler, che non lo conosceva, e l'entita' nasceva senza
    comandare niente.
    """

    SSTYPE = SsType.CLIMA_HUMIDITY.value
