"""Nakładka na Purmo / Audytor OZC 6.7: odczyt wyników (.ozr) i raportów PDF, kontrola błędów, przeliczenie.

Czyta wyłącznie pliki danych użytkownika (wyniki obliczeń). Przeliczenie używa tych samych funkcji strat co
kalkulator, więc zgodność z Purmo na projektach wzorcowych (testy/dane/purmo_wzorce.json) sprawdza też kalkulator.
"""
from __future__ import annotations

import re
import struct
from dataclasses import dataclass, field

import pypdfium2 as pdfium

from .konfiguracja import wczytaj_konfiguracje
from .pdf import BLOKADA_PDF
from .straty import strata_gruntu, strata_przenikania, strata_wentylacji

BRAK = bytes.fromhex("00a0d885573476c3")  # tak Purmo zapisuje „brak wartości”
TYPY = {1: "Drzwi", 3: "Okna", 4: "Dach", 5: "Podłoga na gruncie", 8: "Strop wewnętrzny", 15: "Ściany zewnętrzne"}
OKNA_DRZWI, PODLOGA, STROP_WEWN = (1, 3), 5, 8
T_NORMOWA = 20.0


class BladPurmo(ValueError):
    """Plik nie jest wynikiem Purmo OZC albo ma nieznany układ."""


@dataclass
class PrzegrodaPurmo:
    symbol: str
    typ: int
    A: float
    U: float
    theta: float      # temperatura po drugiej stronie [°C]
    dT: float
    phi: float        # [W] wg Purmo

    @property
    def nazwa(self) -> str:
        return TYPY.get(self.typ, f"Przegroda „{self.symbol}”")


@dataclass
class PomieszczeniePurmo:
    phi_T: float
    phi_HL: float
    przegrody: list[PrzegrodaPurmo] = field(default_factory=list)
    wewn: float = 0.0         # [W] A·U·ΔT stropów/ścian do sąsiednich pomieszczeń (ΔT wg Purmo)

    @property
    def phi_V(self) -> float:
        return self.phi_HL - self.phi_T


@dataclass
class ProjektPurmo:
    nazwa: str
    adres: str
    theta_e: float
    theta_int: float                  # średnia ważona (zwykle jedna wartość w całym budynku)
    phi_T: float
    phi_V: float
    phi_HL: float                     # wynik, który pokazuje raport Purmo
    strop_wewn: float = 0.0           # doliczone „straty” między ogrzewanymi kondygnacjami [W]
    pomieszczenia: list[PomieszczeniePurmo] = field(default_factory=list)
    kubatura: float | None = None
    pow_ogrzewana: float | None = None
    dokladny: bool = True             # False: z samego PDF albo nietypowy projekt — bez przeliczenia
    nietypowy: bool = False           # .ozr, którego sumy nie da się odtworzyć


# ---------------------------------------------------------------------------
# .ozr — wyniki obliczeń
# ---------------------------------------------------------------------------

def _d(b: bytes, i: int) -> float | None:
    if i < 0 or i + 8 > len(b) or b[i:i + 8] == BRAK:
        return None
    v = struct.unpack_from("<d", b, i)[0]
    return v if v == v and abs(v) < 1e9 else None


def _tekst(b: bytes, i: int, maks: int = 60) -> str | None:
    if i < 0 or i + 2 > len(b):
        return None
    n = struct.unpack_from("<H", b, i)[0]
    if not 1 <= n <= maks:
        return None
    try:
        t = b[i + 2:i + 2 + 2 * n].decode("utf-16le")
    except UnicodeDecodeError:
        return None
    return t if len(t) == n and t.isprintable() else None


def _symbol_przed(b: bytes, koniec: int) -> tuple[str, int] | None:
    for n in range(1, 21):
        p = koniec - 2 - 2 * n
        if p >= 0 and struct.unpack_from("<H", b, p)[0] == n:
            t = _tekst(b, p)
            if t:
                return t, p
    return None


def wczytaj_ozr(zawartosc: bytes, nazwa: str = "") -> ProjektPurmo:
    b = zawartosc
    if not b.startswith(b"PWFILEVERINFOZC_"):
        raise BladPurmo("To nie jest plik Purmo/Audytor OZC.")
    pomieszczenia: list[PomieszczeniePurmo] = []
    poprzednia = None
    for m in re.finditer(re.escape(BRAK), b):
        baza = m.start()
        if baza + 0x160 > len(b):
            continue
        typ, jeden = struct.unpack_from("<ii", b, baza + 8)
        U = _d(b, baza + 0x67)
        if jeden != 1 or not 1 <= typ <= 40 or U is None or not 0.01 < U < 20:
            continue
        s = _symbol_przed(b, baza)
        if not s:
            continue
        symbol, start = s
        if poprzednia is None or start - poprzednia > 1500:  # nagłówek nowego pomieszczenia
            phi_T, phi_HL = _d(b, start - 0x40), _d(b, start - 0x28)
            if phi_T is None or phi_HL is None:
                continue
            pomieszczenia.append(PomieszczeniePurmo(phi_T, phi_HL))
        poprzednia = start
        pom = pomieszczenia[-1]
        k = baza + (0x10a if typ in OKNA_DRZWI else 0x91)
        A = _d(b, k)
        sasiad = _tekst(b, k + 0x18, 30) if typ not in OKNA_DRZWI else None
        if typ == STROP_WEWN or sasiad:  # przegroda do innego pomieszczenia: symbol sąsiada, θint, θ sąsiada, ΔT…
            roznica = _d(b, k + 0x18 + 2 + 2 * len(sasiad) + 0x10) if sasiad else None
            if A and roznica and 0.01 < abs(roznica) < 60:
                pom.wewn += A * U * roznica
            continue
        theta, dT, phi = _d(b, k + 0x1a), _d(b, k + 0x2a), _d(b, k + 0x3a)
        if None in (A, theta, dT, phi):
            raise BladPurmo(f"Nieznany układ danych przegrody „{symbol}”.")
        pom.przegrody.append(PrzegrodaPurmo(symbol, typ, A, U, theta, dT, phi))
    pomieszczenia = [p for p in pomieszczenia if p.przegrody]
    if not pomieszczenia:
        raise BladPurmo("Brak wyników w pliku — otwórz projekt w Purmo i uruchom „Obliczenia”.")
    # Suma kontrolna: odczyt musi odtwarzać ΦT każdego pomieszczenia. Gdy się nie zgadza (nietypowy projekt, np. różne
    # temperatury w pomieszczeniach), pokazujemy samą temperaturę i nie podajemy przeliczonego wyniku.
    zgodny = all(min(abs(suma - p.phi_T), abs(suma - p.wewn - p.phi_T)) <= max(2.0, 0.02 * abs(p.phi_T))
                 for p in pomieszczenia for suma in [sum(x.phi for x in p.przegrody)])
    zewn = [x for p in pomieszczenia for x in p.przegrody
            if x.typ != PODLOGA and -30 < x.theta < 5 and 0 < x.dT < 90]
    if not zewn:
        raise BladPurmo("Brak przegród zewnętrznych w pliku.")
    te = min(x.theta for x in zewn)
    waga = sum(x.A * x.U for x in zewn)
    ti = sum((x.theta + x.dT) * x.A * x.U for x in zewn) / waga
    # Purmo wykazuje przegrodę wewnętrzną w obu pomieszczeniach, a do sumy budynku dolicza ją raz.
    phi_T = sum(p.phi_T for p in pomieszczenia) + sum(p.wewn for p in pomieszczenia) / 2
    strop = phi_T - sum(x.phi for p in pomieszczenia for x in p.przegrody)
    phi_V = sum(p.phi_V for p in pomieszczenia)
    teksty = [t.strip() for t in (_tekst(b, x) for x in (0x21b, 0x286, 0x2f1, 0x35c)) if t is not None]
    adres = " ".join(t for t in teksty[3:4] if t) or nazwa
    return ProjektPurmo(nazwa, adres, round(te, 2), round(ti, 2), phi_T, phi_V, phi_T + phi_V, strop if zgodny else 0.0,
                        pomieszczenia, dokladny=zgodny, nietypowy=not zgodny)


# ---------------------------------------------------------------------------
# Raport PDF
# ---------------------------------------------------------------------------

_LICZBA = r"(-?[\d \xa0]+(?:,\d+)?)"


def wczytaj_raport_pdf(zawartosc: bytes, nazwa: str = "") -> ProjektPurmo:
    with BLOKADA_PDF:
        try:
            pdf = pdfium.PdfDocument(zawartosc)
            t = pdf[0].get_textpage().get_text_range()
        except Exception as e:  # noqa: BLE001 — uszkodzony plik
            raise BladPurmo("Nie udało się otworzyć PDF.") from e
    if "Projektowe obciążenie cieplne budynku" not in t or "SANKOM" not in t.upper():
        raise BladPurmo("To nie jest raport Purmo/Audytor OZC (albo jest to skan bez tekstu).")

    def wartosc(etykieta: str) -> float | None:
        m = re.search(etykieta + r"[^:\n]*:\s*" + _LICZBA, t)
        return float(re.sub(r"[ \xa0]", "", m[1]).replace(",", ".")) if m else None

    te, T, V, HL, kub, pow_, n = (wartosc(e) for e in (
        "Projektowa temperatura zewnętrzna", "strata ciepła przez przenikanie", "wentylacyjna strata ciepła",
        "Projektowe obciążenie cieplne budynku", "Kubatura ogrzewana budynku", "Powierzchnia ogrzewana budynku",
        "Średnia liczba wymian powietrza"))
    if None in (te, T, V, HL):
        raise BladPurmo("W raporcie brakuje temperatury zewnętrznej lub wyników.")
    # Raport nie podaje temperatury wewnętrznej — wynika z ΦV = 0,34 · n · V · (θint − θe).
    # Pewne tylko dla n = 0,5 (przy wyższych n raport zaokrągla krotność do jednego miejsca).
    ti = te + V / (0.34 * n * kub) if n == 0.5 and kub else float("nan")
    m = re.search(r"^Adres:\s*(.+)$", t.replace("\r", ""), flags=re.M)
    return ProjektPurmo(nazwa, m[1].strip() if m else nazwa, te, round(ti, 1), T, V, HL,
                        kubatura=kub, pow_ogrzewana=pow_, dokladny=False)


def wczytaj(zawartosc: bytes, nazwa: str) -> ProjektPurmo:
    if nazwa.lower().endswith(".pdf"):
        return wczytaj_raport_pdf(zawartosc, nazwa)
    if nazwa.lower().endswith((".ozd", ".~ozd")):
        raise BladPurmo("To plik z danymi (.ozd). Wrzuć plik wyników .ozr z tego samego folderu.")
    return wczytaj_ozr(zawartosc, nazwa)


# ---------------------------------------------------------------------------
# Przeliczenie i kontrola
# ---------------------------------------------------------------------------

def przelicz(p: ProjektPurmo, theta_int: float | None = None, theta_e: float | None = None,
             theta_me: float = 7.9) -> tuple[float, float] | None:
    """(ΦT, ΦV) [W] z geometrii i U z Purmo dla podanych temperatur, bez „strat” między piętrami.
    Bez argumentów: warunki projektu — wynik musi być równy Purmo. None, gdy znamy tylko PDF."""
    if not p.dokladny:
        return None
    phi_T = phi_V = 0.0
    for pom in p.pomieszczenia:
        ti0 = next((x.theta + x.dT for x in pom.przegrody if x.typ != PODLOGA), p.theta_int)
        ti = ti0 if theta_int is None else theta_int
        for x in pom.przegrody:
            te = x.theta if theta_e is None or x.typ == PODLOGA else theta_e
            phi_T += strata_gruntu(x.A, x.U, ti, theta_me) if x.typ == PODLOGA else strata_przenikania(x.A, x.U, ti - te)
        strumien = pom.phi_V / (0.34 * (ti0 - p.theta_e)) if ti0 != p.theta_e else 0.0
        phi_V += strata_wentylacji(strumien, ti - (p.theta_e if theta_e is None else theta_e))
    return phi_T, phi_V


@dataclass
class Uwaga:
    waga: str    # „błąd” | „sprawdź”
    tekst: str


def _kw(x: float) -> str:
    return f"{x / 1000:.1f}".replace(".", ",") + " kW"


def sprawdz(p: ProjektPurmo) -> list[Uwaga]:
    """Błędy danych, które psują wynik Purmo, mimo że sam rachunek jest poprawny."""
    uwagi: list[Uwaga] = []
    ti = p.theta_int
    if ti != ti:
        uwagi.append(Uwaga("sprawdź", "Z tego raportu nie da się odczytać temperatury wewnętrznej — wrzuć plik .ozr."))
    elif abs(ti - T_NORMOWA) > 0.6:
        uwagi.append(Uwaga("błąd" if abs(ti - T_NORMOWA) > 2.5 else "sprawdź",
                           f"Temperatura w domu to {ti:.0f} °C, a norma dla pokoi mieszkalnych podaje 20 °C — "
                           f"wynik jest {'zawyżony' if ti > T_NORMOWA else 'zaniżony'}."))
    if p.nietypowy:
        uwagi.append(Uwaga("sprawdź", "Nietypowy projekt (np. różne temperatury w pomieszczeniach) — nie przeliczam go, "
                                      "żeby nie podać błędnej liczby. Wynik Purmo jest tu sumą pomieszczeń."))
    if p.strop_wewn > 50:
        uwagi.append(Uwaga("błąd" if p.strop_wewn > 0.05 * p.phi_HL else "sprawdź",
                           f"Do wyniku doliczono {_kw(p.strop_wewn)} „strat” przez strop między ogrzewanymi piętrami. "
                           "To ciepło zostaje w domu — Purmo przyjęło po drugiej stronie stropu 16 °C zamiast temperatury piętra."))
    m = re.search(r"-\s*(7|18)\s*(?:st|\.oz|\.pdf|$)", p.nazwa, flags=re.I)
    if m and abs(p.theta_e + float(m[1])) > 0.5:
        uwagi.append(Uwaga("błąd", f"Nazwa pliku mówi −{m[1]} °C, a obliczono dla {f'{p.theta_e:g}'.replace('-', '−')} °C."))
    if p.dokladny:
        prz = [x for pom in p.pomieszczenia for x in pom.przegrody]
        if not any(x.typ == PODLOGA for x in prz):
            uwagi.append(Uwaga("sprawdź", "W projekcie nie ma podłogi na gruncie."))
        if not any(x.typ == 4 for x in prz):
            uwagi.append(Uwaga("sprawdź", "W projekcie nie ma dachu — straty przez dach nie są policzone."))
        okna = {round(x.U, 2) for x in prz if x.typ == 3}
        if okna == {1.6}:
            uwagi.append(Uwaga("sprawdź", "Wszystkie okna mają U = 1,6 (wartość z szablonu) — porównaj z audytem."))
        slabe = max((x.U for x in prz if x.typ == 15), default=0)
        if slabe > wczytaj_konfiguracje()["kontrola"]["U_sciany_max"]:
            uwagi.append(Uwaga("sprawdź", f"Ściana ma U = {slabe:.2f}".replace(".", ",") + " — praktycznie bez ocieplenia."))
    return uwagi
