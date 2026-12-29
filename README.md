# Kalkulator OZC

Projektowe obciążenie cieplne całego budynku (PN-EN 12831:2006) do doboru pompy ciepła,
liczone na podstawie protokołu audytu.

## Instalacja (bez uprawnień administratora)
Pobierz `Kalkulator-OZC-vX.Y.Z.zip` z zakładki **Releases**, rozpakuj i uruchom `Kalkulator OZC.exe`.
Wyniki zapisują się w `Dokumenty\Kalkulator OZC` — nowa wersja programu ich nie kasuje.

Dla programisty: dwuklik `uruchom.bat` (Python 3.11+, środowisko tworzy się samo).
Nowe wydanie .exe: `git tag v0.2.0 && git push origin v0.2.0` — GitHub zbuduje ZIP automatycznie.

Komputerowe audyty FlexiPower (PDF z tekstem) program czyta sam — bez AI i bez klucza.
Skany i zdjęcia protokołów odręcznych czyta AI, co wymaga klucza API Anthropic — wpisz go raz w zakładce
**Ustawienia** (zapisuje się lokalnie w `%LOCALAPPDATA%\Kalkulator OZC`, nigdy w kodzie ani repozytorium).

## Wersja w przeglądarce
https://mcyniak.github.io/kalkulator-ozc/ — bez instalowania, najlepiej w Chrome lub Edge. Liczy w przeglądarce ten sam kod
`ozc/` (Python przez Pyodide), więc wyniki są identyczne z programem na Windows. Audyty komputerowe i Excel nie opuszczają
komputera; skany wysyła do Anthropic dopiero po wpisaniu klucza API. Lista adresów i klucz zostają w tej przeglądarce.

- `web/python/most.py` — połączenie strony z kalkulatorem, `web/python/raport_pdf.py` — PDF bez Worda.
- `web/paczki.json` — przypięte wersje bibliotek z sumami SHA-256.
- Próba na komputerze: `python web/zbuduj.py`, potem `python -m http.server -d web-dist`.
- Każda zmiana wzorów na gałęzi `main` publikuje stronę sama (`.github/workflows/strona.yml`). Program na Windows nadal
  wymaga nowego wydania (tag).

## Praca z audytami
1. **Audyty** → przeciągnij PDF-y (każdy PDF = osobny adres, można wiele naraz) → „Odczytaj”.
   Działają wszystkie formaty: komputerowe audyty FlexiPower, skany protokołów odręcznych (stare i nowe wersje
   formularza, z tabelą okien na elewacjach) i wypełniony `szablony/szablon_OZC.xlsx`. Zdjęcia stron jednego
   protokołu wrzuca się razem w osobnej partii. Skan bez klucza API nie blokuje reszty partii.
2. Tabela pokazuje OZC i status każdego audytu, program od razu otwiera pierwszy do sprawdzenia. Sekcja
   **Do uzupełnienia / Do potwierdzenia** pokazuje tylko pola, których nie udało się odczytać albo które są
   szacunkiem — z wycinkiem audytu w tym miejscu. Ostrzeżenia (np. ściana bez ocieplenia, nietypowe W/m²,
   wynik niezgodny ze zużyciem paliwa) wskazują audyty, w których zwykle jest błąd danych.
3. Wpisz lub popraw wartości i kliknij **„Zatwierdź i zapisz raport”** — program liczy OZC, tworzy raport
   w Wordzie i PDF (`OZC_<adres>_<data>_<godzina>`, układ FlexiPower Group; PDF tworzy zainstalowany Word)
   i przechodzi do następnego audytu. „Zapisz gotowe” zapisuje naraz audyty bez braków i ostrzeżeń.
4. **Lista adresów** — Adres | OZC [kW] | Word | PDF; eksport do Excela z linkami do raportów.
   W **Ustawieniach** można wskazać dodatkowy folder na raporty (np. na Dysku współdzielonym).

## Zgodność z Purmo i kontrola projektów
- Bryła domu powstaje tak, jak rysują ją projektanci w Purmo/Audytor OZC 6.7 (`[geometria] metoda = "purmo"`).
  Te same dane dają ten sam wynik: 44 domy przez cały program, średnia różnica 0,2%, 41 z 44 w ±1%
  (`testy/test_zgodnosc_purmo.py`; dane wzorcowe `testy/dane/purmo_*` są tylko lokalnie, bez nich te testy się pomijają). Kalkulator nie ma „strojonych” dodatków.
- Wysokość kondygnacji z szablonu (2,5 m Strzałkowo/Łowicz, 3,0 m Zagórów) ustawia się w **Ustawieniach**.
- Zakładka **Kontrola Purmo**: wrzuć `.ozr` (albo raport PDF) — program pokaże złą temperaturę w domu, „straty” między
  piętrami, pomyloną temperaturę zewnętrzną i poda wynik przy 20 °C.
- Czego nie ma w audycie (ocieplenie, mur, podłoga, okna, drzwi), program dopisuje tak, jak projektanci w Purmo: typową
  wartość dla wieku domu (`[dopisywanie]` w `konfiguracja.toml`). Jest oznaczona „dopisane jak w Purmo”, widać ją
  na ekranie razem z zakresem wyniku i w raporcie Word. Wymiarów domu program nie zgaduje.
- Strefę klimatyczną podpowiada z gminy (`ozc/strefy.py`), a człowiek ją potwierdza. Norma podaje strefy tylko na mapie, więc
  przy gminach do 10 km od granicy stref program pisze, że strefa jest niepewna.

## Pliki
- `konfiguracja.toml` — wszystkie wartości normowe, biblioteka przegród, założenia domyślne (ze źródłami).
  Po zmianie uruchom `python generuj_szablon.py`, żeby odświeżyć szablon Excel.
- `ozc/` — kalkulator (geometria, przegrody, grunt, obliczenia), odczyt AI, raporty.
- `testy/` — testy: `.venv\Scripts\python.exe -m pytest`
