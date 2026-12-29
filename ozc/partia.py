"""Partia audytów: odczyt plików, przeliczanie, statusy i poprawki człowieka.

Bez żadnego kodu ekranu — z tych samych funkcji korzysta program na Windows (app.py) i wersja w przeglądarce (web/).
"""
from __future__ import annotations

import hashlib
import io

from . import purmo
from .ai_odczyt import BladOdczytu, Pytanie, WynikOdczytu, odczytaj_audyt
from .dane import ZRODLO_PROJEKTANT, BladDanych, Dane, Miejsce, normalizuj, uzupelnij_domyslne, wczytaj_xlsx
from .import_flexipower import importuj, rozpoznaj
from .obliczenia import dopisane, dopisz_jak_projektant, oblicz, pola_do_uzupelnienia, widelki
from .pola import POLA_WEJSCIOWE, Pole
from .strefy import POCZATEK_UWAGI, podpowiedz

ZRODLO_CZLOWIEK = "uzupełnione przez człowieka"
NIEPEWNE_AI = {"protokół – odczyt niepewny", "AI – do sprawdzenia", "wyliczone z audytu"}
NIEPEWNE = NIEPEWNE_AI | {"założenie domyślne", ZRODLO_PROJEKTANT}
OBRAZY = (".jpg", ".jpeg", ".png", ".webp")
BRAK_KLUCZA = ("Skan wymaga odczytu przez AI, a nie ma klucza API — wpisz go w zakładce „Ustawienia” "
               "i wrzuć ten plik ponownie.")


def liczba_pl(x: float, miejsc: int = 2) -> str:
    return f"{x:.{miejsc}f}".replace(".", ",")


def grupuj_pliki(pliki: list[tuple[str, bytes]]) -> list[tuple[str, list[tuple[str, bytes]]]]:
    """Każdy PDF i każdy Excel to osobny audyt; wszystkie zdjęcia razem to jeden audyt (strony protokołu)."""
    audyty, zdjecia = [], []
    for nazwa, tresc in pliki:
        if nazwa.lower().endswith(OBRAZY):
            zdjecia.append((nazwa, tresc))
        else:
            audyty.append((nazwa, [(nazwa, tresc)]))
    if zdjecia:
        audyty.append((f"{zdjecia[0][0]} (+{len(zdjecia) - 1} zdjęć)" if len(zdjecia) > 1 else zdjecia[0][0], zdjecia))
    return audyty


def komputerowy(nazwa: str, pliki: list[tuple[str, bytes]]) -> bool:
    """Komputerowy audyt FlexiPower (PDF z warstwą tekstu) — czytany wprost, bez AI."""
    return len(pliki) == 1 and nazwa.lower().endswith(".pdf") and rozpoznaj(pliki[0][1])


def nieodczytany(nazwa: str, pliki: list[tuple[str, bytes]], blad: str | None = None) -> dict:
    return {"id": hashlib.sha1(b"".join(z for _, z in pliki)).hexdigest()[:12], "nazwa": nazwa, "pliki": pliki,
            "dane": None, "pytania": [], "podsumowanie": "", "wynik": None, "blad": blad, "zapisano": None}


def przyjmij_odczyt(audyt: dict, w: WynikOdczytu, przez_ai: bool, dokladny: bool = False) -> None:
    audyt.update(dane=w.dane, pytania=w.pytania, podsumowanie=w.podsumowanie, przez_ai=przez_ai, dokladny=dokladny)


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
            przyjmij_odczyt(audyt, importuj(pliki[0][1]) if komp else odczytaj_audyt(pliki, dokladny=dokladny),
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


def strefa_do_potwierdzenia(dane: Dane) -> bool:
    return dane.get("strefa") is None or dane.zrodla.get("strefa") in NIEPEWNE_AI


def zaproponuj_strefe(dane: Dane) -> None:
    """Strefa wg gminy z audytu (w miejscu). Nie rusza strefy z protokołu ani wybranej przez człowieka."""
    if not strefa_do_potwierdzenia(dane):
        return
    p = podpowiedz(dane.get("gmina"))
    wlasna = (dane.uwagi.get("strefa") or "").startswith(POCZATEK_UWAGI)
    if p and p.strefa:
        dane.wartosci["strefa"], dane.zrodla["strefa"], dane.uwagi["strefa"] = p.strefa, "wyliczone z audytu", p.opis
        if "gmina" in dane.miejsca:
            dane.miejsca["strefa"] = dane.miejsca["gmina"]
    elif wlasna or dane.get("strefa") is None:  # gmina zmieniona na nieznaną albo niejednoznaczną
        dane.wartosci["strefa"] = None
        dane.zrodla.pop("strefa", None)
        brak = f"Nie znam gminy „{dane.get('gmina')}”." if dane.get("gmina") else "W audycie nie ma gminy."
        dane.uwagi["strefa"] = p.opis if p else (
            f"{brak} Wybierz strefę jak w innych adresach z tej inwestycji albo wpisz gminę w danych audytu, a program ją podpowie.")


def policz(audyt: dict) -> None:
    dane, problemy = normalizuj(audyt["dane"])
    zaproponuj_strefe(dane)
    audyt["dane"], audyt["wynik"], audyt["blad"] = dane, None, None
    if problemy:
        audyt["blad"] = "Popraw dane: " + "; ".join(problemy)
        return
    audyt["dane"] = dane = dopisz_jak_projektant(dane)  # czego nie ma w audycie, dopisujemy jak projektanci w Purmo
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
    return braki, niepewne


def stopnie(x: float) -> str:
    return f"{x:g}".replace("-", "−").replace(".", ",")


def zakres_wyniku(a: dict) -> str | None:
    """„7,2–10,4”: ile może wynieść wynik, gdy dopisane wartości okażą się inne; None, gdy to nic nie zmienia."""
    w = widelki(a["dane"]) if a["wynik"] else None
    if not w:
        return None
    od, do = (liczba_pl(x / 1000, 1) for x in w)
    return f"{od}–{do}" if od != do else None


def wynik_w_tabeli(a: dict) -> str:
    return liczba_pl(a["wynik"].phi_HL_kW) if a["wynik"] else "—"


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
    if n:
        return f"ostrzeżenia: {n}"
    n = len(dopisane(a["dane"]))
    return f"dopisano {n}" if n else "gotowe"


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


def miejsce_pola(a: dict, klucz: str) -> Miejsce | None:
    if klucz in a["dane"].miejsca:
        return a["dane"].miejsca[klucz]
    return next((p.miejsce for p in a["pytania"] if klucz in p.klucze and p.miejsce), None)


def tekst(v) -> str:
    if v is None:
        return ""
    if isinstance(v, float):
        return f"{v:g}".replace(".", ",")
    return str(v)


def stara_wartosc(p: Pole, dane: Dane) -> str:
    return (dane.get(p.klucz) or "") if p.rodzaj == "list" else tekst(dane.get(p.klucz))


def zastosuj(a: dict, wpisane: dict[str, str], potwierdzone: set[str]) -> None:
    """Przenosi wpisy z formularza do danych; pola zmienione lub obejrzane przez człowieka dostają jego źródło."""
    dane = a["dane"].kopia()
    dopisane_przed = {k: dane.get(k) for k in dopisane(dane)}
    for k, nowa in wpisane.items():
        p = POLA_WEJSCIOWE[k]
        if nowa != stara_wartosc(p, a["dane"]) or k in potwierdzone:
            dane.wartosci[k] = nowa or None
            if nowa:
                dane.zrodla[k] = ZRODLO_CZLOWIEK
    a["dane"] = dane
    a["zapisano"] = None
    policz(a)
    if any(a["dane"].zrodla.get(k) == ZRODLO_PROJEKTANT and a["dane"].get(k) != v for k, v in dopisane_przed.items()):
        a["odswiezenie"] = a.get("odswiezenie", 0) + 1  # np. po zmianie roku budowy — pola mają pokazać nowe wartości


def wiersz_purmo(p: purmo.ProjektPurmo, uwagi: list[purmo.Uwaga]) -> dict:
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
