"""Zgodność z Purmo/Audytor OZC 6.7: te same dane wejściowe muszą dać ten sam wynik co do 1 W.

Jeśli ktoś zmieni wzory albo „dostroi” kalkulator, ten test pęknie. Dane wzorcowe (testy/dane/purmo_*) są tylko lokalnie —
repozytorium jest publiczne; bez nich porównanie z projektami się pomija, a zostają przypadki policzone ręcznie.
"""
import json
from pathlib import Path

import pytest

from ozc import grunt, purmo
from ozc.dane import Dane
from ozc.konfiguracja import wczytaj_konfiguracje
from ozc.obliczenia import oblicz
from ozc.straty import strata_gruntu, strata_przenikania, strata_wentylacji

DANE = Path(__file__).parent / "dane"
PLIK_WZORCOW, PLIK_DOMOW, PLIK_OZR = (DANE / n for n in ("purmo_wzorce.json", "purmo_domy.json", "purmo_przyklad.ozr"))
WZORCE = json.loads(PLIK_WZORCOW.read_text(encoding="utf-8"))["projekty"] if PLIK_WZORCOW.exists() else []


def wymaga(plik: Path):
    return pytest.mark.skipif(not plik.exists(), reason=f"brak lokalnych danych {plik.name}")
THETA_ME = 7.9


@wymaga(PLIK_WZORCOW)
def test_wzorcow_jest_duzo():
    assert len(WZORCE) >= 90


@pytest.mark.parametrize("w", WZORCE, ids=lambda w: f"projekt{w['nr']}")
def test_straty_jak_w_purmo(w):
    for p in w["pomieszczenia"]:
        suma = 0.0
        for typ, A, U, theta, dT, phi in p["przegrody"]:
            ti = next(t + d for ty, _, _, t, d, _ in p["przegrody"] if ty != purmo.PODLOGA)
            moje = strata_gruntu(A, U, ti, THETA_ME) if typ == purmo.PODLOGA else strata_przenikania(A, U, dT)
            assert moje == pytest.approx(phi, abs=0.5)
            suma += moje
        assert suma == pytest.approx(p["phi_T"], abs=1.0)


@wymaga(PLIK_DOMOW)
def test_caly_program_daje_wynik_purmo():
    """Od rzutu, warstw i okien do kW: 44 domy narysowane przez projektantów, policzone całym kalkulatorem."""
    domy = json.loads(PLIK_DOMOW.read_text(encoding="utf-8"))["domy"]
    zrodla = {k: "uzupełnione przez człowieka" for k in ("okna_U_reczne", "drzwi_U_reczne")}
    roznice = [abs(oblicz(Dane(dict(x["dane"]), dict(zrodla))).phi_HL / x["phi_HL"] - 1) for x in domy]
    assert len(roznice) >= 40
    assert sum(roznice) / len(roznice) < 0.005           # średnio poniżej 0,5%
    assert sum(r <= 0.01 for r in roznice) >= 0.9 * len(roznice)
    assert max(roznice) < 0.05


def test_kalkulator_nie_dodaje_niczego_od_siebie():
    n = wczytaj_konfiguracje()["norma"]
    assert n["delta_U_tb"] == 0 and n["n_min"] == 0.5 and "dodatek_U_okna_drzwi" not in n


def test_grunt_jak_w_purmo():
    """Dom z raportu Purmo: A = 234,98 m², P = 67,9 m, ściana 55 cm, podłoga beton 10 + styropian 5 + beton 10."""
    r = 0.10 / 1.4 + 0.05 / 0.04 + 0.10 / 1.05
    u = grunt.u_plyty_na_gruncie(grunt.wymiar_charakterystyczny(234.977, 67.9), 0.55, 1 / (0.21 + r))
    assert u == pytest.approx(0.2983, abs=0.0005)
    assert strata_gruntu(234.977, u, 20, 7.9) == pytest.approx(1230, abs=2)


def test_wentylacja_jak_w_purmo():
    assert strata_wentylacji(0.5 * 312, 27) == pytest.approx(1432, abs=1)  # raport: V = 312 m³, −7 °C → 1432 W


# --- nakładka: odczyt i kontrola plików Purmo -------------------------------------------------

@pytest.fixture
def projekt():
    if not PLIK_OZR.exists():
        pytest.skip(f"brak lokalnych danych {PLIK_OZR.name}")
    return purmo.wczytaj(PLIK_OZR.read_bytes(), "przyklad.ozr")


def test_odczyt_ozr(projekt):
    assert projekt.theta_int == 20 and projekt.theta_e == -18 and len(projekt.pomieszczenia) == 2
    phi_T, phi_V = purmo.przelicz(projekt)  # te same warunki → ten sam wynik
    assert phi_T == pytest.approx(projekt.phi_T - projekt.strop_wewn, abs=1)
    assert phi_V == pytest.approx(projekt.phi_V, abs=1)


def test_przeliczenie_na_inna_temperature(projekt):
    zimniej = sum(purmo.przelicz(projekt, theta_int=20, theta_e=-18))
    cieplej = sum(purmo.przelicz(projekt, theta_int=20, theta_e=-7))
    assert cieplej < zimniej
    # ten sam dom projektanci policzyli osobno przy −7 °C: 2300,5 + 2266,2 W
    assert cieplej == pytest.approx(4566.6, abs=2)


def test_zla_temperatura_i_strop_sa_wykrywane(projekt):
    assert not [u for u in purmo.sprawdz(projekt) if "Temperatura" in u.tekst]
    projekt.theta_int = 33.0
    projekt.strop_wewn = 2000.0
    bledy = [u.tekst for u in purmo.sprawdz(projekt) if u.waga == "błąd"]
    assert any("33 °C" in t and "zawyżony" in t for t in bledy) and any("strop" in t for t in bledy)


def test_nazwa_pliku_niezgodna_z_temperatura(projekt):
    projekt.nazwa = "Dom -7st.ozr"
    assert any("Nazwa pliku" in u.tekst for u in purmo.sprawdz(projekt))


def test_obce_pliki_daja_czytelny_blad():
    with pytest.raises(purmo.BladPurmo, match="nie jest plik Purmo"):
        purmo.wczytaj(b"cokolwiek", "a.ozr")
    with pytest.raises(purmo.BladPurmo, match=".ozr"):
        purmo.wczytaj(b"PWFILEVERINFOZC_", "a.ozd")
    with pytest.raises(purmo.BladPurmo):
        purmo.wczytaj(b"%PDF-uszkodzony", "a.pdf")
