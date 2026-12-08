"""I messaggi che finiscono davvero sul filo, non solo l'intenzione di HA.

`test_actions.py` si ferma al confine dell'integrazione: verifica che
`cover.close_cover` produca un `ActionType.CLOSE` con gli argomenti giusti.
Quello che succede DOPO — quale `SFE_Cmd_*` e con quale valore finisce nel
messaggio `doaction` — non era coperto da nessun test, perche' il client
fittizio del banco intercetta la chiamata prima degli action handler.

Questo file copre quel pezzo: `ActionType` in ingresso, lista di `VimarAction`
in uscita.

Gli handler si istanziano con `__new__` e non con il costruttore: `__init__`
apre il database SQLite del gateway (`Database.instance`) per i metodi che
leggono componenti e credenziali, mentre la costruzione delle azioni non tocca
nulla di tutto cio'. Costruire l'oggetto senza il database tiene il test sul
punto che interessa e ne fa fallire la premessa nel momento in cui qualcuno
dovesse spostare la logica dentro `__init__`.
"""

from __future__ import annotations

from dataclasses import dataclass

import pytest
from vimar.model.enum.action_type import ActionType
from vimar.model.enum.sfetype_enum import SfeType
from vimar.service.handler.action_handler.shutter.ss_shutter_position_action_handler import (
    SsShutterPositionActionHandler,
)
from vimar.service.handler.action_handler.shutter.ss_shutter_slat_position_action_handler import (
    SsShutterSlatPositionActionHandler,
)
from vimar.service.handler.action_handler.shutter.ss_shutter_slat_without_position_action_handler import (
    SsShutterSlatWithoutPositionActionHandler,
)


@dataclass
class _Componente:
    """Il minimo che un action handler guarda: l'id, il tipo, e per i valori
    numerici scrivibili l'idsf su cui mandare il comando piu' il pavimento che
    il gateway dichiara."""

    id: str = "1042"
    device_name: str = ""
    main_id: str = "1042"
    native_min_value: float = 0


def _handler(classe):
    return object.__new__(classe)


def _coppie(azioni) -> list[tuple[str, str]]:
    """Le azioni in forma leggibile: (sfetype, valore)."""
    return [(a.sfetype, a.value) for a in azioni]


# ── Tapparella semplice: nessuna lamella, nessun comando in piu' ─────────────


@pytest.mark.parametrize(
    ("azione", "atteso"),
    [
        (ActionType.OPEN, [(SfeType.CMD_SHUTTER.value, "0")]),
        (ActionType.CLOSE, [(SfeType.CMD_SHUTTER.value, "100")]),
        (ActionType.STOP, [(SfeType.CMD_SHUTTER.value, "Stop")]),
    ],
)
def test_tapparella_semplice_manda_un_solo_comando(azione, atteso):
    """Contro-prova della correzione della #90: le tapparelle senza lamelle
    non devono aver preso comandi in piu' per effetto collaterale."""
    handler = _handler(SsShutterPositionActionHandler)
    assert _coppie(handler.get_actions(_Componente(), azione)) == atteso


# ── Frangisole: la corsa e le lamelle sono due gesti (issue #90, poi #98) ────
#
# La #90 partiva da un'osservazione giusta — dall'app Vimar una veneziana che
# scende chiude anche le lamelle — e ne traeva la conclusione sbagliata: che
# fosse l'integrazione a dover mandare i due comandi. Non e' cosi'. Il gateway
# riceve due comandi per lo stesso attuatore nello stesso doaction, li tratta
# come una richiesta contraddittoria e ferma il motore: la veneziana si bloccava
# a meta' corsa (#98, 3.3.1). L'inclinazione in accompagnamento alla corsa la
# decide la centrale Vimar, non noi.
#
# Il difetto stava in DUE handler con lo stesso codice, e nei database reali il
# tipo con posizione e' il piu' diffuso: 33 componenti su 3 impianti contro 23
# su 2. Questo test li copre entrambi, perche' una fix su uno solo ha gia'
# lasciato passare il secondo.


@pytest.mark.parametrize(
    ("classe", "sfe_corsa", "giu", "su"),
    [
        (SsShutterSlatPositionActionHandler, SfeType.CMD_SHUTTER, "100", "0"),
        (
            SsShutterSlatWithoutPositionActionHandler,
            SfeType.CMD_SHUTTER_WITHOUT_POSITION,
            "Down",
            "Up",
        ),
    ],
)
def test_la_corsa_non_trascina_le_lamelle(classe, sfe_corsa, giu, su):
    """Issue #98: accodare il comando lamelle a quello di corsa ferma la
    veneziana a meta'. La corsa manda UNA sola azione."""
    handler = _handler(classe)
    assert _coppie(handler.get_actions(_Componente(), ActionType.CLOSE)) == [
        (sfe_corsa.value, giu)
    ]
    assert _coppie(handler.get_actions(_Componente(), ActionType.OPEN)) == [
        (sfe_corsa.value, su)
    ]


def test_frangisole_la_sola_inclinazione_resta_isolata():
    """Muovere le lamelle non deve muovere la tapparella: l'accoppiamento
    vale in un verso solo."""
    handler = _handler(SsShutterSlatPositionActionHandler)
    azioni = handler.get_actions(_Componente(), ActionType.SET_SLAT_POSITION, "70")
    assert _coppie(azioni) == [(SfeType.CMD_SLAT.value, "70")]


def test_frangisole_stop_non_tocca_le_lamelle():
    """Uno stop a meta' corsa e' una richiesta di fermarsi, non di inclinare."""
    handler = _handler(SsShutterSlatPositionActionHandler)
    azioni = handler.get_actions(_Componente(), ActionType.STOP)
    assert _coppie(azioni) == [(SfeType.CMD_SHUTTER.value, "Stop")]


def test_frangisole_set_position_non_tocca_le_lamelle():
    """Portare la tapparella a una quota intermedia lascia decidere
    l'inclinazione a chi l'ha chiesta."""
    handler = _handler(SsShutterSlatPositionActionHandler)
    azioni = handler.get_actions(_Componente(), ActionType.SET_POSITION, "30")
    assert _coppie(azioni) == [(SfeType.CMD_SHUTTER.value, "30")]


# ── I valori numerici scrivibili: #95 e #101 ─────────────────────────────────
#
# `_action` applica `str(value)` sul risultato, quindi il formato lo decide
# l'action handler. E' lo stesso punto in cui la #87 si era rotta: Home
# Assistant arrotonda allo step e consegna 50.000000000000001, che il gateway
# rifiuta con IP_CONNECTOR_ERR_ELEMENT_VALUE.


def test_il_setpoint_umidita_viene_formattato_a_un_decimale():
    """Review Focus 1 — stesso difetto della #87.

    Le specifiche danno a `SFE_Cmd_HumiditySetpoint` step 0.1: un decimale,
    non diciassette.
    """
    from vimar.service.handler.action_handler.sensor.sensor_action_handler import (
        SensorActionHandler,
    )

    handler = _handler(SensorActionHandler)
    componente = _Componente(id="1042_humidity_setpoint", main_id="1042")
    azioni = handler.get_actions(
        componente, ActionType.SET_NUMBER_VALUE, 50.000000000000001
    )
    assert _coppie(azioni) == [(SfeType.CMD_HUMIDITY_SETPOINT.value, "50.0")]


def test_il_setpoint_umidita_al_massimo_resta_nel_range():
    """Il comando accetta fino a 100.0 — lo stato si ferma a 99.9, ma e' il
    comando che si invia."""
    from vimar.service.handler.action_handler.sensor.sensor_action_handler import (
        SensorActionHandler,
    )

    handler = _handler(SensorActionHandler)
    componente = _Componente(id="1042_humidity_setpoint", main_id="1042")
    azioni = handler.get_actions(componente, ActionType.SET_NUMBER_VALUE, 100)
    assert _coppie(azioni) == [(SfeType.CMD_HUMIDITY_SETPOINT.value, "100.0")]


def test_il_livello_analogico_viene_inviato_intero():
    """Review Focus 2 — `SFE_Cmd_Value` e' integer step 1.

    Mandare "50.5" su un elemento dichiarato intero fa rispondere il gateway
    IP_CONNECTOR_ERR_ELEMENT_VALUE.
    """
    from vimar.service.handler.action_handler.automation.ss_automation_output_control_action_handler import (
        SsAutomationOutputControlActionHandler,
    )

    handler = _handler(SsAutomationOutputControlActionHandler)
    componente = _Componente(id="1042_value", main_id="1042")
    azioni = handler.get_actions(componente, ActionType.SET_NUMBER_VALUE, 50.5)
    assert _coppie(azioni) == [(SfeType.CMD_VALUE.value, "51")]


def test_il_livello_analogico_non_scende_sotto_il_minimo_dichiarato():
    """Review Focus 5 — `SFE_State_MinimumDimmingValue` alza il pavimento.

    Il minimo viaggia sul componente, non si rilegge dal database: l'handler
    costruisce il messaggio, non interroga il gateway.
    """
    from vimar.service.handler.action_handler.automation.ss_automation_output_control_action_handler import (
        SsAutomationOutputControlActionHandler,
    )

    handler = _handler(SsAutomationOutputControlActionHandler)
    componente = _Componente(id="1042_value", main_id="1042", native_min_value=20)
    azioni = handler.get_actions(componente, ActionType.SET_NUMBER_VALUE, 5)
    assert _coppie(azioni) == [(SfeType.CMD_VALUE.value, "20")]
