"""Podpowiedź strefy klimatycznej na podstawie gminy z audytu. Ostatnie słowo ma zawsze człowiek."""
from __future__ import annotations

import re
from functools import lru_cache
from typing import NamedTuple

from .strefy_dane import GMINY

POCZATEK_UWAGI = "Strefa z gminy: "  # po tym poznajemy własną podpowiedź, np. po zmianie gminy


class Podpowiedz(NamedTuple):
    strefa: str | None   # None = kilka gmin o tej nazwie leży w różnych strefach
    pewna: bool          # False = gmina leży do 10 km od granicy stref albo nazwa jest niejednoznaczna
    opis: str


def nazwa_gminy(tekst: str | None) -> str:
    """„GMINA STRZAŁKOWO (wiejska)” → „strzałkowo” """
    t = re.sub(r"\(.*?\)", " ", (tekst or "").lower().replace("–", "-"))
    t = re.split(r"[,;/]|\bpow(?:iat|\.)|\bwoj(?:ewództwo|\.)", t)[0]
    t = re.sub(r"\b\d\d-\d{3}\b|^\s*(?:gmina|gm\.|miasto|m\.)(?=\s|\w)|\b(?:gmina|miasto)\b", " ", t)
    return re.sub(r"\s*-\s*", "-", " ".join(t.split())).strip(" .-")


@lru_cache(maxsize=1)
def _spis() -> dict[str, list[tuple[str, str, tuple[str, ...]]]]:
    """nazwa → [(gmina, powiat, (strefa, sąsiednie strefy…))]"""
    spis: dict[str, dict] = {}
    for wiersz in GMINY.splitlines():
        powiat, grupy = wiersz.split("|")
        for grupa in grupy.split(";"):
            strefy, gminy = grupa.split(":")
            for g in gminy.split(","):
                spis.setdefault(nazwa_gminy(g), {}).setdefault((g, powiat), []).append(strefy.split("/"))
    # Miasto i gmina wiejska o tej samej nazwie w jednym powiecie to jedna pozycja; gdy leżą w różnych strefach — chłodniejsza.
    return {n: [(g, p, tuple(dict.fromkeys([max(s[0] for s in st), *sorted(x for s in st for x in s)])))
                for (g, p), st in w.items()] for n, w in spis.items()}


def _lista(slowa) -> str:
    s = list(dict.fromkeys(slowa))
    return s[0] if len(s) == 1 else ", ".join(s[:-1]) + " i " + s[-1]


def podpowiedz(gmina: str | None) -> Podpowiedz | None:
    """None = nie ma takiej gminy (np. wpisano samą wieś)."""
    pasujace = _spis().get(nazwa_gminy(gmina), [])
    if not pasujace:
        return None
    wskazany = [t for t in pasujace if re.search(rf"\bpow(?:iat|\.)\s*{re.escape(t[1].lower())}\b", gmina.lower())]
    pasujace = wskazany or pasujace
    nazwa, powiaty = pasujace[0][0], [p for _, p, _ in pasujace]
    if len({s[0] for *_, s in pasujace}) > 1:
        opcje = _lista(f"{p} (strefa {s[0]})" for _, p, s in pasujace)
        return Podpowiedz(None, False, f"{POCZATEK_UWAGI}jest kilka gmin {nazwa}, w powiatach: {opcje}. Wybierz właściwą strefę.")
    strefa = pasujace[0][2][0]
    gdzie = f"{nazwa}, powiat{'y' if len(set(powiaty)) > 1 else ''} {_lista(powiaty)}"
    blisko = sorted({x for *_, s in pasujace for x in s})
    if len(blisko) > 1:
        return Podpowiedz(strefa, False, f"{POCZATEK_UWAGI}{gdzie}. Gmina leży przy granicy stref {_lista(blisko)}, przyjęto {strefa}. "
                                         "Jeśli projektant tej inwestycji przyjął inną, wybierz ją. Jedna strefa zmienia wynik o ok. 5%.")
    return Podpowiedz(strefa, True, f"{POCZATEK_UWAGI}{gdzie}. Wg mapy z normy PN-EN 12831 to strefa {strefa}.")
