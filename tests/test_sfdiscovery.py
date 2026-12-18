"""La coda delle `sfcategory` nel discovery (PR #94).

Il gateway onora SOLO la prima `sfcategory` di una `sfdiscovery` e ignora in
silenzio le altre. Misurato sul campo: chiedendo
`args=[Plant, LogicProgram]` tornano 153 funzioni e nessun programma logico,
mentre chiedendo `args=[LogicProgram]` da solo ne tornano 13. Da qui la coda:
una categoria per richiesta, e `register` solo quando sono finite.

Qui si verifica la coda e non il protocollo: `MessageHandler.__init__` non
tocca il database (assegna campi e genera un token casuale), quindi si
costruisce per davvero. Gli handler di fase invece aprono il SQLite del
gateway nel costruttore, e si istanziano con `__new__` — come in
`test_action_handlers.py` — perche' la scelta della richiesta successiva non
dipende da nulla di quello che il database contiene.
"""

from __future__ import annotations

from vimar.model.enum.integration_phase import IntegrationPhase
from vimar.model.gateway.gateway_info import GatewayInfo
from vimar.model.web_socket.request.register_request import RegisterRequest
from vimar.model.web_socket.request.sf_discovery_request import SfDiscoveryRequest
from vimar.service.handler.message_handler.message_handler import (
    SF_CATEGORIES,
    MessageHandler,
)
from vimar.service.handler.message_handler.phase.sf_discovery_message_handler import (
    SfDiscoveryMessageHandler,
)


def _message_handler() -> MessageHandler:
    gateway = GatewayInfo(
        address="192.168.1.99",
        port="20000",
        deviceuid="TESTBENCH0000",
        plantname="Banco",
        protocolversion="3.0",
    )
    return MessageHandler(gateway)


def _fase_sfdiscovery() -> SfDiscoveryMessageHandler:
    """L'handler della fase, senza il database che aprirebbe il costruttore."""
    fase = SfDiscoveryMessageHandler.__new__(SfDiscoveryMessageHandler)
    fase.collect_components = lambda _messaggio, _raccolta: None
    fase.save_components = lambda _componenti: None
    fase.get_all_components = list
    fase.get_all_ambient_ids = lambda: [0]
    return fase


def _categoria_chiesta(
    handler: MessageHandler, phase: IntegrationPhase = IntegrationPhase.SF_DISCOVERY
) -> str | None:
    """La `sfcategory` che finisce nella richiesta costruita per questa fase.

    E' quello che fa `message_received`: un config per ogni messaggio, e
    l'handler di fase ci legge dentro la categoria da chiedere.
    """
    return handler._get_supporting_config(phase).sfcategory


def test_ogni_categoria_viene_chiesta_una_volta_sola():
    """Una categoria per richiesta, nell'ordine dichiarato — e una sola volta,
    qualunque sia il numero di risposte `sfdiscovery` che arrivano.

    Il gateway puo' mandarne due per la stessa richiesta, o un messaggio
    residuo della sessione precedente puo' arrivare dopo la riconnessione.
    Se la coda avanzasse contando le risposte, una risposta in piu'
    consumerebbe una categoria mai chiesta: le sue funzioni non arriverebbero
    mai, e senza nessun errore visibile. La categoria si consuma quando viene
    CHIESTA, non quando viene risposta.

    Quello che questo NON garantisce sta nel test sulla register anticipata,
    piu' sotto: la coda vuota vuol dire "tutte chieste", non "tutte risposte".
    """
    handler = _message_handler()

    # La prima la chiede l'ambientdiscovery, le altre le risposte successive.
    chieste = [_categoria_chiesta(handler, IntegrationPhase.AMBIENT_DISCOVERY)]
    for _ in range(len(SF_CATEGORIES) + 2):
        chieste.append(_categoria_chiesta(handler))

    assert [c for c in chieste if c] == list(SF_CATEGORIES)


def test_le_altre_fasi_non_consumano_categorie():
    """Un keepalive o un changestatus in mezzo al discovery non deve togliere
    nulla dalla coda: solo chi costruisce una `sfdiscovery` la consuma."""
    handler = _message_handler()
    assert (
        _categoria_chiesta(handler, IntegrationPhase.AMBIENT_DISCOVERY)
        == SF_CATEGORIES[0]
    )

    _categoria_chiesta(handler, IntegrationPhase.CHANGE_STATUS)
    _categoria_chiesta(handler, IntegrationPhase.KEEP_ALIVE)

    assert _categoria_chiesta(handler) == SF_CATEGORIES[1]


def test_finche_restano_categorie_si_chiede_ancora_sfdiscovery():
    """Con una categoria ancora in coda l'handler non deve mandare register, o
    le funzioni di quella categoria non arriverebbero mai."""
    handler = _message_handler()
    _categoria_chiesta(handler, IntegrationPhase.AMBIENT_DISCOVERY)

    config = handler._get_supporting_config(IntegrationPhase.SF_DISCOVERY)
    richiesta = _fase_sfdiscovery().handle_message(None, config)

    assert isinstance(richiesta, SfDiscoveryRequest)
    assert config.sfcategory == SF_CATEGORIES[1]


def test_dopo_l_ultima_categoria_si_passa_a_register():
    """Finite le categorie `sfcategory` e' None, ed e' questo che fa passare
    l'handler da sfdiscovery a register."""
    handler = _message_handler()
    _categoria_chiesta(handler, IntegrationPhase.AMBIENT_DISCOVERY)
    for _ in range(len(SF_CATEGORIES) - 1):
        _categoria_chiesta(handler)

    config = handler._get_supporting_config(IntegrationPhase.SF_DISCOVERY)
    assert config.sfcategory is None
    assert isinstance(_fase_sfdiscovery().handle_message(None, config), RegisterRequest)


def test_i_componenti_delle_due_categorie_si_sommano():
    """Il motivo per cui la PR esiste: ogni risposta finisce nella raccolta,
    nessuna sostituisce quella prima. Che la raccolta arrivi intera sul
    database, e solo alla fine, lo prova `test_discovery_db.py`."""
    fase = _fase_sfdiscovery()
    raccolti: list[str] = []
    fase.collect_components = lambda messaggio, _raccolta: raccolti.append(messaggio)

    handler = _message_handler()
    for categoria in SF_CATEGORIES:
        config = handler._get_supporting_config(IntegrationPhase.SF_DISCOVERY)
        fase.handle_message(f"componenti-{categoria}", config)

    assert raccolti == [f"componenti-{c}" for c in SF_CATEGORIES]


def test_una_risposta_in_piu_fa_partire_una_register_anticipata():
    """Il limite di questo meccanismo, scritto perche' si veda nel diff.

    La categoria si consuma quando viene chiesta, quindi nessuna categoria
    viene saltata. Ma il passaggio a `register` si decide sulla coda VUOTA,
    che vuol dire "tutte chieste" e non "tutte risposte": una risposta
    `sfdiscovery` in piu' del dovuto fa partire la register prima che le
    funzioni dell'ultima categoria siano arrivate.

    Non e' una perdita silenziosa come quella che la 3.3.1 aveva - la
    risposta vera arriva subito dopo, i suoi componenti si aggiungono e
    parte una SECONDA register con l'insieme completo, che vince. Il costo
    e' una register di troppo, non dei programmi logici mancanti. Questo
    test fissa quel comportamento: se un giorno la seconda register
    sparisse, il difetto tornerebbe a essere grave.
    """
    handler = _message_handler()
    fase = _fase_sfdiscovery()
    raccolti: list[str] = []
    fase.collect_components = lambda messaggio, _raccolta: raccolti.append(messaggio)

    richieste = []
    # ambientdiscovery chiede la prima
    config = handler._get_supporting_config(IntegrationPhase.AMBIENT_DISCOVERY)
    assert config.sfcategory == SF_CATEGORIES[0]

    # risposta della prima, poi un duplicato, poi la risposta della seconda
    for messaggio in ("plant", "duplicato", "logicprogram"):
        config = handler._get_supporting_config(IntegrationPhase.SF_DISCOVERY)
        richieste.append(fase.handle_message(messaggio, config))

    tipi = [type(r).__name__ for r in richieste]
    assert tipi == ["SfDiscoveryRequest", "RegisterRequest", "RegisterRequest"], tipi
    # nessuna categoria persa: entrambe sono state chieste
    assert raccolti == ["plant", "duplicato", "logicprogram"]
    # e l'ultima register vede tutti i componenti, perche' la raccolta li ha
    # accumulati prima che partisse
    assert isinstance(richieste[-1], RegisterRequest)
