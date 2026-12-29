"""Wersja w przeglądarce: most między stroną a kalkulatorem (web/python) — bez przeglądarki."""
import importlib
import json
import sys
from pathlib import Path

import pytest

from ozc import ai_odczyt
from ozc.import_flexipower import interpretuj, oczysc, parsuj_tekst
from ozc.obliczenia import oblicz

KATALOG = Path(__file__).parent


@pytest.fixture
def most(monkeypatch):
    monkeypatch.syspath_prepend(str(KATALOG.parent / "web" / "python"))
    sys.modules.pop("most", None)
    return importlib.import_module("most")


@pytest.fixture
def z_audytem(most):
    tekst = oczysc((KATALOG / "dane" / "audyt_flexipower.txt").read_text(encoding="utf-8"))
    a = most.partia.nieodczytany("a.pdf", [])
    most.partia.przyjmij_odczyt(a, interpretuj(parsuj_tekst(tekst)), przez_ai=False)
    a["dane"].wartosci["strefa"] = "II"
    most._gotowy(1, a)
    return most


def test_ten_sam_wynik_co_program_i_dane_dla_strony(z_audytem):
    s = z_audytem.szczegoly(1)
    assert s["wynik"]["kW"] == z_audytem.partia.liczba_pl(oblicz(z_audytem.audyty[1]["dane"]).phi_HL_kW)
    json.dumps([s, z_audytem.lista(), z_audytem.opis()])  # strona dostaje wyłącznie zwykłe dane


def test_zla_wartosc_nie_psuje_danych(z_audytem):
    przed = z_audytem.szczegoly(1)
    assert "poza zakresem" in z_audytem.zmien(1, "t_int", "99")["blad_pola"]
    assert z_audytem.szczegoly(1) == przed


def test_zatwierdzenie_wymaga_brakow_i_potwierdza_niepewne(z_audytem):
    z_audytem.zmien(1, "strefa", "")
    assert "Strefa klimatyczna" in z_audytem.zatwierdz(1)
    z_audytem.zmien(1, "strefa", "II")
    assert z_audytem.zatwierdz(1) is None and not z_audytem.szczegoly(1)["niepewne"]


def test_odczyt_ai_przez_most(most, monkeypatch):
    monkeypatch.setattr(ai_odczyt, "miniatury", lambda pliki: [])
    [n] = most.dodaj([["skan.png", b"x"]], "III", True)
    assert n["tryb"] == "ai" and most.ai_strony(n["nr"]) is None
    assert json.loads(most.ai_zapytanie(n["nr"], None, False))["model"] == ai_odczyt.MODEL
    odp = {"pola": [{"klucz": "adres", "wartosc": "Polna 1", "zrodlo": "protokół", "uwaga": "", "strona": 0, "obszar": []}],
           "pytania": [], "podsumowanie": ""}
    assert most.ai_wynik(n["nr"], "end_turn", json.dumps(odp), False) is None
    a = most.audyty[n["nr"]]
    assert a["dane"].get("adres") == "Polna 1" and a["dane"].get("strefa") == "III"
    assert "ucięta" in most.ai_wynik(n["nr"], "max_tokens", "", True)   # nieudana powtórka nie kasuje odczytu
    assert most.audyty[n["nr"]]["dane"].get("adres") == "Polna 1"


def test_pytania_do_audytora_i_zapis_bez_zgadywania(z_audytem):
    s = z_audytem.szczegoly(1)
    assert s["dopisane"] and "strop pod strychem" in s["wiadomosc"] and s["adres"] in s["wiadomosc"]
    assert z_audytem.zmien(1, "strop_izolacja_grubosc", "20")["pytania"] == []  # odpowiedź wpisana — nie ma o co pytać
    s = z_audytem.zmien(1, "strefa", "")
    assert s["braki"] == ["strefa"] and not s["wiadomosc"]  # strefy audytor nie zna, wybiera się ją dla gminy


def test_kazde_pytanie_ma_istniejace_pole(most):
    for poczatek, _ in most.PYTANIA_O_POLA:
        assert any(k.startswith(poczatek) for k in most.POLA_WEJSCIOWE), poczatek


def test_dopisane_nie_blokuja_zapisu_gotowych(z_audytem):
    z_audytem.zatwierdz(1)
    a = z_audytem.audyty[1]
    a["wynik"].ostrzezenia.clear()
    assert z_audytem.partia.status(a).startswith("dopisano") and z_audytem.gotowe() == [1]


def test_skan_bez_klucza_czeka(most):
    [n] = most.dodaj([["skan.png", b"x"]], None, False)
    assert n["tryb"] == "bez_klucza" and most.lista()[0]["status"] == "potrzebny klucz API"


def test_bez_zakresu_gdy_dopisana_wartosc_nic_nie_zmienia(z_audytem):
    assert z_audytem.szczegoly(1)["wynik"]["zakres"]
    s = z_audytem.zmien(1, "strop_izolacja_grubosc", "20")  # zostaje dopisany sam materiał
    assert s["dopisane"] and s["wynik"]["zakres"] is None


def _audyty_z_gminy(most, z, gminy):
    for nr, g in enumerate(gminy, start=1):
        a = most.partia.nieodczytany(f"{nr}.pdf", [])
        a.update(z, dane=z["dane"].kopia(), zapisano=None)
        a["dane"].wartosci.update(gmina=g, strefa=None)
        a["dane"].zrodla.pop("strefa", None)
        most._gotowy(nr, a)


def test_strefa_potwierdzana_raz_dla_gminy(z_audytem):
    m = z_audytem
    _audyty_z_gminy(m, m.audyty[1], ["STRZAŁKOWO", "Strzałkowo", "BABIAK", "BABIAK"])
    assert [(s["gmina"], s["strefa"], s["pewna"], s["ile"]) for s in m.strefy()] == [("Strzałkowo", "II", True, 2), ("Babiak", "II", False, 2)]
    assert "strefa" in m.szczegoly(1)["niepewne"] and m.szczegoly(1)["wynik"]
    m.potwierdz_strefy()
    assert "strefa" not in m.szczegoly(1)["niepewne"] + m.szczegoly(2)["niepewne"]
    assert [s["gmina"] for s in m.strefy()] == ["Babiak"]  # przy granicy stref człowiek decyduje sam
    m.zmien(3, "strefa", "III")
    assert m.szczegoly(4)["wartosci"]["strefa"] == "III" and not m.strefy()
    json.dumps(m.strefy())
