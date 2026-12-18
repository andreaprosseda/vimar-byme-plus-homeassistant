from .....model.component.vimar_action import VimarAction
from .....model.component.vimar_climate import HVACMode, VimarClimate
from .....model.component.vimar_component import VimarComponent
from .....model.enum.action_type import ActionType
from .....model.enum.sfetype_enum import SfeType

HVAC_MODE_CONTROL = SfeType.CMD_HVAC_MODE_CONTROL
CHANGE_OVER_MODE = SfeType.CMD_CHANGE_OVER_MODE

MODO_AUTO = "Auto"
MODO_OFF = "Off"
# I soli quattro valori che SFE_Cmd_HVACModeControl ammette per specifica.
MODI_COMANDABILI = (MODO_AUTO, "Comfort", "Economy", MODO_OFF)


class SsClimaControlActionHandler:
    """I comandi del regolatore climatico generale (issue #97 e #100).

    Un handler a se' e non un ramo dentro ClimaActionHandler: il regolatore
    parla un vocabolario diverso dalla zona. La zona comanda il modo con
    SFE_Cmd_HVACMode e i valori di PresetMode (Auto, Manual, Reduction,
    Absence, Timed manual); il regolatore usa SFE_Cmd_HVACModeControl e ne
    ammette quattro soli, Auto, Comfort, Economy, Off. Mescolarli manderebbe
    al gateway un valore che non riconosce.

    La #100 segnalava IP_CONNECTOR_ERR_MALFORMED_ARGS (errore 7) su un
    doaction scritto a mano: e' un errore sulla FORMA degli args, non sul
    valore - "Off" e' corretto, lo dicono le specifiche. Costruito da qui, il
    messaggio prende la forma che il gateway si aspetta, la stessa con cui
    tutti gli altri comandi funzionano.
    """

    SSTYPE = "SS_Clima_Control"

    def __init__(self, gateway_id: str) -> None:
        self._gateway_id = gateway_id

    def get_actions(
        self, component: VimarComponent, action_type: ActionType, *args
    ) -> list[VimarAction]:
        if action_type == ActionType.SET_HVAC_MODE:
            return self.set_hvac_mode(component, args[0])
        if action_type == ActionType.SET_PRESET_MODE:
            return self.set_preset_mode(component, args[0])
        raise NotImplementedError

    def set_hvac_mode(self, component: VimarClimate, mode: str) -> list[VimarAction]:
        """Spegnere e riaccendere passano dal comando del modo.

        Spegnere resta sempre possibile, anche dove il cambio stagione non e'
        permesso: e' il difetto della #85, dove il gate sui permessi bloccava
        anche turn_off. Il cambio caldo/freddo invece e' gia' escluso a monte,
        perche' il mapper non mette nemmeno quel modo fra gli hvac_modes.
        """
        if mode == HVACMode.OFF.value:
            return [self._azione(component, HVAC_MODE_CONTROL, MODO_OFF)]
        # L'accensione va mandata SEMPRE, anche quando si sta scegliendo la
        # stagione: lo spento si legge da SFE_State_HVACMode, che il cambio
        # stagione non tocca. Mandare il solo SFE_Cmd_ChangeOverMode lascia il
        # regolatore spento e fa rimbalzare l'entita' su `off` al refresh
        # successivo. E' lo stesso ordine che la zona usa in
        # ClimaActionHandler._set_hvac_mode: prima si accende, poi si sceglie.
        accensione = self._azione(component, HVAC_MODE_CONTROL, MODO_AUTO)
        if not component.can_change_mode:
            return [accensione]
        return [
            accensione,
            self._azione(component, CHANGE_OVER_MODE, self._stagione(mode)),
        ]

    def set_preset_mode(self, component: VimarClimate, mode: str) -> list[VimarAction]:
        """Solo i valori che le specifiche elencano.

        Un modo fuori elenco non si manda: il gateway risponderebbe
        IP_CONNECTOR_ERR_ELEMENT_VALUE, e l'errore arriverebbe alla persona
        senza dirle niente di utile.
        """
        if mode not in MODI_COMANDABILI:
            return []
        return [self._azione(component, HVAC_MODE_CONTROL, mode)]

    @staticmethod
    def _stagione(mode: str) -> str:
        return "Cooling" if mode == HVACMode.COOL.value else "Heating"

    @staticmethod
    def _azione(component: VimarComponent, sfetype: SfeType, value: str) -> VimarAction:
        return VimarAction(idsf=component.id, sfetype=sfetype.value, value=value)
