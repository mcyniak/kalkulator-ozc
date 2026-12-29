"""Most między stroną a kalkulatorem: trzyma partię audytów i oddaje stronie gotowe do pokazania dane.

Strona nie liczy niczego sama. Wszystkie wzory, odczyt audytów i statusy pochodzą z folderu ozc/ — tego samego, z którego
korzysta program na Windows. Argumenty i wyniki to zwykłe słowniki, a pliki to bajty.
"""
from __future__ import annotations

import io
import json
import re
import shutil
import tempfile
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font

from ozc import __version__, ai_odczyt, partia, purmo
from ozc.dane import Dane, normalizuj_wartosc, opcje_listy
from ozc.konfiguracja import wczytaj_konfiguracje
from ozc.obliczenia import dopisane, etykieta_z_sekcja
from ozc.podglad import jedna_strona, liczba_stron, wycinek
from ozc.pola import POLA, POLA_WEJSCIOWE, SEKCJA_POLA, Sekcja
from ozc.strefy import nazwa_gminy, podpowiedz

audyty: dict[int, dict] = {}   # numer nadawany przy dodaniu — nie zmienia się po usunięciu innych audytów
_numer = 0
strefa_partii: str | None = None


# ---------------------------------------------------------------------------
# Opis pól — raz, przy starcie
# ---------------------------------------------------------------------------

def opis() -> dict:
    pola, sekcje = {}, []
    for p in POLA:
        if isinstance(p, Sekcja):
            sekcje.append({"tytul": p.tytul, "klucze": []})
        elif p.rodzaj != "calc":
            sekcje[-1]["klucze"].append(p.klucz)
            pola[p.klucz] = {"etykieta": p.etykieta, "rodzaj": p.rodzaj, "jednostka": p.jednostka,
                             "podpowiedz": p.podpowiedz, "dzial": re.sub(r"^[A-Z]?\d*\.\s*", "", SEKCJA_POLA[p.klucz]),
                             "opcje": opcje_listy(p) if p.rodzaj == "list" else None}
    return {"wersja": __version__, "pola": pola, "sekcje": sekcje, "model": ai_odczyt.MODEL,
            "strefy": [{"nazwa": s["nazwa"], "theta_e": partia.stopnie(s["theta_e"])}
                       for s in wczytaj_konfiguracje()["strefy"]]}


def ustaw(wysokosc: float, okna_standard: bool) -> None:
    cfg = wczytaj_konfiguracje()
    cfg["geometria"]["wysokosc_kondygnacji"] = float(wysokosc)
    cfg["norma"]["okna_standard_purmo"] = bool(okna_standard)
    for a in audyty.values():
        if a["dane"] is not None:
            partia.policz(a)


# ---------------------------------------------------------------------------
# Wczytywanie
# ---------------------------------------------------------------------------

def dodaj(pliki: list, strefa: str | None, jest_klucz: bool) -> list[dict]:
    """Rejestruje pliki; zwraca [{nr, tryb}], tryb: „program” (czyta się sam), „ai” albo „bez_klucza”."""
    global _numer, strefa_partii
    strefa_partii = strefa or None
    wynik = []
    for nazwa, zawartosc in partia.grupuj_pliki([(n, bytes(t)) for n, t in pliki]):
        _numer += 1
        a = partia.nieodczytany(nazwa, zawartosc)
        if nazwa.lower().endswith(".xlsx") or partia.komputerowy(nazwa, zawartosc):
            tryb = "program"
        elif not jest_klucz:
            tryb, a["blad"] = "bez_klucza", partia.BRAK_KLUCZA
        else:
            tryb = "ai"
        a["czyta"] = tryb != "bez_klucza"
        audyty[_numer] = a
        wynik.append({"nr": _numer, "tryb": tryb})
    return wynik


def _gotowy(nr: int, a: dict) -> None:
    a["czyta"] = False
    partia.ustaw_strefe(a, strefa_partii)
    if a["dane"] is not None:
        partia.policz(a)
    audyty[nr] = a


def czytaj_program(nr: int) -> None:
    a = audyty[nr]
    _gotowy(nr, partia.odczytaj(a["nazwa"], a["pliki"], komp=not a["nazwa"].lower().endswith(".xlsx")))


def ai_strony(nr: int) -> str | None:
    """Zapytanie (JSON) o strony z danymi budynku; None = dokument krótki albo nie da się go tak podzielić."""
    a = audyty[nr]
    a["wybrane"], a["czyta"] = None, True
    try:
        z = ai_odczyt.parametry_stron(a["pliki"])
    except Exception:  # noqa: BLE001 — wybór stron to tylko oszczędność
        return None
    if z is None:
        return None
    a["ile_stron"] = z[1]
    return json.dumps(z[0], ensure_ascii=False)


def ai_zapytanie(nr: int, odpowiedz_stron: str | None, dokladny: bool) -> str:
    a = audyty[nr]
    if odpowiedz_stron:
        try:
            a["wybrane"] = ai_odczyt.strony_z_odpowiedzi(odpowiedz_stron, a["ile_stron"])
        except Exception:  # noqa: BLE001
            a["wybrane"] = None
    pliki = ai_odczyt.przytnij(a["pliki"], a["wybrane"]) if a["wybrane"] else a["pliki"]
    return json.dumps(ai_odczyt.parametry_odczytu(pliki, dokladny), ensure_ascii=False)


def ai_wynik(nr: int, stop: str | None, tekst: str, dokladny: bool) -> str | None:
    """Przyjmuje odpowiedź modelu. Zwraca komunikat błędu albo None."""
    stary = audyty[nr]
    a = partia.nieodczytany(stary["nazwa"], stary["pliki"])
    try:
        w = ai_odczyt.wynik_odczytu(ai_odczyt.rozbierz_odpowiedz(stop, tekst), stary.get("wybrane"))
    except Exception as e:  # noqa: BLE001 — odpowiedź modelu bywa niepełna, partia ma iść dalej
        return ai_blad(nr, str(e))
    partia.przyjmij_odczyt(a, w, przez_ai=True, dokladny=dokladny)
    _gotowy(nr, a)
    return None


def ai_blad(nr: int, tekst: str) -> str:
    """Nieudany odczyt; wcześniejsze dane (przy „Przeczytaj dokładniej”) zostają nietknięte."""
    a = audyty[nr]
    a["czyta"] = False
    if a["dane"] is None:
        a["blad"] = f"Błąd odczytu: {tekst}"
    return tekst


def do_ponowienia(nr: int) -> bool:
    return audyty[nr]["dane"] is None and not audyty[nr]["czyta"]


# ---------------------------------------------------------------------------
# Strefa klimatyczna: jedna gmina = jedna strefa, więc człowiek potwierdza ją raz, a nie przy każdym adresie
# ---------------------------------------------------------------------------

def _czekaja_na_strefe() -> list[tuple[int, dict]]:
    return [(nr, a) for nr, a in audyty.items() if a["dane"] is not None and not a["czyta"]
            and partia.strefa_do_potwierdzenia(a["dane"])]


def strefy() -> list[dict]:
    """Podpowiedziane strefy, których nikt jeszcze nie potwierdził — po jednej pozycji na gminę."""
    theta = {s["nazwa"]: partia.stopnie(s["theta_e"]) for s in wczytaj_konfiguracje()["strefy"]}
    grupy: dict[str, dict] = {}
    for nr, a in _czekaja_na_strefe():
        p = podpowiedz(a["dane"].get("gmina"))
        if p:
            g = grupy.setdefault(nazwa_gminy(a["dane"].get("gmina")), {
                "gmina": str(a["dane"].get("gmina")).split(",")[0].strip().title(), "strefa": p.strefa, "pewna": p.pewna,
                "theta_e": theta.get(p.strefa), "opis": p.opis, "pierwszy": nr, "ile": 0})
            g["ile"] += 1
    return list(grupy.values())


def _ustaw_strefe(a: dict, strefa: str, uwaga: str) -> None:
    d = a["dane"]
    d.wartosci["strefa"], d.zrodla["strefa"], d.uwagi["strefa"] = strefa, partia.ZRODLO_CZLOWIEK, uwaga
    partia.policz(a)


def potwierdz_strefy() -> None:
    """Jedno kliknięcie dla wszystkich gmin, które leżą z dala od granicy stref."""
    for _, a in _czekaja_na_strefe():
        p = podpowiedz(a["dane"].get("gmina"))
        if p and p.pewna:
            _ustaw_strefe(a, p.strefa, p.opis)


def _ta_sama_gmina(a: dict) -> None:
    """Strefa wybrana przez człowieka w jednym audycie obowiązuje w pozostałych audytach z tej gminy."""
    d = a["dane"]
    gmina = nazwa_gminy(d.get("gmina"))
    if not gmina or d.get("strefa") is None or d.zrodla.get("strefa") != partia.ZRODLO_CZLOWIEK:
        return
    for _, b in _czekaja_na_strefe():
        if nazwa_gminy(b["dane"].get("gmina")) == gmina:
            _ustaw_strefe(b, d.get("strefa"), "Strefa wybrana w innym audycie z tej gminy")


def usun(nr: int | None) -> None:
    if nr is None:
        audyty.clear()
    else:
        audyty.pop(nr, None)


# ---------------------------------------------------------------------------
# Widok
# ---------------------------------------------------------------------------

def lista() -> list[dict]:
    return [{"nr": nr, "adres": partia.nazwa_audytu(a), "plik": a["nazwa"], "kW": partia.wynik_w_tabeli(a),
             "status": "czyta" if a["czyta"] else partia.status(a), "zapisano": bool(a["zapisano"]),
             "odczytany": a["dane"] is not None} for nr, a in audyty.items()]


def szczegoly(nr: int) -> dict:
    a = audyty[nr]
    baza = {"nr": nr, "adres": partia.nazwa_audytu(a), "plik": a["nazwa"], "blad": a["blad"], "czyta": a["czyta"],
            "strony": liczba_stron(a["pliki"]) if a["pliki"] and not a["czyta"] else 0, "zapisano": bool(a["zapisano"]),
            "status": "czyta" if a["czyta"] else partia.status(a), "wynik": None, "odczytany": a["dane"] is not None}
    if a["dane"] is None:
        return baza
    d: Dane = a["dane"]
    braki, niepewne = partia.do_recznego(a)
    dop = dopisane(d)
    if a["wynik"]:
        w = a["wynik"]
        baza["wynik"] = {
            "kW": partia.liczba_pl(w.phi_HL_kW), "na_m2": f"{w.phi_HL / w.pow_ogrzewana:.0f}",
            "pow": f"{w.pow_ogrzewana:.0f}", "kubatura": f"{w.kubatura:.0f}", "strefa": d.get("strefa"),
            "theta_e": partia.stopnie(w.theta_e), "zakres": partia.zakres_wyniku(a), "ostrzezenia": w.ostrzezenia,
            "rozbicie": [{"nazwa": k, "kW": partia.liczba_pl(v / 1000), "udzial": v / w.phi_HL}
                         for k, v in sorted(w.rozbicie().items(), key=lambda kv: -kv[1])],
            "kroki": w.kroki}
    return baza | {
        "podsumowanie": a["podsumowanie"], "przez_ai": bool(a.get("przez_ai")), "dokladny": bool(a.get("dokladny")),
        "pytania": pytania_do_audytora(a), "wiadomosc": wiadomosc(a),
        "braki": braki, "niepewne": niepewne, "dopisane": dop,
        "wartosci": {k: partia.stara_wartosc(p, d) for k, p in POLA_WEJSCIOWE.items()},
        "zrodla": {k: z for k, z in d.zrodla.items() if d.get(k) is not None}, "uwagi": d.uwagi,
        "miejsca": [k for k in POLA_WEJSCIOWE if a["pliki"] and partia.miejsce_pola(a, k)]}


# Osoba licząca OZC nie była w domu — o to, czego nie ma w dokumencie, może tylko zapytać audytora.
# Pierwszy pasujący początek klucza wygrywa; None = audytor tego nie wie albo nie ma to znaczenia dla wyniku.
PYTANIA_O_POLA = (
    ("strefa", None), ("t_int", None), ("strop_konstrukcja", None), ("strop_grubosc", None),
    ("strop_", "Czym i na ile cm jest ocieplony strop pod strychem? Jeśli nie jest, proszę napisać „brak”."),
    ("dach_", "Czym i na ile cm jest ocieplony dach nad poddaszem? Jeśli nie jest, proszę napisać „brak”."),
    ("sciana_ocieplenie", "Czym i na ile cm są ocieplone ściany? Jeśli nie są, proszę napisać „brak”."),
    ("sciana_", "Z czego są ściany i ile mają cm bez ocieplenia?"),
    ("podloga_", "Czym i na ile cm jest ocieplona podłoga na gruncie? Jeśli nie jest, proszę napisać „brak”."),
    ("piwn_strop_", "Z czego jest strop nad piwnicą oraz czym i na ile cm jest ocieplony?"),
    ("fund_", "Z czego są ściany piwnicy, ile mają cm i czym są ocieplone?"),
    ("h_piwnicy", "Jaka jest wysokość piwnicy?"),
    ("okna_U_reczne", "Z którego roku są okna i ile mają szyb?"), ("okna_typ", "Z którego roku są okna i ile mają szyb?"),
    ("okna_rok", "Z którego roku są okna i ile mają szyb?"),
    ("okna_", "Ile jest okien i jakie mają wymiary?"), ("pow_okna_", "Ile jest okien i jakie mają wymiary?"),
    ("drzwi_U_reczne", "Z którego roku są drzwi zewnętrzne?"), ("drzwi_rok", "Z którego roku są drzwi zewnętrzne?"),
    ("drzwi_", "Ile jest drzwi zewnętrznych (z bramą garażową) i jakie mają wymiary?"),
    ("dl_budynku", "Jaką długość i szerokość ma dom z zewnątrz?"), ("szer_budynku", "Jaką długość i szerokość ma dom z zewnątrz?"),
    ("pole_zabudowy", "Jaką długość mają z zewnątrz wszystkie ściany domu?"), ("obwod", "Jaką długość mają z zewnątrz wszystkie ściany domu?"),
)
PYTANIA_O_OSTRZEZENIA = (
    ("Powierzchnia ogrzewana z obrysu", "Wymiary domu nie zgadzają się z powierzchnią ogrzewaną. Jaka jest długość, szerokość, "
                                        "liczba ogrzewanych pięter i powierzchnia ogrzewana?"),
    ("Ściany z obrysu", "Wymiary ścian nie zgadzają się z wymiarami domu. Jaka jest długość i szerokość domu oraz liczba pięter?"),
    ("Okna to", "Czy w audycie są wszystkie okna i dobre wymiary? Ile ich jest i jakie są duże?"),
    ("Ściana o U", "Z audytu wynika, że ściany prawie nie mają ocieplenia. Czy tak jest?"),
    ("Strop pod strychem bez ocieplenia", "Z audytu wynika, że strop pod strychem nie ma ocieplenia. Czy tak jest?"),
    ("Dach skośny bez ocieplenia", "Z audytu wynika, że dach nad poddaszem nie ma ocieplenia. Czy tak jest?"),
    ("Stropodach bez ocieplenia", "Z audytu wynika, że płaski dach nie ma ocieplenia. Czy tak jest?"),
)


def pytania_do_audytora(a: dict) -> list[str]:
    d = a["dane"]
    braki, niepewne = partia.do_recznego(a)
    dop = [k for k in dopisane(d) if d.get(f"{k}_grubosc") is None]  # sam materiał przy znanej grubości prawie nic nie zmienia
    pytania = [p.tekst for p in a["pytania"] if not p.klucze]
    for k in braki + dop:
        pasujace = [t for poczatek, t in PYTANIA_O_POLA if k.startswith(poczatek)]
        pytania.append(pasujace[0] if pasujace else f"Proszę podać: {etykieta_z_sekcja(k)}.")
    if "dach_izolacja_grubosc" in niepewne and not a.get("przez_ai"):
        pytania.append("Z audytu wynika, że dach nad poddaszem nie ma ocieplenia. Czy tak jest?")
    for o in a["wynik"].ostrzezenia if a["wynik"] else []:
        pytania += [t for poczatek, t in PYTANIA_O_OSTRZEZENIA if o.startswith(poczatek)]
    return [p for p in dict.fromkeys(pytania) if p]


def wiadomosc(a: dict) -> str:
    """Gotowy tekst do wysłania audytorowi (SMS, e-mail, komunikator); pusty, gdy nie ma o co pytać."""
    p = pytania_do_audytora(a)
    if not p:
        return ""
    return "\n".join([f"Dzień dobry, potrzebuję informacji do audytu: {partia.nazwa_audytu(a)}.",
                      *(f"{i}. {t}" for i, t in enumerate(p, start=1)), "Wystarczy krótka odpowiedź. Dziękuję."])


def zmien(nr: int, klucz: str, wartosc: str) -> dict:
    """Poprawka jednego pola. Zła wartość nie trafia do danych — wraca komunikat przy polu."""
    a = audyty[nr]
    pole = POLA_WEJSCIOWE[klucz]
    try:
        normalizuj_wartosc(pole, wartosc)
    except ValueError as e:
        return {"blad_pola": str(e).split("”: ", 1)[-1]}
    partia.zastosuj(a, {klucz: wartosc.strip()}, potwierdzone=set())
    if klucz == "strefa":
        _ta_sama_gmina(a)
    return szczegoly(nr)


def zatwierdz(nr: int) -> str | None:
    """Przyjmuje wartości niepewne jako sprawdzone. Zwraca powód, dla którego nie można zapisać, albo None."""
    a = audyty[nr]
    _, niepewne = partia.do_recznego(a)
    partia.zastosuj(a, {k: partia.stara_wartosc(POLA_WEJSCIOWE[k], a["dane"]) for k in niepewne}, set(niepewne))
    if "strefa" in niepewne:
        _ta_sama_gmina(a)
    braki, _ = partia.do_recznego(a)
    if braki:
        return "Uzupełnij: " + ", ".join(etykieta_z_sekcja(k) for k in braki)
    if not a["wynik"]:
        return a["blad"] or "Nie udało się policzyć OZC."
    return None


def gotowe() -> list[int]:
    """Audyty, w których człowiek nie ma nic do zrobienia — także te z wartościami dopisanymi przez program."""
    return [nr for nr, a in audyty.items() if not a["czyta"] and partia.status(a).startswith(("gotowe", "dopisano"))]


def nastepny(nr: int) -> int | None:
    numery = [n for n, a in audyty.items() if not a["czyta"]]
    if not numery:
        return None
    i = partia.nastepny([audyty[n] for n in numery], numery.index(nr) if nr in numery else -1)
    return None if i is None else numery[i]


def _jpeg(obraz) -> bytes:
    bufor = io.BytesIO()
    obraz.save(bufor, "JPEG", quality=85)
    return bufor.getvalue()


def strona(nr: int, numer_strony: int) -> bytes | None:
    obraz = jedna_strona(audyty[nr]["pliki"], numer_strony)
    return _jpeg(obraz) if obraz else None


_ostatnia: tuple | None = None  # wycinki pól leżą zwykle na tej samej stronie — nie rysujemy jej za każdym razem


def wycinek_pola(nr: int, klucz: str) -> dict | None:
    global _ostatnia
    a = audyty[nr]
    m = partia.miejsce_pola(a, klucz)
    if not m or not a["pliki"]:
        return None
    if not _ostatnia or _ostatnia[0] != (nr, a["id"], m.strona):
        _ostatnia = ((nr, a["id"], m.strona), jedna_strona(a["pliki"], m.strona))
    return {"strona": m.strona, "obraz": _jpeg(wycinek(_ostatnia[1], m))} if _ostatnia[1] else None


# ---------------------------------------------------------------------------
# Raport i eksport
# ---------------------------------------------------------------------------

def raport(nr: int) -> dict:
    """Word, PDF i Excel z danymi — te same pliki, które program na Windows zapisuje w folderze adresu."""
    import raport_pdf  # ciężkie biblioteki raportu doczytują się po starcie strony
    from ozc import raport as r, raport_word
    raport_word.docx_na_pdf = raport_pdf.docx_na_pdf
    a = audyty[nr]
    katalog = Path(tempfile.mkdtemp())
    try:
        folder = r.zapisz_adres(katalog, a["dane"], a["wynik"], [], a["pytania"])
        s = json.loads((folder / "wynik.json").read_text(encoding="utf-8"))
        docx, pdf = Path(s["raport_docx"]), Path(s["raport_pdf"])
        a["zapisano"] = folder.name
        return {"id": folder.name, "adres": s["adres"] or a["nazwa"], "kW": s["phi_HL_kW"], "obliczono": s["obliczono"],
                "nazwa": docx.stem, "docx": docx.read_bytes(), "pdf": pdf.read_bytes(),
                "xlsx": (folder / "dane.xlsx").read_bytes()}
    finally:
        shutil.rmtree(katalog, ignore_errors=True)


def tabela_excel(adresy: list[dict]) -> bytes:
    wb = Workbook()
    ws = wb.active
    ws.title = "OZC"
    for j, t in enumerate(("Adres", "OZC [kW]", "Obliczono", "Raport"), start=1):
        ws.cell(1, j, t).font = Font(bold=True)
    for i, a in enumerate(adresy, start=2):
        for j, v in enumerate((a["adres"], a["kW"], a["obliczono"][:16].replace("T", " "), a["nazwa"]), start=1):
            ws.cell(i, j, v)
    for kol, szer in zip("ABCD", (45, 10, 18, 70)):
        ws.column_dimensions[kol].width = szer
    bufor = io.BytesIO()
    wb.save(bufor)
    return bufor.getvalue()


def spakuj(pliki: list) -> bytes:
    import zipfile
    bufor = io.BytesIO()
    with zipfile.ZipFile(bufor, "w", zipfile.ZIP_DEFLATED) as z:
        for nazwa, tresc in pliki:
            z.writestr(nazwa, bytes(tresc))
    return bufor.getvalue()


# ---------------------------------------------------------------------------
# Kontrola Purmo
# ---------------------------------------------------------------------------

def kontrola_purmo(nazwa: str, tresc) -> dict:
    try:
        p = purmo.wczytaj(bytes(tresc), nazwa)
    except purmo.BladPurmo as e:
        return {"plik": nazwa, "blad": str(e)}
    except Exception:  # noqa: BLE001 — obcy lub uszkodzony plik nie zatrzymuje pozostałych
        return {"plik": nazwa, "blad": "Nie udało się odczytać pliku."}
    uwagi = purmo.sprawdz(p)
    w = partia.wiersz_purmo(p, uwagi)
    return {"plik": nazwa, "wiersz": w | {"Ocena": w["Ocena"][0]},
            "uwagi": [{"waga": u.waga, "tekst": u.tekst} for u in sorted(uwagi, key=lambda u: u.waga != "błąd")]}
