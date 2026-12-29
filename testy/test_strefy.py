"""Strefa klimatyczna podpowiadana na podstawie gminy."""
import pytest

from ozc.dane import Dane
from ozc.partia import ZRODLO_CZLOWIEK, zaproponuj_strefe
from ozc.strefy import _spis, podpowiedz


@pytest.mark.parametrize("gmina, strefa", [
    ("STRZAŁKOWO", "II"), ("Lądek", "II"), ("gm. Zagórów", "II"), ("Gmina Łowicz (wiejska)", "III"), ("Szczecin", "I"),
    ("Kraków", "III"), ("Białystok", "IV"), ("Zakopane", "V"), ("Gołdap", "V"), ("62-420 Strzałkowo", "II")])
def test_strefa_gminy(gmina, strefa):
    assert podpowiedz(gmina).strefa == strefa


def test_spis_jest_pelny():
    wpisy = [x for lista in _spis().values() for x in lista]
    assert len({p for _, p, _ in wpisy}) > 360 and len(wpisy) > 2200
    assert {s for *_, st in wpisy for s in st} == {"I", "II", "III", "IV", "V"}


def test_granica_stref_i_powtorzona_nazwa():
    assert podpowiedz("Strzałkowo").pewna and not podpowiedz("Babiak").pewna
    assert "przy granicy stref II i III" in podpowiedz("Babiak").opis
    rozne = next(n for n, x in _spis().items() if len({s[0] for *_, s in x}) > 1)
    p = podpowiedz(rozne)
    assert p.strefa is None and "Wybierz" in p.opis
    powiat, strefy = next((pw, s) for _, pw, s in _spis()[rozne])
    assert podpowiedz(f"{rozne}, powiat {powiat}").strefa == strefy[0]
    miasto_i_wies = podpowiedz("Bolesławiec, powiat bolesławiecki")  # miasto w II, gmina wiejska w III
    assert miasto_i_wies.strefa == "III" and not miasto_i_wies.pewna
    assert podpowiedz("Nieistniejowo") is None and podpowiedz(None) is None


def test_nie_nadpisuje_protokolu_ani_czlowieka():
    for zrodlo in ("protokół", ZRODLO_CZLOWIEK):
        d = Dane({"gmina": "Strzałkowo", "strefa": "III"}, {"strefa": zrodlo})
        zaproponuj_strefe(d)
        assert d.get("strefa") == "III"
    d = Dane({"gmina": "Strzałkowo", "strefa": "III"}, {"strefa": "AI – do sprawdzenia"})
    zaproponuj_strefe(d)
    assert d.get("strefa") == "II"  # mapa jest pewniejsza niż szacunek AI


def test_zmiana_gminy_zmienia_podpowiedz():
    d = Dane({"gmina": "Strzałkowo"})
    zaproponuj_strefe(d)
    d.wartosci["gmina"] = "Zakopane"
    zaproponuj_strefe(d)
    assert d.get("strefa") == "V"
    d.wartosci["gmina"] = "Nieistniejowo"
    zaproponuj_strefe(d)
    assert d.get("strefa") is None and "Nie znam gminy" in d.uwagi["strefa"]
    d.wartosci["gmina"] = None
    zaproponuj_strefe(d)
    assert "nie ma gminy" in d.uwagi["strefa"]
    d.wartosci["gmina"] = "Lądek"
    zaproponuj_strefe(d)
    assert d.get("strefa") == "II"
