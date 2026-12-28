"""Obliczenie Φ_HL — prosty budynek policzony ręcznie + przykład protokołu 24."""
import tomllib
from pathlib import Path

import pytest

from ozc import grunt
from ozc.dane import BladDanych, Dane, normalizuj, wczytaj_xlsx
from ozc.konfiguracja import KATALOG_PROJEKTU, wczytaj_konfiguracje
from ozc.obliczenia import oblicz, widelki, zalozenia_kluczowe
from ozc.szablon import zbuduj_skoroszyt

CFG = wczytaj_konfiguracje()
N = CFG["norma"]


def prosty_budynek(**kw) -> Dane:
    """Parterowy 10 × 8 m, dach płaski, U wpisane ręcznie — łatwy do sprawdzenia na kartce."""
    w = dict(strefa="III", t_int=20.0, obrys="Prostokąt", dl_budynku=10.0, szer_budynku=8.0,
             sciana_grubosc=30.0, sciana_ocieplenie_grubosc=0.0, sciana_U_reczne=0.3,
             h_parter=2.5, piwnica="Brak", liczba_pieter=0, poddasze_uzytkowe="Nie", dach_rodzaj="Płaski",
             strop_U_reczne=0.2, podloga_U_reczne=0.3, okna_srednie=4, pow_okna_srednie=1.5, okna_U_reczne=1.5,
             drzwi_ilosc=1, drzwi_szer=1.0, drzwi_wys=2.0, drzwi_U_reczne=2.0,
             wentylacja="Grawitacyjna", szczelnosc="Średni", oslonienie="Średnie",
             typ_zabudowy="Wolnostojący", woda_gruntowa_plytko="Nie")
    w.update(kw)
    return Dane(w)


def test_prosty_budynek_recznie():
    w = oblicz(prosty_budynek())
    dT = 20 - (-20)
    dU = N["delta_U_tb"]
    t = 0.33
    wys = 2.45 + (CFG["geometria"]["grubosc_pokrycia_dachu"] / 100) / 2  # kondygnacja + pół grubości dachu
    sciany = 36 * wys + 4 * t * 2.45 - 6.0 - 2.0
    phi_przegrody = (sciany * (0.3 + dU) + 6.0 * (1.6 + dU) + 2.0 * (2.0 + dU)
                     + (80 + 36 * t / 2) * (0.2 + dU)) * dT  # okna co najmniej 1,6 — standard firmy

    a, p = 80 - 36 * t / 2, 36  # podłoga w świetle ścian, obwód w osiach — jak w Purmo
    u_eq = grunt.u_plyty_na_gruncie(a / (0.5 * p), t, 0.3)
    fg2 = (20 - 7.6) / dT
    phi_grunt = 1.45 * fg2 * a * u_eq * 1.0 * dT

    V = a * 2.6
    v = max(N["wsp_infiltracji_budynek"] * 2 * V * 7.0 * 0.03 * 1.0, N["n_min"] * V)
    phi_v = 0.34 * v * dT

    assert w.phi_T == pytest.approx(phi_przegrody + phi_grunt)
    assert w.phi_V == pytest.approx(phi_v)
    assert w.phi_HL == pytest.approx(phi_przegrody + phi_grunt + phi_v)
    assert sum(w.rozbicie().values()) == pytest.approx(w.phi_HL)


def test_kubatura_wentylacji_z_powierzchni_deklarowanej():
    bez = oblicz(prosty_budynek())
    z = oblicz(prosty_budynek(pow_ogrz_dekl=100.0))
    assert z.wentylacja["V"] == pytest.approx(100 * 2.6)  # wysokość nieznana → typowe 2,6 m, jak w Purmo
    assert z.phi_T == pytest.approx(bez.phi_T)            # przegrody nadal z wymiarów


def test_reczne_u_okien_ma_pierwszenstwo_przed_standardem():
    d = prosty_budynek(okna_U_reczne=0.9)
    standard = oblicz(d)
    d.zrodla["okna_U_reczne"] = "uzupełnione przez człowieka"
    reczne = oblicz(d)
    assert standard.U["okna"] == 1.6 and reczne.U["okna"] == 0.9
    assert oblicz(prosty_budynek(okna_U_reczne=2.6)).U["okna"] == 2.6  # gorsze okna z audytu liczą się gorsze


def test_elewacje_tylko_kontroluja_wymiary():
    bez = oblicz(prosty_budynek())
    z = oblicz(prosty_budynek(sciany_pow_elewacji=bez.geometria.sciany_brutto * 1.4))
    assert z.phi_HL == pytest.approx(bez.phi_HL) and not z.ostrzezenia


def test_bledne_pola_elewacji_pominiete_z_ostrzezeniem():
    bez = oblicz(prosty_budynek())
    z = oblicz(prosty_budynek(sciany_pow_elewacji=bez.geometria.sciany_brutto * 4))
    assert z.phi_HL == pytest.approx(bez.phi_HL)
    assert any("sumy elewacji" in o for o in z.ostrzezenia)


def test_odzysk_ciepla_zmniejsza_wentylacje():
    grawitacja = oblicz(prosty_budynek())
    odzysk = oblicz(prosty_budynek(wentylacja="Mechaniczna z odzyskiem", sprawnosc_odzysku=80.0))
    assert odzysk.phi_V < grawitacja.phi_V
    assert odzysk.phi_T == pytest.approx(grawitacja.phi_T)


def test_brak_danych_daje_czytelny_blad():
    with pytest.raises(BladDanych) as e:
        oblicz(prosty_budynek(strefa=None, dl_budynku=None))
    tekst = " ".join(e.value.problemy)
    assert "Strefa klimatyczna" in tekst and "Długość budynku" in tekst


def test_brak_U_przegrody_nie_daje_cichego_zera():
    with pytest.raises(BladDanych):
        oblicz(prosty_budynek(strop_U_reczne=None))


def test_protokol_24(tmp_path: Path):
    przyklad = tomllib.loads((KATALOG_PROJEKTU / "przyklady" / "protokol_24.toml").read_text(encoding="utf-8"))
    plik = tmp_path / "p24.xlsx"
    zbuduj_skoroszyt(przyklad).save(plik)
    dane, problemy = normalizuj(wczytaj_xlsx(plik))
    assert problemy == []
    w = oblicz(dane)
    assert 10 < w.phi_HL_kW < 18
    assert any("różni się od deklarowanej" in o for o in w.ostrzezenia)
    assert any("Wysokość ścianki kolankowej" in z for z in w.zalozenia)


def test_wskazniki_na_tej_samej_podstawie_co_obliczenia():
    w = oblicz(prosty_budynek(pow_ogrz_dekl=100.0))
    assert w.pow_ogrzewana == 100.0 and w.kubatura == w.wentylacja["V"]
    assert f"{w.phi_HL / 100:.0f} W/m²" in "\n".join(w.kroki)


def test_brak_ocieplenia_dachu_daje_widelki_a_nie_pewny_wynik():
    d = prosty_budynek(strop_U_reczne=None, strop_konstrukcja="Żelbetowy monolityczny", strop_grubosc=20.0,
                       rok_budowy=2010)
    assert zalozenia_kluczowe(d) == {"strop_izolacja_grubosc": 15.0}  # podpowiedź dla domów po 2006 r.
    lo, hi = widelki(d)
    assert lo < oblicz(d).phi_HL < hi and hi - lo > 500
    assert widelki(prosty_budynek()) is None  # wszystko podane → jeden wynik
