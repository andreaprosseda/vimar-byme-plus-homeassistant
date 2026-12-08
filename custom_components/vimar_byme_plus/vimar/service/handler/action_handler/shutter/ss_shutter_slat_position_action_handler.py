from .....model.component.vimar_action import VimarAction
from .....model.component.vimar_component import VimarComponent
from .....model.enum.action_type import ActionType
from .....model.enum.sfetype_enum import SfeType
from .....model.enum.sstype_enum import SsType
from .ss_shutter_position_action_handler import SsShutterPositionActionHandler

SLAT = SfeType.CMD_SLAT


class SsShutterSlatPositionActionHandler(SsShutterPositionActionHandler):
    SSTYPE = SsType.SHUTTER_SLAT_POSITION.value

    def get_actions(
        self, component: VimarComponent, action_type: ActionType, *args
    ) -> list[VimarAction]:
        if action_type == ActionType.OPEN_SLAT:
            return self.get_open_slat_actions(component.id)
        if action_type == ActionType.CLOSE_SLAT:
            return self.get_close_slat_actions(component.id)
        if action_type == ActionType.SET_SLAT_POSITION:
            return self.get_set_slat_position_actions(component.id, args[0])
        return super().get_actions(component, action_type, *args)

    # NESSUN override di get_open_cover_actions / get_close_cover_actions.
    #
    # La #90 li aveva aggiunti per accodare il comando lamelle a quello di
    # corsa, osservando che dall'app Vimar una veneziana che scende chiude
    # anche le lamelle. Ma il gateway, ricevendo due comandi per lo stesso
    # attuatore nello stesso doaction, li tratta come una richiesta
    # contraddittoria e ferma il motore: in 3.3.1 le veneziane si bloccavano
    # a meta' corsa (#98). L'inclinazione in accompagnamento alla corsa la
    # decide la centrale Vimar, non l'integrazione.
    #
    # La corsa manda UNA sola azione. Chi vuole anche inclinare chiama
    # esplicitamente OPEN_SLAT / CLOSE_SLAT, che restano qui sotto.

    def get_open_slat_actions(self, id: str) -> list[VimarAction]:
        """Open the cover slat."""
        return [self._action(id, SLAT, "0")]

    def get_close_slat_actions(self, id: str) -> list[VimarAction]:
        """Close cover slat."""
        return [self._action(id, SLAT, "100")]

    def get_set_slat_position_actions(
        self, id: str, position: int
    ) -> list[VimarAction]:
        """Move the cover slat to a specific position."""
        return [self._action(id, SLAT, str(position))]
