"""Wycinki skanu, raport Word, pola do uzupełnienia, druga warstwa muru."""
import io
from datetime import datetime

import pytest
from docx import Document
from PIL import Image

from ozc import przegrody
from ozc.dane import Dane, Miejsce
from ozc.obliczenia import oblicz, pola_do_uzupelnienia
from ozc.podglad import strony, wycinek
from ozc.raport_word import nazwa_pliku, utworz_raport

from .test_obliczenia import prosty_budynek


def _png(w=1000, h=1400) -> bytes:
    b = io.BytesIO()
    Image.new("RGB", (w, h), "white").save(b, format="PNG")
    return b.getvalue()


def test_wycinek_obejmuje_wskazane_miejsce_z_marginesem():
    strona = strony([("s1.png", _png())])[0]
    kawalek = wycinek(strona, Miejsce(1, (400, 500, 450, 510)))
    w, h = kawalek.size
    assert w >= 0.35 * 1000 - 1 and h >= 0.10 * 1400 - 1   # minimalny kontekst
    assert w < 1000 and h < 1400                             # ale nie cała strona
    assert (220, 0, 0) in {kolor for _, kolor in kawalek.getcolors(10**7)}   # czerwona ramka


def test_wycinek_przy_krawedzi_nie_wychodzi_poza_strone():
    strona = strony([("s1.png", _png())])[0]
    kawalek = wycinek(strona, Miejsce(1, (0, 0, 20, 10)))
    assert kawalek.size[0] <= 1000 and kawalek.size[1] <= 1400


def test_nazwa_pliku_jak_w_dotychczasowych_raportach():
    assert nazwa_pliku("Przykładowa 1, 00-001 Testowo", datetime(2026, 7, 3, 14, 55, 19)) == \
        "OZC_Przykładowa 1 00-001 Testowo_20260703_145519"
    assert "/" not in nazwa_pliku('Zła/nazwa: "x"', datetime(2026, 1, 1))


def test_raport_word_zawiera_adres_wynik_i_wykresy(tmp_path):
    d = prosty_budynek(adres="Przykładowa 1, 00-001 Testowo", wlasciciel="Jan Testowy", gmina="Testowo")
    w = oblicz(d)
    docx, pdf = utworz_raport(d, w, tmp_path, datetime(2026, 7, 3, 14, 55, 19), pdf=False)
    assert docx.name == "OZC_Przykładowa 1 00-001 Testowo_20260703_145519.docx" and pdf is None
    doc = Document(docx)
    tekst = "\n".join(p.text for p in doc.paragraphs)
    komorki = [c.text for t in doc.tables for r in t.rows for c in r.cells]
    assert "BILANS CIEPLNY BUDYNKU" in tekst
    assert "Przykładowa 1, 00-001 Testowo" in komorki and "Jan Testowy" in komorki
    assert any(f"{w.phi_HL:.0f} W" in c for c in komorki)
    assert len(doc.inline_shapes) == 2  # dwa wykresy kołowe


def test_raport_wymienia_wartosci_ktorych_nie_bylo_w_audycie(tmp_path):
    from docx import Document
    for zmiany, jest in ((dict(strop_U_reczne=None), True), ({}, False)):
        d = prosty_budynek(**zmiany)
        docx, _ = utworz_raport(d, oblicz(d), tmp_path, pdf=False)
        tekst = "\n".join(p.text for p in Document(str(docx)).paragraphs)
        assert ("WARTOŚCI PRZYJĘTE" in tekst) == jest
        assert ("Grubość izolacji (D4. Strop pod nieogrzewanym strychem): 10 cm" in tekst) == jest


def test_druga_warstwa_muru():
    jedna = przegrody.u_sciany("Bloczek betonowy", 24, "Styropian EPS", 6)
    dwie = przegrody.u_sciany("Bloczek betonowy", 24, "Styropian EPS", 6, "Cegła ceramiczna pełna", 12)
    assert dwie == pytest.approx(1 / (1 / jedna + 0.12 / 0.77))


def test_pola_do_uzupelnienia_bez_okien_i_drzwi():
    d = prosty_budynek(okna_srednie=None, drzwi_ilosc=None)
    assert "okna_srednie" in pola_do_uzupelnienia(d)  # bez powierzchni domu liczby okien nie da się oszacować
    d.wartosci["pow_ogrz_dekl"] = 100.0
    assert pola_do_uzupelnienia(d) == []
    assert pola_do_uzupelnienia(prosty_budynek()) == []


def test_strop_bez_podanej_izolacji_dostaje_jawne_zalozenie():
    from ozc.obliczenia import dopisane, dopisz_jak_projektant
    d = prosty_budynek(dach_rodzaj="Skośny dwuspadowy", strop_U_reczne=None, strop_konstrukcja="Żelbetowy monolityczny",
                       strop_grubosc=10.0)
    assert dopisane(d) == ["strop_izolacja_grubosc"]
    assert dopisz_jak_projektant(d).get("strop_izolacja_grubosc") == 10.0  # bez roku budowy
    w = oblicz(d)
    assert any("Grubość izolacji" in z and "dopisane jak w Purmo" in z for z in w.zalozenia)
    assert w.U["strop"] < 1.0  # 10 cm żelbetu + 5 cm wełny, nie goły strop


def test_ostrzezenie_przy_nieocieplonym_stropie():
    d = prosty_budynek(dach_rodzaj="Skośny dwuspadowy", strop_U_reczne=None, strop_konstrukcja="Żelbetowy monolityczny",
                       strop_grubosc=10.0, strop_izolacja="Brak")
    w = oblicz(d)
    assert any("bez ocieplenia" in o for o in w.ostrzezenia)


def test_pola_do_uzupelnienia_nie_rusza_oryginalu():
    d = Dane({"strefa": "II"})
    pola_do_uzupelnienia(d)
    assert "piwnica" not in d.wartosci
