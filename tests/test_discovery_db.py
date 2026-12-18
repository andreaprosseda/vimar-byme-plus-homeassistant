"""Il database dei componenti non resta mai vuoto su disco durante il discovery.

PERCHE' ESISTE
--------------
All'avvio le entita' si creano UNA volta sola, da una lettura del SQLite
locale fatta prima che il gateway abbia risposto:

    async_config_entry_first_refresh -> retrieve_data -> component_repo.get_all
    start(coordinator)                -> thread del gateway, non aspetta
    async_forward_entry_setups        -> async_add_entities, una volta sola

Fino alla 3.4 il discovery svuotava la tabella in ambientdiscovery e la
riempiva una risposta sfdiscovery alla volta. Un riavvio di HA in quella
finestra lasciava la tabella vuota su disco, e l'avvio successivo creava
zero entita' senza un errore — fino al reload della config entry.
Misurato sull'impianto di casa l'8/12/2026: 0/79 entita' vive dopo il
quarto riavvio di fila, 74/79 dopo il reload.

Qui il "riavvio" si simula aprendo una connessione NUOVA al file, che e'
esattamente quello che fa l'avvio successivo: vede solo cio' che e' stato
committato.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pytest
from vimar.database.repository.ambient_repo import AmbientRepo
from vimar.database.repository.component_repo import ComponentRepo
from vimar.database.repository.element_repo import ElementRepo
from vimar.model.enum.integration_phase import IntegrationPhase
from vimar.model.gateway.gateway_info import GatewayInfo
from vimar.model.repository.user_ambient import UserAmbient
from vimar.model.repository.user_component import UserComponent
from vimar.model.repository.user_element import UserElement
from vimar.model.web_socket.base_response import BaseResponse
from vimar.model.web_socket.request.register_request import RegisterRequest
from vimar.model.web_socket.request.sf_discovery_request import SfDiscoveryRequest
from vimar.service.handler.message_handler.message_handler import MessageHandler
from vimar.service.handler.message_handler.phase.ambient_discovery_message_handler import (
    AmbientDiscoveryMessageHandler,
)
from vimar.service.handler.message_handler.phase.sf_discovery_message_handler import (
    SfDiscoveryMessageHandler,
)

AMBIENTE = 7


# ── Il banco: repository veri su un file vero ────────────────────────────────


def _repo(percorso: Path) -> tuple[sqlite3.Connection, AmbientRepo, ComponentRepo]:
    conn = sqlite3.connect(percorso, check_same_thread=False)
    elementi = ElementRepo(conn)
    ambienti = AmbientRepo(conn)
    componenti = ComponentRepo(conn, elementi)
    conn.commit()
    return conn, ambienti, componenti


def _letti_al_prossimo_avvio(percorso: Path) -> set[int]:
    """Gli idsf che vedrebbe `first_refresh` aprendo il file adesso."""
    conn, _, componenti = _repo(percorso)
    try:
        return {c.idsf for c in componenti.get_all()}
    finally:
        conn.close()


def _righe_componenti(percorso: Path) -> int:
    conn = sqlite3.connect(percorso)
    try:
        return conn.execute("SELECT COUNT(*) FROM components").fetchone()[0]
    finally:
        conn.close()


def _fase(classe, ambienti: AmbientRepo, componenti: ComponentRepo):
    """L'handler di fase con i repository del banco al posto di `Database`."""
    fase = classe.__new__(classe)
    fase._gateway_id = "TESTBENCH0000"
    fase._user_repo = None
    fase._ambient_repo = ambienti
    fase._component_repo = componenti
    fase._element_repo = componenti.element_repo
    return fase


def _sf(idsf: int) -> dict:
    return {
        "idsf": idsf,
        "dictKey": str(idsf),
        "name": f"funzione {idsf}",
        "sftype": "SF_Light",
        "sstype": "SS_Light_Switch",
        "elements": [{"sfetype": "SFE_State_OnOff", "value": "Off", "enable": 1}],
    }


def _risposta(*idsf: int) -> BaseResponse:
    return BaseResponse(
        function="sfdiscovery",
        result=[{"idambient": AMBIENTE, "sf": [_sf(i) for i in idsf]}],
    )


def _risposta_ambienti() -> BaseResponse:
    return BaseResponse(
        function="ambientdiscovery",
        result=[
            {
                "dictKey": "0",
                "hash": "h",
                "idambient": AMBIENTE,
                "idparent": None,
                "name": "Soggiorno",
            }
        ],
    )


def _componente(idsf: int, *, senza_nome: bool = False) -> UserComponent:
    return UserComponent(
        idambient=AMBIENTE,
        dictKey=str(idsf),
        idsf=idsf,
        name=None if senza_nome else f"vecchio {idsf}",
        sftype="SF_Light",
        sstype="SS_Light_Switch",
        ambient=None,
        elements=[UserElement(1, idsf, "SFE_State_OnOff", "On", None)],
    )


VECCHI = {1, 2, 3}
PLANT = (10, 11)
LOGIC_PROGRAM = (20,)


@pytest.fixture
def banco(tmp_path):
    """Un database come lo lascia un avvio andato bene: ambienti e tre
    componenti gia' presenti."""
    percorso = tmp_path / "home_TESTBENCH0000.db"
    conn, ambienti, componenti = _repo(percorso)
    ambienti.replace_all([UserAmbient("0", "h", AMBIENTE, None, "Soggiorno")])
    componenti.replace_all([_componente(i) for i in sorted(VECCHI)])
    assert _letti_al_prossimo_avvio(percorso) == VECCHI
    yield percorso, ambienti, componenti
    conn.close()


def _discovery(handler: MessageHandler, ambienti, componenti, *risposte):
    """Fa girare ambientdiscovery e poi le risposte sfdiscovery date, come
    `message_received`: un config per messaggio, un handler di fase nuovo
    per ogni messaggio."""
    config = handler._get_supporting_config(IntegrationPhase.AMBIENT_DISCOVERY)
    _fase(AmbientDiscoveryMessageHandler, ambienti, componenti).handle_message(
        _risposta_ambienti(), config
    )
    richieste = []
    for risposta in risposte:
        config = handler._get_supporting_config(IntegrationPhase.SF_DISCOVERY)
        fase = _fase(SfDiscoveryMessageHandler, ambienti, componenti)
        richieste.append(fase.handle_message(risposta, config))
    return richieste


def _handler() -> MessageHandler:
    return MessageHandler(
        GatewayInfo(
            address="192.168.1.99",
            port="20000",
            deviceuid="TESTBENCH0000",
            plantname="Banco",
            protocolversion="3.0",
        )
    )


# ── La gara ──────────────────────────────────────────────────────────────────


def test_un_discovery_interrotto_lascia_i_componenti_di_prima(banco):
    """Il caso del 0/79: HA si ferma dopo la prima categoria.

    L'avvio successivo deve trovare i componenti dell'avvio precedente, non
    una tabella vuota. Vecchi ma presenti vuol dire entita' create e poi
    aggiornate dal gateway; vuota vuol dire zero entita' fino al reload.
    """
    percorso, ambienti, componenti = banco

    # ambientdiscovery + la risposta del Plant; il LogicProgram non arriva
    _discovery(_handler(), ambienti, componenti, _risposta(*PLANT))

    assert _letti_al_prossimo_avvio(percorso) == VECCHI


def test_a_discovery_finito_ci_sono_esattamente_i_componenti_nuovi(banco):
    """Le due categorie si sommano, e i vecchi spariscono: la sostituzione e'
    completa, non un'aggiunta."""
    percorso, ambienti, componenti = banco

    richieste = _discovery(
        _handler(), ambienti, componenti, _risposta(*PLANT), _risposta(*LOGIC_PROGRAM)
    )

    assert isinstance(richieste[0], SfDiscoveryRequest)
    assert isinstance(richieste[-1], RegisterRequest)
    assert _letti_al_prossimo_avvio(percorso) == set(PLANT) | set(LOGIC_PROGRAM)


def test_la_register_porta_tutti_i_componenti_raccolti(banco):
    """La register si costruisce DOPO la scrittura: deve vedere l'insieme
    completo, non solo l'ultima risposta."""
    _, ambienti, componenti = banco

    richieste = _discovery(
        _handler(), ambienti, componenti, _risposta(*PLANT), _risposta(*LOGIC_PROGRAM)
    )

    register = richieste[-1]
    assert {a["idsf"] for a in register.args} == set(PLANT) | set(LOGIC_PROGRAM)


def test_una_risposta_duplicata_non_duplica_le_righe(banco):
    """Il gateway puo' ripetere una risposta (vedi la register anticipata in
    test_sfdiscovery.py). Con gli insert diretti ogni ripetizione aggiungeva
    righe con lo stesso idsf, e il join di `get_all` moltiplicava gli
    elementi. La raccolta e' per idsf: l'ultima versione vince."""
    percorso, ambienti, componenti = banco

    _discovery(
        _handler(),
        ambienti,
        componenti,
        _risposta(*PLANT),
        _risposta(*PLANT),
        _risposta(*LOGIC_PROGRAM),
    )

    assert _righe_componenti(percorso) == len(PLANT) + len(LOGIC_PROGRAM)
    assert _letti_al_prossimo_avvio(percorso) == set(PLANT) | set(LOGIC_PROGRAM)


def test_un_nuovo_discovery_riparte_da_una_raccolta_vuota(banco):
    """Dopo una riconnessione l'ambientdiscovery azzera la raccolta: un
    componente tolto dall'impianto non deve sopravvivere perche' era stato
    raccolto nella sessione precedente."""
    percorso, ambienti, componenti = banco
    handler = _handler()

    _discovery(handler, ambienti, componenti, _risposta(*PLANT), _risposta(20, 21))
    handler.clean()
    _discovery(handler, ambienti, componenti, _risposta(*PLANT), _risposta(20))

    assert _letti_al_prossimo_avvio(percorso) == set(PLANT) | {20}


# ── La scrittura ─────────────────────────────────────────────────────────────


def test_una_sostituzione_fallita_lascia_i_dati_di_prima(banco):
    """`replace_all` e' una transazione sola.

    Prima erano quattro commit (cancella elementi, cancella componenti,
    inserisci componenti, inserisci elementi): un insert che falliva dopo i
    delete lasciava la tabella vuota, con l'errore solo nel log. Qui il
    nome a None viola il NOT NULL della tabella.
    """
    percorso, _, componenti = banco

    componenti.replace_all([_componente(40), _componente(41, senza_nome=True)])

    assert _letti_al_prossimo_avvio(percorso) == VECCHI


def test_una_sostituzione_degli_ambienti_fallita_lascia_quelli_di_prima(banco):
    """Lo stesso difetto sugli ambienti.

    `get_all` mette in join i componenti con gli ambienti: con la tabella
    ambienti vuota i componenti ci sono ma non si vedono, e l'avvio successivo
    crea zero entita' esattamente come con la tabella componenti vuota.
    """
    percorso, ambienti, _ = banco

    ambienti.replace_all(
        [
            UserAmbient("1", "h", 8, None, "Cucina"),
            UserAmbient("2", "h", 9, None, None),  # name e' NOT NULL
        ]
    )

    assert _letti_al_prossimo_avvio(percorso) == VECCHI


# ── Chi legge mentre il gateway scrive ───────────────────────────────────────


def test_chi_legge_durante_la_scrittura_vede_il_vecchio_o_il_nuovo(
    tmp_path, monkeypatch
):
    """Il guasto misurato l'8/12/2026 alle 19:38, dopo il deploy della
    transazione unica: 29/79 entita' vive, e quelle vive erano ESATTAMENTE le
    prime 23 righe in ordine di inserimento.

    Il thread del gateway scrive e il loop di HA legge (`retrieve_data` ->
    `get_all`) sulla STESSA connessione: una connessione vede le proprie
    modifiche non ancora committate, quindi la transazione non isolava
    niente. Chi legge deve passare da un'altra connessione, che vede solo
    cio' che e' committato.

    La lettura si fa scattare DENTRO la transazione con un elemento spia: il
    suo `to_tuple` gira mentre gli elementi vengono inseriti. Il test
    controlla anche di essere davvero dentro la transazione, altrimenti
    passerebbe senza provare niente.
    """
    import vimar.database.database as modulo_database
    from vimar.database.database import Database

    monkeypatch.setattr(
        modulo_database, "get_file_path", lambda nome: str(tmp_path / nome)
    )
    gateway = "LETTURA0000"
    db = Database.instance(gateway)
    try:
        db.ambient_repo.replace_all(
            [UserAmbient("0", "h", AMBIENTE, None, "Soggiorno")]
        )
        db.component_repo.replace_all([_componente(i) for i in sorted(VECCHI)])

        visti: list[tuple[set[int], bool]] = []

        class ElementoSpia(UserElement):
            def to_tuple(self) -> tuple:
                letti = {c.idsf for c in db.component_repo.get_all()}
                visti.append((letti, db._connection.in_transaction))
                return super().to_tuple()

        spia = _componente(50)
        spia.elements = [ElementoSpia(1, 50, "SFE_State_OnOff", "On", None)]
        db.component_repo.replace_all([_componente(40), spia])

        assert visti, "la spia non e' scattata"
        letti, in_transazione = visti[0]
        assert in_transazione, (
            "la lettura e' avvenuta fuori dalla transazione: il test non prova nulla"
        )
        assert letti == VECCHI, f"durante la scrittura si e' letto {letti}"
        assert {c.idsf for c in db.component_repo.get_all()} == {40, 50}
    finally:
        Database.remove(gateway)
