"""Gli errori di rete verso il gateway: quali si riprovano e come si scrivono.

- un tentativo di riconnessione e' un WARNING, non un ERROR;
- il messaggio porta l'eccezione vera (`[Errno 113] No route to host`), perche'
  "host irraggiungibile" e "rete giu'" si risolvono in modo diverso;
- sono temporanei TUTTI gli errori di rete. Prima il controllo confrontava il
  nome esatto della classe, e `TimeoutError`, `ConnectionAbortedError`,
  `BrokenPipeError` non risultavano temporanei: durante `connect()` uno di
  questi faceva smettere i tentativi al primo colpo.
"""

from __future__ import annotations

import errno
import logging
import ssl

import pytest
from vimar.model.gateway.gateway_info import GatewayInfo
from vimar.service.handler.error_handler.error_handler import ErrorHandler


def _handler() -> ErrorHandler:
    return ErrorHandler(
        GatewayInfo(
            address="192.168.1.99",
            port="20000",
            deviceuid="TESTBENCH0000",
            plantname="Banco",
            protocolversion="3.0",
        )
    )


ERRORI_DI_RETE = [
    pytest.param(OSError(errno.EHOSTUNREACH, "No route to host"), id="host"),
    pytest.param(OSError(errno.ENETUNREACH, "Network is unreachable"), id="rete"),
    pytest.param(OSError(errno.ENETDOWN, "Network is down"), id="rete-giu"),
    pytest.param(TimeoutError(errno.ETIMEDOUT, "Timed out"), id="timeout"),
    pytest.param(
        ConnectionRefusedError(errno.ECONNREFUSED, "Connection refused"),
        id="rifiutata",
    ),
    pytest.param(
        ConnectionResetError(errno.ECONNRESET, "Connection reset by peer"),
        id="reset",
    ),
    pytest.param(
        ConnectionAbortedError(errno.ECONNABORTED, "Software caused abort"),
        id="interrotta",
    ),
    pytest.param(BrokenPipeError(errno.EPIPE, "Broken pipe"), id="pipe"),
    pytest.param(ssl.SSLError("bad record mac"), id="ssl"),
    pytest.param(ssl.SSLEOFError("EOF occurred"), id="ssl-eof"),
]


@pytest.mark.parametrize("eccezione", ERRORI_DI_RETE)
def test_ogni_errore_di_rete_si_riprova(eccezione):
    assert _handler().is_temporary_error(eccezione) is True


@pytest.mark.parametrize("eccezione", ERRORI_DI_RETE)
def test_il_tentativo_e_un_warning_non_un_error(eccezione, caplog):
    """Un ERROR porta il pulsante "segnala" in HA: e' per i guasti, non per
    una riconnessione che l'integrazione gestisce da sola."""
    with caplog.at_level(logging.DEBUG):
        _handler().is_temporary_error(eccezione)

    livelli = {r.levelname for r in caplog.records}
    assert "ERROR" not in livelli, caplog.text
    assert "WARNING" in livelli, caplog.text


def test_il_messaggio_porta_l_errore_vero(caplog):
    with caplog.at_level(logging.DEBUG):
        _handler().is_temporary_error(
            OSError(errno.ENETUNREACH, "Network is unreachable")
        )

    assert "Network is unreachable" in caplog.text
    assert str(errno.ENETUNREACH) in caplog.text


@pytest.mark.parametrize(
    "eccezione",
    [
        pytest.param(ValueError("valore"), id="valore"),
        pytest.param(KeyError("chiave"), id="chiave"),
        pytest.param(FileNotFoundError(errno.ENOENT, "No such file"), id="file"),
        pytest.param(PermissionError(errno.EACCES, "Permission denied"), id="permessi"),
    ],
)
def test_un_errore_che_non_e_di_rete_non_si_riprova(eccezione):
    """`FileNotFoundError` e `PermissionError` sono anch'essi OSError: un
    controllo con `isinstance(exc, OSError)` e basta li tratterebbe come una
    rete che va e viene, e riproverebbe all'infinito su un problema che non
    passa da solo."""
    assert _handler().is_temporary_error(eccezione) is False


def test_nessuna_eccezione_non_e_un_errore_temporaneo():
    assert _handler().is_temporary_error(None) is False


def test_un_certificato_rifiutato_non_si_riprova():
    """Fra gli errori TLS, un certificato rifiutato non passa da solo:
    riprovarlo ripete lo stesso rifiuto a ogni giro. Il vecchio controllo per
    nome ("SSLError", "SSLEOFError") lo escludeva, e deve restare escluso."""
    eccezione = ssl.SSLCertVerificationError("certificate verify failed")
    assert _handler().is_temporary_error(eccezione) is False
