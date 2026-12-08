"""La piattaforma `number`: i valori del gateway che si leggono E si scrivono.

Due segnalazioni diverse, la stessa forma. Dalle specifiche Vimar:

    SFE_Cmd_HumiditySetpoint   floating  0 … 100.0  step 0.1  (%)   issue #95
    SFE_Cmd_Value              integer   0 … 100    step 1    (%)   issue #101

`SFE_State_HumiditySetpoint` esisteva gia' come sensore in sola lettura: la
soglia impostata dall'app Vimar si vedeva, ma non si poteva cambiare. Dove il
gateway espone anche il COMANDO, l'entita' giusta e' un `number`, e il sensore
in sola lettura non serve piu' — due entita' per lo stesso valore sono una
copia che si disallinea.

Per l'uscita analogica vale il contrario sull'acceso/spento: per specifica
`SFE_Cmd_Value` "does not allow load on/off, performs only a load control
function", quindi lo `switch` resta un'entita' a se' e il `number` porta solo
il livello.
"""

from __future__ import annotations

import pytest
from homeassistant.core import HomeAssistant


def _stato(hass: HomeAssistant, entity_id: str):
    stato = hass.states.get(entity_id)
    assert stato is not None, f"{entity_id} non risulta caricata"
    return stato


def _valore(hass: HomeAssistant, entity_id: str) -> float:
    """Il valore come numero, non come stringa.

    Home Assistant rende lo stato di un `number` passando per float, quindi un
    Decimal("50") si legge "50.0" e un Decimal("50.0") pure. Incastrare la
    stringa nel test lo legherebbe a quel passaggio di conversione invece che
    al valore, che e' la cosa che il gateway ci manda.
    """
    return float(_stato(hass, entity_id).state)


# ── #95: il setpoint di umidita' ─────────────────────────────────────────────


async def test_il_setpoint_umidita_scrivibile_diventa_un_number(
    hass: HomeAssistant, eid
) -> None:
    """Col comando abilitato nasce un `number`, coi limiti delle specifiche."""
    entity_id = eid("umidita_con_soglia_scrivibile", "number", "humidity_setpoint")
    stato = _stato(hass, entity_id)

    assert _valore(hass, entity_id) == 50.0
    assert stato.attributes["min"] == 0
    assert stato.attributes["max"] == 100.0
    assert stato.attributes["step"] == 0.1
    assert stato.attributes["unit_of_measurement"] == "%"


async def test_il_setpoint_umidita_scrivibile_non_resta_anche_un_sensore(
    hass: HomeAssistant, eid, componenti
) -> None:
    """Niente doppione: dove c'e' il `number`, il sensore in sola lettura
    sparisce. Lo stesso valore su due entita' si disallinea alla prima
    scrittura, perche' solo una delle due torna indietro dal gateway."""
    from homeassistant.helpers import entity_registry as er

    idsf = next(c.idsf for c in componenti if c.name == "umidita_con_soglia_scrivibile")
    reg = er.async_get(hass)
    domini = {
        e.domain
        for e in reg.entities.values()
        if e.platform == "vimar_byme_plus" and str(idsf) in e.unique_id
    }
    assert "number" in domini
    assert domini == {"number", "sensor"}, (
        f"attesi il number del setpoint e il sensore della lettura, trovato {domini}"
    )


async def test_il_setpoint_umidita_in_sola_lettura_resta_solo_sensore(
    hass: HomeAssistant, eid
) -> None:
    """Senza il comando non si inventa un controllo: il firmware che pubblica
    solo `SFE_State_HumiditySetpoint` tiene il sensore che ha oggi."""
    entity_id = eid("umidita_con_soglia", "sensor", "humidity_setpoint")
    assert _stato(hass, entity_id).state == "50.0"


async def test_anche_ss_clima_humidity_produce_il_number(
    hass: HomeAssistant, eid
) -> None:
    """`SS_Clima_Humidity` era fra i NON_MAPPATI e produceva zero entita'.
    Le specifiche gli danno gli stessi 7 elementi di `SS_Sensor_Humidity`."""
    entity_id = eid(
        "clima_umidita_con_soglia_scrivibile", "number", "humidity_setpoint"
    )
    stato = _stato(hass, entity_id)

    assert _valore(hass, entity_id) == 55.0
    assert stato.attributes["max"] == 100.0
    assert stato.attributes["step"] == 0.1


# ── #101: il livello dell'uscita analogica ───────────────────────────────────


async def test_il_livello_dell_uscita_analogica_diventa_un_number(
    hass: HomeAssistant, eid
) -> None:
    """Intero, passo 1, come dicono le specifiche per `SFE_Cmd_Value`."""
    entity_id = eid("uscita_a_meta", "number", "value")
    stato = _stato(hass, entity_id)

    assert _valore(hass, entity_id) == 50
    assert stato.attributes["min"] == 0
    assert stato.attributes["max"] == 100
    assert stato.attributes["step"] == 1


async def test_lo_switch_dell_uscita_analogica_resta(hass: HomeAssistant, eid) -> None:
    """Per specifica `SFE_Cmd_Value` non comanda l'acceso/spento: il livello
    si aggiunge allo switch, non lo sostituisce."""
    assert _stato(hass, eid("uscita_a_meta", "switch")).state == "on"
    assert _stato(hass, eid("uscita_al_minimo", "switch")).state == "off"


async def test_il_minimo_dichiarato_alza_il_pavimento(hass: HomeAssistant, eid) -> None:
    """`SFE_State_MinimumDimmingValue` e' opzionale (integer 1..100): quando
    il gateway lo dichiara, e' quello il minimo che accetta."""
    con_minimo = _stato(hass, eid("uscita_con_minimo_dichiarato", "number", "value"))
    assert con_minimo.attributes["min"] == 20

    senza = _stato(hass, eid("uscita_a_meta", "number", "value"))
    assert senza.attributes["min"] == 0


async def test_una_rampa_in_corso_non_fa_sparire_il_number(
    hass: HomeAssistant, eid
) -> None:
    """`SFE_State_Value` non e' solo un numero.

    Le specifiche ammettono anche `Change up` e `Change down`, che il gateway
    manda mentre la rampa e' in corso ("show value modification in progress").
    Un `Decimal("Change up")` solleverebbe `InvalidOperation` durante il
    mapping e porterebbe via l'entita' intera, non solo il valore: il number
    deve restare, con valore sconosciuto finche' la rampa non finisce.
    """
    stato = _stato(hass, eid("uscita_in_rampa", "number", "value"))
    assert stato.state == "unknown"
    assert stato.attributes["max"] == 100


# ── La canary: chi produce un `number` ───────────────────────────────────────

PRODUCONO_NUMBER = {
    "SS_Sensor_Humidity",
    "SS_Clima_Humidity",
    "SS_Automation_OutputControl",
}


def test_solo_questi_sstype_producono_un_number(entita) -> None:
    """Se l'elenco cambia, qualcuno lo ha deciso: che si veda nel diff."""
    from vimar.model.component.vimar_number import VimarNumber

    trovati = {e.device_name for e in entita if isinstance(e, VimarNumber)}
    assert trovati == PRODUCONO_NUMBER, (
        f"l'elenco di chi produce un number e' cambiato: {trovati ^ PRODUCONO_NUMBER}"
    )


def test_un_number_non_e_anche_un_sensore(entita) -> None:
    """`VimarData.get_sensors()` seleziona per isinstance: se `VimarNumber`
    ereditasse da `VimarSensor`, ogni number arriverebbe a Home Assistant
    anche come sensore e lo stesso valore comparirebbe due volte."""
    from vimar.model.component.vimar_number import VimarNumber
    from vimar.model.component.vimar_sensor import VimarSensor

    numeri = [e for e in entita if isinstance(e, VimarNumber)]
    assert numeri, "il fixture non ha number: il test non proverebbe nulla"
    for n in numeri:
        assert not isinstance(n, VimarSensor), (
            f"{n.name}: un VimarNumber non deve essere anche un VimarSensor"
        )


@pytest.mark.parametrize(
    "slug",
    ["umidita", "umidita_con_soglia"],
)
def test_i_firmware_senza_comando_non_guadagnano_un_number(
    entita, componenti, slug
) -> None:
    """I 20 impianti reali non hanno `SFE_Cmd_HumiditySetpoint`: non devono
    guadagnare un'entita' ferma su `unknown` per sempre."""
    from vimar.model.component.vimar_number import VimarNumber

    idsf = next(c.idsf for c in componenti if c.name == slug)
    numeri = [
        e
        for e in entita
        if isinstance(e, VimarNumber) and str(e.id).split("_")[0] == str(idsf)
    ]
    assert numeri == [], f"{slug} non espone il comando, non deve avere un number"


# ── Correzioni dopo la review ────────────────────────────────────────────────


def test_un_setpoint_umidita_non_numerico_non_ferma_tutto(componenti) -> None:
    """Un valore non convertibile deve restare None, non sollevare.

    Il raggio d'azione non e' l'entita' ma l'integrazione intera:
    `SensorMapper.from_obj` cattura solo `NotImplementedError`, quindi un
    `InvalidOperation` risale fino a `coordinator._update_data`, che e' un
    callback senza try/except. `async_set_updated_data` non viene chiamato e
    NESSUNA entita' del gateway si aggiorna piu', finche' quel valore resta
    nel database. Lo stesso difetto e' gia' evitato in `level_value` del
    mapper dell'uscita analogica e in `_numero` del regolatore.
    """
    import copy

    from vimar.mapper.sensor.ss_sensor_humidity_mapper import SsSensorHumidityMapper

    # `componenti` e' una fixture di sessione: si lavora su una copia, o i
    # test successivi vedono i valori guasti.
    componente = copy.deepcopy(
        next(c for c in componenti if c.name == "umidita_con_soglia_scrivibile")
    )
    for elemento in componente.elements:
        if elemento.sfetype in (
            "SFE_State_HumiditySetpoint",
            "SFE_State_Humidity",
        ):
            elemento.value = "Change up"

    mapper = SsSensorHumidityMapper()
    assert mapper.setpoint_value(componente) is None
    assert mapper.native_value(componente) is None
    assert mapper.from_obj(componente), "il componente non deve sparire"


def test_dove_nasce_il_number_il_sensore_del_setpoint_non_c_e(componenti) -> None:
    """La versione forte di quello che il test sui domini non provava.

    Confrontare un insieme di domini non basta: il sensore della LETTURA c'e'
    comunque, quindi `{"number", "sensor"}` resterebbe vero anche se il
    mapper producesse ANCHE il sensore del setpoint. Qui si contano le entita'
    che portano quel suffisso.
    """
    from vimar.mapper.sensor.ss_sensor_humidity_mapper import SsSensorHumidityMapper
    from vimar.model.component.vimar_number import VimarNumber

    componente = next(
        c for c in componenti if c.name == "umidita_con_soglia_scrivibile"
    )
    setpoint = [
        e
        for e in SsSensorHumidityMapper().from_obj(componente)
        if str(e.id).endswith("_humidity_setpoint")
    ]
    assert len(setpoint) == 1, f"attesa una sola entita' per il setpoint: {setpoint}"
    assert isinstance(setpoint[0], VimarNumber)
