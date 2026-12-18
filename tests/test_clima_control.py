"""Il regolatore climatico generale: `SS_Clima_Control` (issue #97 e #100).

Sono la stessa segnalazione su due issue — il Vimar 01465, 3M DIN. Stava fra
gli SsType senza mapper e produceva zero entita': si vedeva nell'app VIEW e
non in Home Assistant.

Le sei funzioni chieste in #97, e nient'altro di questo giro:

  1. acceso/spento del regolatore      SFE_Cmd_HVACModeControl -> Off
  2. temperatura attuale               SFE_State_WaterTemperature
  3. temperatura esterna               SFE_State_ExternalTemperature
  4. setpoint acqua di riscaldamento   SFE_State_WaterSetpoint
  5. modo automatico/manuale           SFE_Cmd_HVACModeControl
  6. stato di funzionamento            SFE_State_OutStatus

Il tipo ne offre molti altri — le quattro coppie di setpoint fissi e
modulanti, i programmi settimanali — che restano fuori.

Due cose che le specifiche dicono e che vanno lette con attenzione, perche'
per questo SsType le liste di valori sono RISTRETTE rispetto all'elemento
generico di SF_Clima:

  SFE_State_HVACMode        Auto / Comfort / Economy / Off   (gli stessi 4
                            del comando: nessuna asimmetria da gestire)
  SFE_State_ChangeOverMode  Heating / Cooling                (niente "Dead
                            zone", che vale per SS_Clima_Zone)
"""

from __future__ import annotations

import pytest
from helpers.ha_harness import action_type_prefissato
from homeassistant.components.climate import HVACMode
from homeassistant.const import ATTR_ENTITY_ID
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError


def _stato(hass: HomeAssistant, entity_id: str):
    stato = hass.states.get(entity_id)
    assert stato is not None, f"{entity_id} non risulta caricata"
    return stato


async def _comanda(
    hass: HomeAssistant, domain: str, service: str, entity_id: str, **dati
) -> None:
    await hass.services.async_call(
        domain, service, {ATTR_ENTITY_ID: entity_id, **dati}, blocking=True
    )
    await hass.async_block_till_done()


# ── Le entita' prodotte ──────────────────────────────────────────────────────


async def test_il_regolatore_diventa_un_climate(hass: HomeAssistant, eid) -> None:
    """Issue #97: il dispositivo non compariva affatto."""
    stato = _stato(hass, eid("clima_control_auto", "climate"))

    assert stato.state == HVACMode.HEAT
    assert stato.attributes["current_temperature"] == 42.5


async def test_lo_spento_si_legge_dal_modo_non_dallo_stato_uscita(
    hass: HomeAssistant, eid
) -> None:
    """`SFE_State_OutStatus` a `Off` significa "non sta scaldando adesso", non
    "il regolatore e' spento": a spegnere e' `SFE_State_HVACMode`."""
    assert _stato(hass, eid("clima_control_spento", "climate")).state == HVACMode.OFF


async def test_le_temperature_di_contorno_diventano_sensori(
    hass: HomeAssistant, eid
) -> None:
    """Punti 3 e 4 della #97. Il setpoint acqua e' un sensore e non un target
    del climate: le specifiche danno `SFE_State_WaterSetpoint` come State e
    non esiste un `SFE_Cmd_WaterSetpoint`, quindi non e' scrivibile."""
    esterna = _stato(hass, eid("clima_control_auto", "sensor", "external_temperature"))
    assert float(esterna.state) == 6.3

    setpoint = _stato(hass, eid("clima_control_auto", "sensor", "water_setpoint"))
    assert float(setpoint.state) == 45.0


async def test_lo_stato_di_funzionamento_diventa_un_sensore(
    hass: HomeAssistant, eid
) -> None:
    """Punto 6 della #97. Per specifica su questo SsType i valori sono
    Off / Cool / Heat."""
    stato = _stato(hass, eid("clima_control_auto", "sensor", "out_status"))
    assert stato.state == "Heat"


async def test_i_modi_comandabili_sono_i_quattro_delle_specifiche(
    hass: HomeAssistant, eid
) -> None:
    """`SFE_Cmd_HVACModeControl` ammette Auto, Comfort, Economy, Off — e
    nient'altro. Mandare un valore fuori elenco fa rispondere il gateway
    IP_CONNECTOR_ERR_ELEMENT_VALUE."""
    stato = _stato(hass, eid("clima_control_auto", "climate"))
    assert set(stato.attributes["preset_modes"]) == {"Auto", "Comfort", "Economy"}


# ── I comandi ────────────────────────────────────────────────────────────────


async def test_spegnere_manda_off_sul_comando_del_modo(
    hass: HomeAssistant, eid, client
) -> None:
    """Issue #100: il segnalatore voleva comandare AUTO/OFF da Home Assistant."""
    ActionType = action_type_prefissato()
    entity_id = eid("clima_control_auto", "climate")

    await _comanda(hass, "climate", "set_hvac_mode", entity_id, hvac_mode="off")

    chiamate = [c for c in client.chiamate if c[1] == ActionType.SET_HVAC_MODE]
    assert chiamate, f"nessun SET_HVAC_MODE fra {client.chiamate}"


async def test_cambiare_preset_manda_il_valore_del_modo(
    hass: HomeAssistant, eid, client
) -> None:
    ActionType = action_type_prefissato()
    entity_id = eid("clima_control_auto", "climate")

    await _comanda(hass, "climate", "set_preset_mode", entity_id, preset_mode="Economy")

    chiamate = [c for c in client.chiamate if c[1] == ActionType.SET_PRESET_MODE]
    assert chiamate, f"nessun SET_PRESET_MODE fra {client.chiamate}"
    assert "Economy" in str(chiamate[-1][2])


async def test_senza_permesso_il_cambio_stagione_non_parte(
    hass: HomeAssistant, eid, client
) -> None:
    """Review Focus 3, nella forma che le specifiche giustificano.

    Il piano la descriveva come "zona neutra", ma `Dead zone` non e' un valore
    di questo SsType: quello che esiste davvero e' `SFE_Cmd_ChangeOverMode`
    con `enable` falso, cioe' il gateway che dice "questo comando non ti e'
    permesso". Si controlla sul componente PRIMA di costruire l'azione, come
    la #85, e non si manda per poi leggere l'errore.
    """
    entity_id = eid("clima_control_senza_cambio_stagione", "climate")
    stato = _stato(hass, entity_id)
    assert HVACMode.COOL not in stato.attributes["hvac_modes"], (
        "senza permesso il freddo non va nemmeno offerto"
    )

    prima = len(client.chiamate)
    with pytest.raises(HomeAssistantError):
        await _comanda(hass, "climate", "set_hvac_mode", entity_id, hvac_mode="cool")
    assert len(client.chiamate) == prima, "il comando e' partito comunque"


async def test_senza_cambio_stagione_lo_spegnimento_resta_possibile(
    hass: HomeAssistant, eid, client
) -> None:
    """Il difetto della #85: il gate sui permessi bloccava anche turn_off."""
    ActionType = action_type_prefissato()
    entity_id = eid("clima_control_senza_cambio_stagione", "climate")

    await _comanda(hass, "climate", "set_hvac_mode", entity_id, hvac_mode="off")

    chiamate = [c for c in client.chiamate if c[1] == ActionType.SET_HVAC_MODE]
    assert chiamate, "senza cambio stagione non si riesce nemmeno a spegnere"


# ── Robustezza ───────────────────────────────────────────────────────────────


async def test_uno_stato_fuori_elenco_non_fa_sparire_l_entita(
    hass: HomeAssistant, eid
) -> None:
    """Review Focus 4, riformulata.

    Il piano la poneva come asimmetria documentata fra comando e stato: le
    specifiche dicono il contrario, per `SS_Clima_Control` lo stato ammette
    gli stessi quattro valori del comando. Resta valida come difesa da un
    gateway che manda qualcosa fuori elenco: non deve sollevare durante il
    mapping, perche' un'eccezione la' porta via l'entita' intera.
    """
    stato = _stato(hass, eid("clima_control_stato_fuori_elenco", "climate"))
    assert stato.state in list(HVACMode) + ["unknown"]


def test_non_si_espongono_i_setpoint_fissi_e_modulanti(entita, componenti) -> None:
    """Il tipo offre anche le quattro coppie Fixed*/Mod* e i programmi
    settimanali. Restano fuori da questo giro: #97 chiede sei funzioni, e
    un'entita' in piu' per ciascuna sarebbe rumore che nessuno ha chiesto."""
    idsf = {c.idsf for c in componenti if c.sstype == "SS_Clima_Control"}
    assert idsf, "il fixture non ha SS_Clima_Control: il test non proverebbe nulla"
    nomi = [
        str(e.id) for e in entita if str(e.id).split("_")[0] in {str(i) for i in idsf}
    ]
    vietati = [n for n in nomi if "fixed" in n.lower() or "program" in n.lower()]
    assert not vietati, f"entita' fuori dalle sei chieste: {vietati}"


# ── Correzioni dopo la review ────────────────────────────────────────────────


async def test_il_regolatore_si_accende_e_si_spegne_dal_tasto(
    hass: HomeAssistant, eid
) -> None:
    """`climate.turn_on`/`turn_off` devono funzionare.

    Senza TURN_ON/TURN_OFF fra le `supported_features`, il tasto power della
    card e qualunque automazione che chiami `climate.turn_off` falliscono con
    ServiceNotSupported, e resta solo `set_hvac_mode: off`. E' il punto 1
    della #97, cioe' la funzione principale del dispositivo.
    """
    entity_id = eid("clima_control_auto", "climate")

    await _comanda(hass, "climate", "turn_off", entity_id)
    await _comanda(hass, "climate", "turn_on", entity_id)


def test_il_permesso_guarda_il_cambio_stagione_non_il_modo(componenti) -> None:
    """Il gate di `climate.set_hvac_mode` usa `permission_granted` SOLO per il
    passaggio caldo/freddo, cioe' per `SFE_Cmd_ChangeOverMode`.

    Agganciarlo a `SFE_Cmd_HVACModeControl` e' la #85 rifatta: su un impianto
    che concede il cambio stagione ma non il comando del modo, Home Assistant
    offrirebbe "Raffrescamento" e poi lo rifiuterebbe con un messaggio sui
    permessi che non c'entra.
    """
    from vimar.mapper.clima.ss_clima_control_mapper import SsClimaControlMapper

    mapper = SsClimaControlMapper()
    componente = next(c for c in componenti if c.name == "clima_control_auto")
    assert mapper.can_change_mode(componente) is True
    climate = mapper.from_obj(componente)[0]
    assert climate.permission_granted == mapper.can_change_mode(componente), (
        "permission_granted e can_change_mode devono guardare lo stesso "
        "elemento: SFE_Cmd_ChangeOverMode"
    )


def test_le_opzioni_dello_stato_uscita_sono_le_tre_delle_specifiche(
    componenti,
) -> None:
    """Per `SS_Clima_Control` le specifiche ammettono Off / Cool / Heat.
    `Heat + Boost` e `Cool + Boost` appartengono all'elemento generico di
    SF_Clima, non a questo sottoinsieme."""
    from vimar.mapper.clima.ss_clima_control_mapper import SsClimaControlMapper

    componente = next(c for c in componenti if c.name == "clima_control_auto")
    entita = SsClimaControlMapper().from_obj(componente)
    out_status = next(e for e in entita if str(e.id).endswith("_out_status"))
    assert set(out_status.options) == {"Off", "Cool", "Heat"}
