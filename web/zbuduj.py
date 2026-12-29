"""Buduje wersję kalkulatora do przeglądarki w folderze web-dist/ (tylko biblioteka standardowa Pythona).

    python web/zbuduj.py            # pobiera brakujące biblioteki (sprawdza sumy SHA-256) i składa stronę

Wzory nie są przepisane: do strony trafia ten sam folder ozc/ i ta sama konfiguracja, z których korzysta program na
Windows. Python działa w przeglądarce dzięki Pyodide.
"""
from __future__ import annotations

import hashlib
import io
import json
import shutil
import sys
import urllib.request
import zipfile
from pathlib import Path

WEB = Path(__file__).resolve().parent
PROJEKT = WEB.parent
CEL = PROJEKT / "web-dist"
PODRECZNE = PROJEKT / "web-cache"
STRONA = ["index.html", "styles.css", "app.js", "widok.js", "magazyn.js", "silnik.js", "vendor/anthropic.mjs",
          "vendor/inter-latin.woff2", "vendor/inter-latin-ext.woff2"]
NIEPOTRZEBNE = {"wyglad.py", "klucz_api.py"}  # tylko program na Windows (Streamlit, klucz w pliku)


def pobierz(p: dict) -> bytes:
    plik = PODRECZNE / p["sha256"][:12] / p["plik"]
    tresc = plik.read_bytes() if plik.exists() else urllib.request.urlopen(
        urllib.request.Request(p["url"], headers={"User-Agent": "python"}), timeout=180).read()
    if hashlib.sha256(tresc).hexdigest() != p["sha256"]:
        plik.unlink(missing_ok=True)
        sys.exit(f"Zła suma kontrolna: {p['plik']}")
    plik.parent.mkdir(parents=True, exist_ok=True)
    plik.write_bytes(tresc)
    return tresc


def paczka_programu() -> bytes:
    """Kod kalkulatora, konfiguracja, logo i czcionki raportu PDF w jednym ZIP-ie (powtarzalnym co do bajtu)."""
    pliki = {f"ozc/{p.name}": p.read_bytes() for p in (PROJEKT / "ozc").glob("*.py") if p.name not in NIEPOTRZEBNE}
    pliki |= {p.name: p.read_bytes() for p in (WEB / "python").glob("*.py")}
    pliki["konfiguracja.toml"] = (PROJEKT / "konfiguracja.toml").read_bytes()
    pliki["assets/logo_flexipower.png"] = (PROJEKT / "assets" / "logo_flexipower.png").read_bytes()
    pliki |= {f"czcionki/{p['plik']}": pobierz(p) for p in PACZKI if p["etap"] == "czcionki"}
    bufor = io.BytesIO()
    with zipfile.ZipFile(bufor, "w", zipfile.ZIP_DEFLATED) as z:
        for nazwa in sorted(pliki):
            z.writestr(zipfile.ZipInfo(nazwa, (2026, 1, 1, 0, 0, 0)), pliki[nazwa], zipfile.ZIP_DEFLATED)
    return bufor.getvalue()


PACZKI = json.loads((WEB / "paczki.json").read_text(encoding="utf-8"))


def main() -> None:
    shutil.rmtree(CEL, ignore_errors=True)
    (CEL / "python").mkdir(parents=True)
    for p in PACZKI:
        if p["etap"] != "czcionki":
            (CEL / "python" / p["plik"]).write_bytes(pobierz(p))
    program = paczka_programu()
    nazwa = f"program-{hashlib.sha256(program).hexdigest()[:10]}.zip"  # nowa treść = nowa nazwa, bez starej kopii w przeglądarce
    (CEL / nazwa).write_bytes(program)
    wersja = (PROJEKT / "ozc" / "__init__.py").read_text(encoding="utf-8").split('__version__ = "')[1].split('"')[0]
    (CEL / "paczki.json").write_text(json.dumps({
        "wersja": wersja, "program": nazwa,
        "start": [p["plik"] for p in PACZKI if p["etap"] == "start"],
        "raport": [p["plik"] for p in PACZKI if p["etap"] == "raport"]}), encoding="utf-8")
    for s in STRONA:
        if (WEB / s).exists():
            (CEL / s).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(WEB / s, CEL / s)
        else:
            print("brak pliku:", s)
    shutil.copyfile(PROJEKT / "assets" / "logo_flexipower.png", CEL / "logo.png")
    shutil.copyfile(PROJEKT / "szablony" / "szablon_OZC.xlsx", CEL / "szablon_OZC.xlsx")
    rozmiar = sum(p.stat().st_size for p in CEL.rglob("*") if p.is_file()) / 1048576
    print(f"Gotowe: {CEL} ({rozmiar:.0f} MB)")


if __name__ == "__main__":
    main()
