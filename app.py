"""Aplikacja OZC: wrzuć audyty → uzupełnij to, czego AI nie odczytało → policz → raport Word/PDF. Uruchom: uruchom.bat"""
from __future__ import annotations

import hashlib
import io
import os
import re
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import streamlit as st
from openpyxl import Workbook
from openpyxl.styles import Font

from ozc import __version__, klucz_api, purmo, ustawienia
from ozc.ai_odczyt import MODEL, BladOdczytu, Pytanie, odczytaj_audyt
from ozc.import_flexipower import importuj, rozpoznaj
from ozc.dane import BladDanych, Dane, Miejsce, normalizuj, opcje_listy, uzupelnij_domyslne, wczytaj_xlsx
from ozc.konfiguracja import KATALOG_DANYCH, KATALOG_PROJEKTU, wczytaj_konfiguracje
from ozc.obliczenia import etykieta_z_sekcja, oblicz, pola_do_uzupelnienia, widelki, zalozenia_kluczowe
from ozc.podglad import jedna_strona, liczba_stron, wycinek
from ozc.pola import POLA, POLA_WEJSCIOWE, SEKCJA_POLA, Pole, Sekcja
from ozc.raport import lista_adresow, raport_dla_folderu, zapisz_adres
from ozc.wyglad import fakty, kolumna_statusu, kroki, naglowek, odmiana, podsumowanie, sekcja, wlacz_styl

KATALOG_ADRESOW = KATALOG_DANYCH / "adresy"
ZRODLO_CZLOWIEK = "uzupełnione przez człowieka"
NIEPEWNE_AI = {"protokół – odczyt niepewny", "AI – do sprawdzenia", "wyliczone z audytu"}
NIEPEWNE = NIEPEWNE_AI | {"założenie domyślne"}
OBRAZY = (".jpg", ".jpeg", ".png", ".webp")
ROWNOLEGLE_ODCZYTY = 4
BRAK_KLUCZA = ("Skan wymaga odczytu przez AI, a nie ma klucza API — wpisz go w zakładce „Ustawienia” "
               "i wrzuć ten plik ponownie.")

st.set_page_config(page_title="Kalkulator OZC", page_icon=":material/local_fire_department:", layout="wide")
ss = st.session_state
klucz_api.zastosuj_zapisany()
ustawienia.zastosuj()

LOGO = KATALOG_PROJEKTU / "assets" / "logo_flexipower.png"
if LOGO.exists():
    st.logo(str(LOGO), size="large")
wlacz_styl()


def liczba_pl(x: float, miejsc: int = 2) -> str:
    return f"{x:.{miejsc}f}".replace(".", ",")


# ---------------------------------------------------------------------------
# Wczytanie audytów
# ---------------------------------------------------------------------------

def grupuj_pliki(pliki) -> list[tuple[str, list[tuple[str, bytes]]]]:
    """Każdy PDF i każdy Excel to osobny audyt; wszystkie zdjęcia razem to jeden audyt (strony protokołu)."""
    audyty, zdjecia = [], []
    for p in pliki:
        if p.name.lower().endswith(OBRAZY):
            zdjecia.append((p.name, p.getvalue()))
        else:
            audyty.append((p.name, [(p.name, p.getvalue())]))
    if zdjecia:
        audyty.append((f"{zdjecia[0][0]} (+{len(zdjecia) - 1} zdjęć)" if len(zdjecia) > 1 else zdjecia[0][0], zdjecia))
    return audyty


def komputerowy(nazwa: str, pliki: list[tuple[str, bytes]]) -> bool:
    """Komputerowy audyt FlexiPower (PDF z warstwą tekstu) — czytany wprost, bez AI."""
    return len(pliki) == 1 and nazwa.lower().endswith(".pdf") and rozpoznaj(pliki[0][1])


def nieodczytany(nazwa: str, pliki: list[tuple[str, bytes]], blad: str | None = None) -> dict:
    return {"id": hashlib.sha1(b"".join(z for _, z in pliki)).hexdigest()[:12], "nazwa": nazwa, "pliki": pliki,
            "dane": None, "pytania": [], "podsumowanie": "", "wynik": None, "blad": blad, "zapisano": None}


def odczytaj(nazwa: str, pliki: list[tuple[str, bytes]], komp: bool | None = None, dokladny: bool = False) -> dict:
    """Odczyt jednego audytu — wywoływany w wątku, bez funkcji Streamlit. komp: wynik komputerowy(), jeśli znany."""
    audyt = nieodczytany(nazwa, pliki)
    try:
        if nazwa.lower().endswith(".xlsx"):
            dane, problemy = normalizuj(wczytaj_xlsx(io.BytesIO(pliki[0][1])))
            audyt.update(dane=uzupelnij_domyslne(dane), pytania=[Pytanie(p) for p in problemy], pliki=[])
        else:
            if komp is None:
                komp = komputerowy(nazwa, pliki)
            w = importuj(pliki[0][1]) if komp else odczytaj_audyt(pliki, dokladny=dokladny)
            audyt.update(dane=w.dane, pytania=w.pytania, podsumowanie=w.podsumowanie,
                         przez_ai=not komp, dokladny=dokladny)
    except BladOdczytu as e:
        audyt["blad"] = f"Błąd odczytu: {e}"
    except Exception as e:  # noqa: BLE001 — jeden zły plik nie może zatrzymać całej partii
        audyt["blad"] = f"Nie udało się odczytać pliku: {e}"
    return audyt


def ustaw_strefe(a: dict, strefa: str | None) -> None:
    """Strefa wybrana przez człowieka dla całej partii (jedna gmina = jedna strefa) — pewniejsza niż odczyt AI."""
    if strefa and a["dane"] is not None:
        a["dane"].wartosci["strefa"] = strefa
        a["dane"].zrodla["strefa"] = ZRODLO_CZLOWIEK
        a["dane"].uwagi["strefa"] = "Strefa wybrana dla całej partii"


def wczytaj_partie(pliki, strefa: str | None = None) -> None:
    grupy = grupuj_pliki(pliki)
    komp = [komputerowy(n, p) for n, p in grupy]  # rozpoznanie raz — szybkie, bez sieci
    przez_ai = [not n.lower().endswith(".xlsx") and not k for (n, _), k in zip(grupy, komp)]
    bez_klucza = any(przez_ai) and not klucz_api.aktywny_klucz()
    wyniki: list[dict | None] = [None] * len(grupy)
    do_odczytu = []
    for i, (n, p) in enumerate(grupy):
        if bez_klucza and przez_ai[i]:  # skan bez klucza — reszta partii i tak się wczyta
            wyniki[i] = nieodczytany(n, p, BRAK_KLUCZA)
        else:
            do_odczytu.append(i)
    opis = "Czytam audyty (skan przez AI: ok. 1–3 min)" if any(przez_ai[i] for i in do_odczytu) else "Wczytuję audyty"
    postep = st.progress(0.0, text=f"{opis}: 0 z {len(do_odczytu)}…")
    with ThreadPoolExecutor(max_workers=ROWNOLEGLE_ODCZYTY) as pula:
        zadania = {pula.submit(odczytaj, grupy[i][0], grupy[i][1], komp[i]): i for i in do_odczytu}
        for gotowe, z in enumerate(as_completed(zadania), start=1):
            wyniki[zadania[z]] = z.result()
            postep.progress(gotowe / len(do_odczytu), text=f"{opis}: {gotowe} z {len(do_odczytu)}…")
    postep.empty()
    for a in wyniki:
        ustaw_strefe(a, strefa)
        if a["dane"] is not None:
            policz(a)
    ss.audyty = wyniki
    ss.wersja = ss.get("wersja", 0) + 1
    pierwszy = nastepny(wyniki, -1)
    ss.skok_do = pierwszy if pierwszy is not None else 0


def policz(audyt: dict) -> None:
    dane, problemy = normalizuj(audyt["dane"])
    audyt["dane"], audyt["wynik"], audyt["blad"] = dane, None, None
    if problemy:
        audyt["blad"] = "Popraw dane: " + "; ".join(problemy)
        return
    try:
        audyt["wynik"] = oblicz(dane)
    except BladDanych as e:
        audyt["blad"] = "Brak danych: " + "; ".join(p.removeprefix("Brak danych: ") for p in e.problemy)


def do_recznego(a: dict) -> tuple[list[str], list[str]]:
    """(pola brakujące — trzeba wpisać, pola odczytane niepewnie — trzeba potwierdzić)."""
    if a["dane"] is None:
        return [], []
    braki = pola_do_uzupelnienia(a["dane"])
    niepewne = [k for k, zr in a["dane"].zrodla.items()
                if zr in NIEPEWNE_AI and a["dane"].get(k) is not None and k not in braki and k in POLA_WEJSCIOWE]
    niepewne += [k for k in zalozenia_kluczowe(a["dane"]) if k not in niepewne and k not in braki]
    return braki, niepewne


def stopnie(x: float) -> str:
    return f"{x:g}".replace("-", "−").replace(".", ",")


def zakres_wyniku(a: dict) -> str | None:
    """„7,2–10,4” gdy wynik zależy od niepodanego ocieplenia dachu; None, gdy wynik jest jeden."""
    if a["wynik"] is None or a["zapisano"]:
        return None
    w = widelki(a["dane"])
    return f"{liczba_pl(w[0] / 1000, 1)}–{liczba_pl(w[1] / 1000, 1)}" if w else None


def wynik_w_tabeli(a: dict) -> str:
    if not a["wynik"]:
        return "—"
    return zakres_wyniku(a) or liczba_pl(a["wynik"].phi_HL_kW)


def status(a: dict) -> str:
    if a["zapisano"]:
        return "zapisano"
    if a["dane"] is None:
        return "potrzebny klucz API" if a["blad"] == BRAK_KLUCZA else "błąd odczytu"
    braki, niepewne = do_recznego(a)
    if braki:
        return f"uzupełnij {len(braki)}"
    if niepewne:
        return f"potwierdź {len(niepewne)}"
    if a["blad"]:
        return "popraw dane"
    n = len(a["wynik"].ostrzezenia)
    return f"ostrzeżenia: {n}" if n else "gotowe"


def zapisz(a: dict) -> None:
    a["zapisano"] = str(zapisz_adres(KATALOG_ADRESOW, a["dane"], a["wynik"], a["pliki"], a["pytania"]))


def nastepny(audyty: list[dict], obecny: int) -> int | None:
    """Indeks kolejnego niezapisanego, odczytanego audytu (po obecnym, z zawinięciem); None, gdy nie ma."""
    n = len(audyty)
    for k in range(1, n + 1):
        j = (obecny + k) % n
        if not audyty[j]["zapisano"] and audyty[j]["dane"] is not None:
            return j
    return None


def nazwa_audytu(a: dict) -> str:
    return (a["dane"].get("adres") if a["dane"] else None) or a["nazwa"]


# ---------------------------------------------------------------------------
# Podgląd skanu
# ---------------------------------------------------------------------------

@st.cache_resource(max_entries=40, show_spinner=False)
def _strona(audyt_id: str, nr: int, _pliki):
    return jedna_strona(_pliki, nr)


def pokaz_miejsce(a: dict, miejsce: Miejsce | None, kolumna) -> None:
    if not a["pliki"]:
        kolumna.caption("Dane wczytane z Excela — brak skanu do podglądu.")
        return
    if not miejsce:
        kolumna.caption("Brak wskazanego miejsca w dokumencie — zajrzyj do podglądu całego dokumentu niżej.")
        return
    strona = _strona(a["id"], miejsce.strona, a["pliki"])
    if strona is None:
        kolumna.caption(f"Brak strony {miejsce.strona} w dokumencie.")
        return
    kolumna.image(wycinek(strona, miejsce), caption=f"Strona {miejsce.strona}", width="stretch")


def miejsce_pola(a: dict, klucz: str) -> Miejsce | None:
    if klucz in a["dane"].miejsca:
        return a["dane"].miejsca[klucz]
    return next((p.miejsce for p in a["pytania"] if klucz in p.klucze and p.miejsce), None)


# ---------------------------------------------------------------------------
# Formularze
# ---------------------------------------------------------------------------

def tekst(v) -> str:
    if v is None:
        return ""
    if isinstance(v, float):
        return f"{v:g}".replace(".", ",")
    return str(v)


def widget(p: Pole, dane: Dane, prefiks: str, kolumna, etykieta: str | None = None):
    k = p.klucz
    widoczna = "visible" if etykieta else "collapsed"
    if p.rodzaj == "list":
        opcje = [""] + opcje_listy(p)
        obecna = dane.get(k)
        return kolumna.selectbox(etykieta or p.etykieta, opcje, index=opcje.index(obecna) if obecna in opcje else 0,
                                 key=f"{prefiks}_{k}", label_visibility=widoczna, placeholder="Wybierz…",
                                 format_func=lambda o: o or "— wybierz —")
    return kolumna.text_input(etykieta or p.etykieta, value=tekst(dane.get(k)), key=f"{prefiks}_{k}",
                              label_visibility=widoczna, help=p.podpowiedz or None)


def stara_wartosc(p: Pole, dane: Dane) -> str:
    return (dane.get(p.klucz) or "") if p.rodzaj == "list" else tekst(dane.get(p.klucz))


def sekcja_do_recznego(a: dict, prefiks: str, braki: list[str], niepewne: list[str]) -> dict[str, str]:
    """Pola, których AI nie odczytało albo odczytało niepewnie — z wycinkiem skanu obok. Zwraca wpisane wartości."""
    wpisane: dict[str, str] = {}
    kluczowe = zalozenia_kluczowe(a["dane"])
    for tytul, klucze, opis in (
            ("Do uzupełnienia", braki, "Tych danych zabrakło w audycie albo nie udało się ich odczytać — wpisz je."),
            ("Do potwierdzenia", niepewne, "Te wartości są odczytane niepewnie albo wyliczone z założeniem — porównaj z wycinkiem i popraw.")):
        if not klucze:
            continue
        sekcja(tytul, opis)
        for k in klucze:
            p = POLA_WEJSCIOWE[k]
            with st.container(border=True):
                lewa, prawa = st.columns([2, 3])
                dzial = re.sub(r"^[A-Z]?\d*\.\s*", "", SEKCJA_POLA[k])
                etykieta = f"**{p.etykieta}**" + (f" [{p.jednostka}]" if p.jednostka else "") + f" :gray[· {dzial}]"
                wpisane[k] = widget(p, a["dane"], prefiks, lewa, etykieta)
                if a["dane"].uwagi.get(k):
                    lewa.caption(a["dane"].uwagi[k])
                if k in kluczowe:
                    lewa.caption("Audyt nie podaje ocieplenia, a od niego najmocniej zależy wynik. Zapytaj audytora "
                                 "lub właściciela i wpisz grubość (0 = brak ocieplenia). Jeśli się nie da, "
                                 "program przyjmie typową dla roku budowy.")
                    lewa.checkbox(f"Nie da się ustalić, przyjmij {kluczowe[k]:g} cm",
                                  key=f"{prefiks}_{k}_typowe")
                pokaz_miejsce(a, miejsce_pola(a, k), prawa)
    return wpisane


def formularz(dane: Dane, prefiks: str, pomin: set[str]) -> dict[str, str]:
    """Wszystkie pola sekcjami (bez tych z sekcji „do uzupełnienia”). Zwraca bieżące wartości."""
    wpisane: dict[str, str] = {}
    sekcje: list[tuple[str, list[Pole]]] = []
    for p in POLA:
        if isinstance(p, Sekcja):
            sekcje.append((p.tytul, []))
        elif p.rodzaj != "calc" and p.klucz not in pomin:
            sekcje[-1][1].append(p)
    for tytul, pola in sekcje:
        if not pola:
            continue
        niepewnych = sum(1 for p in pola if dane.zrodla.get(p.klucz) in NIEPEWNE and dane.get(p.klucz) is not None)
        with st.expander(tytul + (f"  —  {niepewnych} założeń/niepewnych" if niepewnych else "")):
            for p in pola:
                zrodlo = dane.zrodla.get(p.klucz, "")
                c1, c2, c3 = st.columns([3, 2, 4])
                c1.markdown(f"**{p.etykieta}**" + (f" [{p.jednostka}]" if p.jednostka else ""))
                if zrodlo:
                    c1.caption(zrodlo)
                wpisane[p.klucz] = widget(p, dane, prefiks, c2)
                if dane.uwagi.get(p.klucz):
                    c3.caption(dane.uwagi[p.klucz])
    return wpisane


def zastosuj(a: dict, wpisane: dict[str, str], potwierdzone: set[str]) -> None:
    """Przenosi wpisy z formularza do danych; pola zmienione lub obejrzane przez człowieka dostają jego źródło."""
    dane = a["dane"].kopia()
    kluczowe = zalozenia_kluczowe(a["dane"])
    for k, nowa in wpisane.items():
        p = POLA_WEJSCIOWE[k]
        if not nowa and k in potwierdzone and k in kluczowe:  # człowiek świadomie przyjął wartość typową
            nowa = tekst(kluczowe[k])
            dane.uwagi[k] = f"Audyt nie podaje ocieplenia — przyjęto typowe {kluczowe[k]:g} cm"
            material = k.removesuffix("_grubosc")
            if dane.get(material) is None:
                dane.wartosci[material] = wczytaj_konfiguracje()["zalozenia"]["izolacja_stropu_brak"]
                dane.zrodla[material] = ZRODLO_CZLOWIEK
        if nowa != stara_wartosc(p, a["dane"]) or k in potwierdzone:
            dane.wartosci[k] = nowa or None
            if nowa:
                dane.zrodla[k] = ZRODLO_CZLOWIEK
    a["dane"] = dane
    a["zapisano"] = None
    policz(a)


def sprawdzanie(a: dict, i: int) -> None:
    if a["dane"] is None:
        st.error(a["blad"])
        return
    braki, niepewne = do_recznego(a)
    if a["wynik"]:
        w = a["wynik"]
        zakres = zakres_wyniku(a)
        with st.container(border=True, key="wynik_wstepny" if zakres else "wynik_gotowy"):
            lewa, prawa = st.columns([2, 3], vertical_alignment="center")
            lewa.metric("Wynik wstępny" if zakres else "Projektowe obciążenie cieplne",
                        f"{zakres or liczba_pl(w.phi_HL_kW)} kW")
            with prawa:
                if zakres:
                    st.markdown("Audyt nie podaje ocieplenia dachu lub stropu. Dokładny wynik będzie po wpisaniu grubości.")
                fakty(([] if zakres else [("Na m²", f"{w.phi_HL / w.pow_ogrzewana:.0f} W/m²")])
                      + [("Powierzchnia ogrzewana", f"{w.pow_ogrzewana:.0f} m²"), ("Kubatura", f"{w.kubatura:.0f} m³"),
                         ("Strefa", f"{a['dane'].get('strefa')} ({stopnie(w.theta_e)} °C)")])
        if a["wynik"].ostrzezenia:
            st.warning("**Do sprawdzenia:**\n\n" + "\n".join(f"- {o}" for o in a["wynik"].ostrzezenia))
    elif not braki and a["blad"]:
        st.error(a["blad"])
    if a["podsumowanie"]:
        st.caption(a["podsumowanie"])
    luzne = [p for p in a["pytania"] if not p.klucze]
    if luzne:
        st.warning("**Pytania do audytora:**\n\n" + "\n".join(f"- {p.tekst}" for p in luzne))

    prefiks = f"{ss.get('wersja', 0)}_{a['id']}"
    wpisane = sekcja_do_recznego(a, prefiks, braki, niepewne)
    if not braki and not niepewne:
        st.success("Wszystkie dane są odczytane albo potwierdzone.")

    if a.get("przez_ai") and not a.get("dokladny") and not a["zapisano"]:
        with st.expander("Odczyt wygląda źle? Przeczytaj dokładniej"):
            st.caption("Dokładniejszy model czyta trudne pismo lepiej, ale kosztuje ok. 0,25 USD za audyt "
                       "(zwykły odczyt ok. 0,01 USD) i trwa 1–2 minuty. Wpisane dotąd poprawki zostaną zastąpione.")
            if st.button("Przeczytaj dokładniej", key=f"dokladniej_{i}"):
                with st.spinner("Czytam dokładniejszym modelem…"):
                    nowy = odczytaj(a["nazwa"], a["pliki"], komp=False, dokladny=True)
                if nowy["dane"] is None:
                    ss.blad_zatwierdzenia = nowy["blad"]
                else:
                    ustaw_strefe(nowy, ss.get("strefa_partii") or None)
                    policz(nowy)
                    ss.audyty[i] = nowy
                    ss.wersja = ss.get("wersja", 0) + 1
                st.rerun()
    if a["pliki"]:
        with st.expander("Podgląd całego dokumentu"):
            n = liczba_stron(a["pliki"])
            nr = st.number_input("Strona", 1, n, 1, key=f"strona_{prefiks}")
            st.image(_strona(a["id"], nr, a["pliki"]), width="stretch")
    with st.expander("Wszystkie dane audytu"):
        wpisane |= formularz(a["dane"], prefiks, pomin=set(braki) | set(niepewne))

    with st.container(key="akcje"):
        if "blad_zatwierdzenia" in ss:
            st.error(ss.pop("blad_zatwierdzenia"), icon=":material/error:")
        elif a["zapisano"]:
            st.success("Zapisano. Raport jest w zakładce „Lista adresów”.", icon=":material/check_circle:")
        with st.container(horizontal=True, vertical_alignment="center"):
            zatwierdz = st.button("Zapisz ponownie" if a["zapisano"] else "Zatwierdź i zapisz raport",
                                  key=f"zatwierdz_{i}", type="primary", icon=":material/check:")
            przelicz = st.button("Przelicz", key=f"przelicz_{i}", icon=":material/refresh:",
                                 help="Pokazuje wynik po zmianach, bez zapisywania raportu.")
            st.caption("Zatwierdzenie przyjmuje też wartości do potwierdzenia i otwiera następny audyt.")
    if zatwierdz:
        nieustalone = [k for k in zalozenia_kluczowe(a["dane"])
                       if not wpisane.get(k) and not ss.get(f"{prefiks}_{k}_typowe")]
        if nieustalone:  # bez tego wynik byłby zgadywaniem
            ss.blad_zatwierdzenia = ("Nie zapisano — wpisz grubość ocieplenia albo zaznacz, że nie da się jej ustalić: "
                                     + ", ".join(etykieta_z_sekcja(k) for k in nieustalone))
            zastosuj(a, wpisane, potwierdzone=set())
            st.rerun()
        zastosuj(a, wpisane, potwierdzone=set(niepewne))
        braki_po, _ = do_recznego(a)
        if braki_po:
            ss.blad_zatwierdzenia = "Nie zapisano — uzupełnij: " + ", ".join(etykieta_z_sekcja(k) for k in braki_po)
        elif not a["wynik"]:
            ss.blad_zatwierdzenia = f"Nie zapisano — {a['blad'] or 'nie udało się policzyć OZC'}"
        else:
            with st.spinner("Tworzę raport Word i PDF…"):
                zapisz(a)
            ss.komunikat = ("success", f"Zapisano: {nazwa_audytu(a)} — {a['wynik'].phi_HL_kW:.2f} kW.")
            dalej = nastepny(ss.audyty, i)
            ss.skok_do = dalej if dalej is not None else i
        st.rerun()
    if przelicz:
        zastosuj(a, wpisane, potwierdzone=set())
        st.rerun()


# ---------------------------------------------------------------------------
# Strony
# ---------------------------------------------------------------------------

def pole_wczytywania() -> None:
    st.markdown('<p class="ozc-opis">Każdy PDF to osobny adres, można wrzucić wiele naraz. Działają komputerowe audyty '
                'FlexiPower, skany i zdjęcia protokołów odręcznych oraz wypełniony szablon Excel. Zdjęcia stron '
                'jednego protokołu wrzuć razem, w osobnej partii.</p>', unsafe_allow_html=True)
    pliki = st.file_uploader("Pliki audytów", type=["pdf", "jpg", "jpeg", "png", "webp", "xlsx"],
                             accept_multiple_files=True, label_visibility="collapsed",
                             key=f"wgrane_{ss.get('wersja', 0)}")
    with st.container(horizontal=True, vertical_alignment="bottom"):
        strefa = st.selectbox("Strefa klimatyczna dla całej partii", [""] + opcje_listy(POLA_WEJSCIOWE["strefa"]),
                              format_func=lambda s: f"Strefa {s}" if s else "Odczytaj z audytów", key="strefa_partii",
                              width=320, help="Adresy z jednej gminy mają tę samą strefę — wybierz ją raz, zamiast "
                                              "potwierdzać przy każdym audycie.")
        n = len(grupuj_pliki(pliki)) if pliki else 0
        if st.button(f"Odczytaj {odmiana(n, 'audyt', 'audyty', 'audytów')}" if n else "Odczytaj audyty",
                     type="primary", icon=":material/play_arrow:", disabled=not n):
            wczytaj_partie(pliki, strefa or None)
            st.rerun()


def strona_audyty() -> None:
    naglowek("Audyty", "Wrzuć audyty, sprawdź wątpliwe pola i zapisz raporty OZC.")
    audyty = ss.get("audyty")
    if not audyty:
        with st.container(border=True):
            pole_wczytywania()
        sekcja("Jak to działa")
        kroki([
            ("Wrzuć pliki", "Komputerowe audyty program czyta od razu. Skany odręczne czyta AI i pokazuje, "
                            "skąd wzięła każdą wartość."),
            ("Sprawdź wątpliwe pola", "Widzisz tylko to, czego brakuje albo co jest szacunkiem, a obok wycinek audytu."),
            ("Zatwierdź", "Program liczy OZC, zapisuje raport Word i PDF i otwiera następny audyt."),
        ])
        return

    komunikat = ss.pop("komunikat", None)
    if komunikat:
        getattr(st, komunikat[0])(komunikat[1], icon=":material/check_circle:")
    statusy = [status(a) for a in audyty]
    zapisane = sum(1 for a in audyty if a["zapisano"])
    bledy = sum(1 for a in audyty if a["dane"] is None)
    gotowe = [a for a, s in zip(audyty, statusy) if s == "gotowe"]
    do_sprawdzenia = len(audyty) - zapisane - bledy - len(gotowe)

    sekcja("Wyniki partii")
    podsumowanie(odmiana(len(audyty), "audyt", "audyty", "audytów"),
                 [opis for n, opis in ((zapisane, f"zapisane: {zapisane}"), (len(gotowe), f"gotowe do zapisu: {len(gotowe)}"),
                                       (do_sprawdzenia, f"do sprawdzenia: {do_sprawdzenia}"),
                                       (bledy, f"nieodczytane: {bledy}")) if n])
    tabela = [{"Adres": nazwa_audytu(a), "OZC [kW]": wynik_w_tabeli(a), "Status": [s], "Plik": a["nazwa"]}
              for a, s in zip(audyty, statusy)]
    st.dataframe(tabela, hide_index=True, width="stretch", column_config={
        "Adres": st.column_config.TextColumn(width="large"),
        "OZC [kW]": st.column_config.TextColumn(alignment="right", width="small"),
        "Status": kolumna_statusu("Status", statusy)})
    with st.container(horizontal=True):
        if gotowe and st.button(f"Zapisz gotowe ({len(gotowe)})", icon=":material/save:"):
            with st.spinner("Tworzę raporty Word i PDF…"):
                for a in gotowe:
                    zapisz(a)
            st.rerun()
        if st.button("Zacznij nową partię", icon=":material/restart_alt:", type="tertiary",
                     help="Usuwa tę partię z ekranu. Zapisane raporty zostają na liście adresów."):
            ss.pop("audyty", None)
            ss.wersja = ss.get("wersja", 0) + 1
            st.rerun()
    if len(audyty) == zapisane + bledy and zapisane:
        st.success("Wszystkie odczytane audyty są zapisane. Raporty są w zakładce „Lista adresów”.",
                   icon=":material/check_circle:")

    sekcja("Sprawdź audyt")
    if "skok_do" in ss:
        ss.wybrany_audyt = min(ss.pop("skok_do"), len(audyty) - 1)
    etykiety = [f"{i + 1}. {a.setdefault('etykieta', nazwa_audytu(a))}" for i, a in enumerate(audyty)]
    i = st.selectbox("Audyt", range(len(audyty)), format_func=lambda j: etykiety[j], label_visibility="collapsed",
                     key="wybrany_audyt")
    sprawdzanie(audyty[min(i, len(audyty) - 1)], min(i, len(audyty) - 1))


def _excel_z_linkami(adresy: list[dict]) -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.title = "OZC"
    for j, t in enumerate(("Adres", "OZC [kW]", "Raport Word", "Raport PDF"), start=1):
        ws.cell(1, j, t).font = Font(bold=True)
    for i, a in enumerate(adresy, start=2):
        ws.cell(i, 1, a.get("adres"))
        ws.cell(i, 2, a.get("phi_HL_kW"))
        for j, klucz in ((3, "raport_docx"), (4, "raport_pdf")):
            if a.get(klucz):
                c = ws.cell(i, j, Path(a[klucz]).name)
                c.hyperlink = a[klucz]
                c.font = Font(color="0563C1", underline="single")
    for kol, szer in zip("ABCD", (45, 10, 60, 60)):
        ws.column_dimensions[kol].width = szer
    bufor = io.BytesIO()
    wb.save(bufor)
    return bufor.getvalue()


def strona_lista() -> None:
    naglowek("Lista adresów", "Zapisane adresy z wynikiem OZC i raportami Word / PDF.")
    adresy = lista_adresow(KATALOG_ADRESOW)
    if not adresy:
        st.info("Nie ma jeszcze zapisanych adresów. Zatwierdź audyt w zakładce „Audyty”, a pojawi się tutaj.")
        return
    podsumowanie(odmiana(len(adresy), "adres", "adresy", "adresów"),
                 [f"z raportem PDF: {sum(1 for a in adresy if a.get('raport_pdf'))}",
                  f"średnie OZC: {liczba_pl(sum(a.get('phi_HL_kW', 0) for a in adresy) / len(adresy))} kW"])
    szukaj = st.text_input("Szukaj adresu", placeholder="Szukaj adresu, np. Lipowa", label_visibility="collapsed",
                           icon=":material/search:")
    if szukaj:
        adresy = [a for a in adresy if szukaj.casefold() in (a.get("adres") or "").casefold()]

    if not adresy:
        st.info(f"Brak adresu pasującego do „{szukaj}”.")
        return

    lista = st.container(border=True, key="lista")
    kolumny = lista.columns([5, 2, 2, 2])
    for kol, t in zip(kolumny, ("**Adres**", "**OZC [kW]**", "**Word**", "**PDF**")):
        kol.markdown(t)
    for i, a in enumerate(adresy):
        c = lista.columns([5, 2, 2, 2], vertical_alignment="center")
        c[0].write(a.get("adres") or "—")
        c[1].write(f"{a.get('phi_HL_kW', 0):.2f}".replace(".", ","))
        docx, pdf = a.get("raport_docx"), a.get("raport_pdf")
        if docx and Path(docx).exists():
            if c[2].button("Otwórz", key=f"docx_{i}", width="stretch"):
                os.startfile(docx)
        elif c[2].button("Utwórz", key=f"utworz_{i}", width="stretch"):
            with st.spinner("Tworzę raport…"):
                try:
                    raport_dla_folderu(Path(a["folder"]))
                except BladDanych as e:
                    st.error("Nie da się policzyć: " + "; ".join(e.problemy))
            st.rerun()
        if pdf and Path(pdf).exists():
            if c[3].button("Otwórz", key=f"pdf_{i}", width="stretch"):
                os.startfile(pdf)
        elif docx:
            c[3].caption("brak Worda do PDF")
        if a.get("kopia_raportu_blad"):
            lista.caption(f":material/warning: {a['kopia_raportu_blad']}")

    with st.container(horizontal=True):
        st.download_button("Pobierz tabelę z linkami (.xlsx)", _excel_z_linkami(adresy), file_name="OZC_adresy.xlsx",
                           icon=":material/download:")
        folder = ustawienia.folder_raportow()
        if folder and folder.exists() and st.button("Otwórz folder raportów", icon=":material/folder_open:"):
            os.startfile(folder)


def _wiersz_purmo(p: purmo.ProjektPurmo, uwagi: list[purmo.Uwaga]) -> dict:
    popr = purmo.przelicz(p, theta_int=purmo.T_NORMOWA)
    poprawny = sum(popr) if popr else None
    bledy = any(u.waga == "błąd" for u in uwagi)
    return {
        "Adres": p.adres,
        "Na zewnątrz [°C]": stopnie(p.theta_e),
        "W domu [°C]": "?" if p.theta_int != p.theta_int else f"{p.theta_int:.0f}",
        "Purmo [kW]": liczba_pl(p.phi_HL / 1000),
        "Przy 20 °C [kW]": liczba_pl(poprawny / 1000) if poprawny else "—" if p.nietypowy else "wrzuć .ozr",
        "Różnica": f"{(p.phi_HL / poprawny - 1) * 100:+.0f}%".replace("-", "−") if poprawny else "",
        "Ocena": ["błąd w projekcie" if bledy else "sprawdź" if uwagi else "w porządku"],
        "Plik": p.nazwa,
    }


def strona_purmo() -> None:
    naglowek("Kontrola Purmo", "Wrzuć projekty policzone w Purmo lub Audytorze OZC — program wykryje błędy danych "
                               "i poda wynik przy 20 °C w domu.")
    with st.container(border=True):
        st.markdown('<p class="ozc-opis">Najlepiej plik <b>.ozr</b>, który powstaje obok projektu .ozd po „Obliczeniach”. '
                    'Z raportu <b>PDF</b> program sprawdzi tylko temperaturę, bez przeliczenia. Można wrzucić wiele '
                    'plików naraz. Program niczego w nich nie zmienia.</p>', unsafe_allow_html=True)
        pliki = st.file_uploader("Wyniki Purmo", type=["ozr", "pdf"], accept_multiple_files=True,
                                 label_visibility="collapsed", key="wgrane_purmo")
    if not pliki:
        return
    projekty, wiersze = [], []
    for f in pliki:
        try:
            p = purmo.wczytaj(f.getvalue(), f.name)
        except purmo.BladPurmo as e:
            st.error(f"{f.name}: {e}")
            continue
        uwagi = purmo.sprawdz(p)
        projekty.append((p, uwagi))
        wiersze.append(_wiersz_purmo(p, uwagi))
    if not projekty:
        return
    oceny = [w["Ocena"][0] for w in wiersze]
    sekcja("Wynik kontroli")
    podsumowanie(odmiana(len(wiersze), "projekt", "projekty", "projektów"),
                 [f"{o}: {oceny.count(o)}" for o in ("błąd w projekcie", "sprawdź", "w porządku") if o in oceny])
    prawo = {k: st.column_config.TextColumn(alignment="right") for k in
             ("Na zewnątrz [°C]", "W domu [°C]", "Purmo [kW]", "Przy 20 °C [kW]", "Różnica")}
    st.dataframe(wiersze, hide_index=True, width="stretch",
                 column_config={**prawo, "Ocena": kolumna_statusu("Ocena", oceny)})
    st.caption("„Przy 20 °C” to ta sama geometria i te same U z Purmo, ale 20 °C w domu i bez strat między ogrzewanymi "
               "piętrami. Wentylacja jest sumą pomieszczeń — raport PDF bywa wyższy, gdy projekt ma dużą infiltrację.")
    if not any(u for _, u in projekty):
        st.success("Nie znaleziono błędów.", icon=":material/check_circle:")
        return
    sekcja("Co poprawić")
    for p, uwagi in projekty:
        if uwagi:
            with st.expander(f"**{p.adres}** · {p.nazwa}", expanded=len(projekty) <= 3):
                for u in sorted(uwagi, key=lambda u: u.waga != "błąd"):
                    st.markdown((":red[:material/error:] " if u.waga == "błąd" else ":orange[:material/warning:] ") + u.tekst)


def strona_ustawienia() -> None:
    naglowek("Ustawienia", "Klucz do odczytu skanów i folder, do którego trafiają raporty.")
    with st.container(key="ustawienia"):
        sekcja("Klucz API Anthropic", "Potrzebny tylko do skanów i zdjęć protokołów odręcznych.")
        aktywny = klucz_api.aktywny_klucz()
        if aktywny:
            st.success(f"Klucz jest ustawiony: `{klucz_api.zamaskowany(aktywny)}`. Odczyt skanów przez AI działa.",
                       icon=":material/check_circle:")
        else:
            st.warning("Brak klucza — skany i zdjęcia protokołów nie zostaną odczytane. "
                       "Komputerowe audyty FlexiPower i pliki Excel działają bez klucza.")

        with st.form("klucz", clear_on_submit=True):
            nowy = st.text_input("Nowy klucz", type="password", placeholder="sk-ant-...")
            if st.form_submit_button("Sprawdź i zapisz", type="primary") and nowy.strip():
                with st.spinner("Sprawdzam klucz…"):
                    blad = klucz_api.sprawdz(nowy, MODEL)
                if blad:
                    st.error(blad)
                else:
                    klucz_api.zapisz(nowy)
                    st.rerun()
        if klucz_api.zapisany_klucz() and st.button("Usuń zapisany klucz", icon=":material/delete:", type="tertiary"):
            klucz_api.usun()
            st.rerun()
        st.caption(f"Klucz zapisuje się tylko na tym komputerze, w pliku {klucz_api.PLIK_KLUCZA}. "
                   "Klucz wygenerujesz w konsoli Anthropic (platform.claude.com → API Keys).")

        sekcja("Zgodność z Purmo", "Ustaw tak jak w szablonie, z którego korzystają projektanci. Wtedy wyniki są te same.")
        cfg = wczytaj_konfiguracje()
        with st.form("purmo"):
            wysokosci = [2.5, 3.0]
            obecna = cfg["geometria"]["wysokosc_kondygnacji"]
            h = st.radio("Wysokość kondygnacji w szablonie", wysokosci, horizontal=True,
                         index=wysokosci.index(obecna) if obecna in wysokosci else 0,
                         format_func=lambda x: f"{liczba_pl(x, 1)} m" + (" (Strzałkowo, Łowicz)" if x == 2.5 else " (Zagórów)"))
            standard = st.checkbox("Okna co najmniej U = 1,6 i drzwi 1,5, jak w szablonie",
                                   value=cfg["norma"]["okna_standard_purmo"],
                                   help="Odznacz, żeby liczyć dokładnie z U podanym w audycie. Wartość wpisana ręcznie "
                                        "zawsze ma pierwszeństwo.")
            if st.form_submit_button("Zapisz"):
                ustawienia.ustaw("wysokosc_kondygnacji", h)
                ustawienia.ustaw("okna_z_audytu", None if standard else True)
                cfg["norma"]["okna_standard_purmo"] = standard
                ustawienia.zastosuj()
                for audyt in ss.get("audyty") or []:
                    if audyt["dane"] is not None:
                        policz(audyt)
                st.rerun()

        sekcja("Folder na raporty")
        obecny = ustawienia.folder_raportow()
        with st.form("folder"):
            nowy_folder = st.text_input(
                "Dodatkowy folder, do którego kopiowane są raporty Word i PDF (np. na Dysku współdzielonym)",
                value=str(obecny or ""),
                placeholder=r"G:\Dyski współdzielone\Dział Projektowy Sanitarny\24. Ślesin\PC powietrzne\OZC")
            if st.form_submit_button("Zapisz folder"):
                sciezka = nowy_folder.strip().strip('"')
                if sciezka and not Path(sciezka).exists():
                    st.error("Taki folder nie istnieje — sprawdź ścieżkę.")
                else:
                    ustawienia.ustaw("folder_raportow", sciezka)
                    st.rerun()
        st.caption("Raporty zawsze zapisują się też w folderze adresu programu. Puste pole = bez dodatkowej kopii.")

        sekcja("Jak to działa")
        st.markdown("""
- Komputerowe audyty FlexiPower program czyta sam; skany protokołów odręcznych (stare i nowe wersje formularza)
  czyta AI i przy każdej wartości wskazuje miejsce w dokumencie. Czego nie odczytano albo co jest szacunkiem,
  program pokazuje w sekcji „Do uzupełnienia / Do potwierdzenia” z wycinkiem dokumentu — wystarczy wpisać
  lub poprawić i kliknąć „Zatwierdź i zapisz raport”.
- Obliczenia: PN-EN 12831:2006 dla całego budynku; grunt wg PN-EN ISO 13370. Bryła domu powstaje tak samo, jak
  rysują ją projektanci w Purmo OZC 6.7. Te same dane dają ten sam wynik: na 44 domach średnia różnica to 0,2%.
- Większa różnica oznacza, że w Purmo wpisano coś innego niż w audycie albo dom ma nieregularny obrys. Wtedy
  w „Wszystkich danych audytu” wybierz obrys „Inny” i wpisz pole oraz obwód.
- Raport OZC (Word + PDF) w układzie FlexiPower Group. PDF tworzy zainstalowany Word.
- Koszt odczytu skanu przez AI: ok. 0,01 USD za audyt (300 adresów ≈ 3 USD); dokładniejszy odczyt pojedynczego
  trudnego skanu ok. 0,25 USD. Komputerowe audyty FlexiPower i pliki Excel — bez kosztów.
""")
        st.caption(f"Wersja {__version__} · wyniki zapisują się w {KATALOG_ADRESOW}")


strony = {"Audyty": strona_audyty, "Lista adresów": strona_lista, "Kontrola Purmo": strona_purmo,
          "Ustawienia": strona_ustawienia}
ikony = {"Audyty": ":material/upload_file:", "Lista adresów": ":material/list_alt:",
         "Kontrola Purmo": ":material/fact_check:", "Ustawienia": ":material/settings:"}
with st.sidebar:
    st.markdown('<p class="ozc-program">Kalkulator OZC<span>obciążenie cieplne budynku</span></p>', unsafe_allow_html=True)
    wybrana = st.radio("Menu", list(strony), format_func=lambda s: f"{ikony[s]} {s}", label_visibility="collapsed")
    if not klucz_api.aktywny_klucz():
        st.warning("Brak klucza API, więc skany nie zostaną odczytane. Wpisz go w „Ustawieniach”. "
                   "Komputerowe audyty i pliki Excel działają bez klucza.")
    st.divider()
    if st.button("Zamknij program", icon=":material/power_settings_new:", type="tertiary"):
        st.info("Program zamknięty. Możesz zamknąć tę kartę przeglądarki.")
        threading.Timer(1.0, os._exit, [0]).start()
    st.caption(f"Wersja {__version__} · PN-EN 12831")
strony[wybrana]()
