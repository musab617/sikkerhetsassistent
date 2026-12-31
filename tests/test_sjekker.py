import pytest

from sjekker import (
    kjor_alle_sjekker,
    samlet_risiko,
    sjekk_avsender,
    sjekk_hasteord,
    sjekk_lenker,
    skjul_personopplysninger,
)

SVINDEL = """Fra: kundeservice@posten-norge.top
Pakken din kan ikke leveres. Betal 29 kr innen 24 timer:
http://posten-betal.top/pay"""

VANLIG = """Fra: ola@skole.no
Hei! Timeplanen ligger her: https://www.skole.no/timeplan"""


def test_svindel_gir_hoy_risiko():
    funn = kjor_alle_sjekker(SVINDEL)
    assert samlet_risiko(funn, "RISIKO: LAV") == "HØY"


def test_vanlig_epost_gir_ingen_funn():
    assert kjor_alle_sjekker(VANLIG) == []


@pytest.mark.parametrize("lenke, forventet", [
    ("http://eksempel.no", "Usikker lenke"),
    ("https://192.168.1.10/login", "IP-adresse"),
    ("https://gratis.xyz", "ofte misbrukes"),
])
def test_farlige_lenker_blir_funnet(lenke, forventet):
    funn = sjekk_lenker(lenke)
    assert len(funn) == 1
    assert forventet in funn[0]


def test_hasteord_blir_funnet():
    assert len(sjekk_hasteord("Kontoen er SPERRET, bruk BankID")) == 2


def test_ai_kan_heve_risikoen():
    assert samlet_risiko([], "RISIKO: HØY") == "HØY"


@pytest.mark.parametrize("hemmelig, erstatning", [
    ("1234.56.78901", "[KONTONUMMER]"),
    ("010100 12345", "[FØDSELSNUMMER]"),
    ("+47 912 34 567", "[TELEFON]"),
    ("ola.nordmann@", "[NAVN]@"),
])
def test_personopplysninger_blir_skjult(hemmelig, erstatning):
    resultat = skjul_personopplysninger(f"Data: {hemmelig}")
    assert hemmelig not in resultat
    assert erstatning in resultat


def test_domene_som_ligner_blir_oppdaget():
    epost = "Fra: kundeservice@posten.no\nhttps://falskposten.no/betal"
    assert len(sjekk_avsender(epost)) == 1
