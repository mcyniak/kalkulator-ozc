"""Wspólny wygląd aplikacji: style, nagłówki, odmiana liczebników i kolory statusów."""
from __future__ import annotations

import html

import streamlit as st

STYL = """<style>
:root {--tekst2: #5B6470; --linia: #DDE0E6; --czerwien: #D02C3F;}
::selection {background: #F8D3D8;}
[data-testid="stMainBlockContainer"] {padding-top: 2.6rem; padding-bottom: 3rem; max-width: 1120px;}
[data-testid="stDecoration"] {display: none;}

/* Tekst */
h1 {font-size: 1.8rem !important; font-weight: 700 !important; letter-spacing: -.015em; padding: 0 !important;}
h2 {font-size: 1.25rem !important; font-weight: 650 !important; letter-spacing: -.005em; padding: 1.1rem 0 .6rem 0 !important;}
h3 {font-size: 1.02rem !important; font-weight: 650 !important; padding: .3rem 0 0 0 !important;}
[data-testid="stCaptionContainer"] {opacity: 1;}
[data-testid="stCaptionContainer"] p {color: var(--tekst2) !important;}
/* Streamlit cofa dół bloku tekstu o 1rem, stąd dolne marginesy powyżej 1rem */
.ozc-opis {color: var(--tekst2); max-width: 84ch; line-height: 1.5; margin: .25rem 0 1.3rem 0;}
.ozc-podsumowanie {font-size: 1rem; margin: 0 0 1.1rem 0; font-variant-numeric: tabular-nums;}
.ozc-podsumowanie b {font-weight: 650;}
.ozc-podsumowanie span {color: var(--tekst2);}

/* Menu boczne: lista pozycji zamiast kółek wyboru */
[data-testid="stSidebar"] [data-testid="stElementContainer"]:has([data-testid="stRadio"]),
[data-testid="stSidebar"] [data-testid="stRadio"], [data-testid="stSidebar"] [data-testid="stRadioGroup"] {width: 100% !important;}
[data-testid="stSidebar"] [data-testid="stRadioGroup"] {gap: .15rem;}
[data-testid="stSidebar"] [data-testid="stRadioGroup"] > div {width: 100%;}
[data-testid="stSidebar"] [data-testid="stRadioOption"] {width: 100%; margin: 0; padding: .5rem .7rem;
  border-radius: .5rem; cursor: pointer; transition: background-color .15s ease-out;}
[data-testid="stSidebar"] [data-testid="stRadioOption"] > div > div:first-child {display: none;}
[data-testid="stSidebar"] [data-testid="stRadioOption"] p {font-size: .96rem; display: flex; align-items: center; gap: .55rem;}
[data-testid="stSidebar"] [data-testid="stRadioOption"] [role="img"] {color: var(--tekst2); font-size: 1.25rem;}
[data-testid="stSidebar"] [data-testid="stRadioOption"]:hover {background: #E9EBEF;}
[data-testid="stSidebar"] [data-testid="stRadioOption"][data-selected="true"] {background: #FFFFFF; box-shadow: 0 1px 2px rgba(30,35,41,.12);}
[data-testid="stSidebar"] [data-testid="stRadioOption"][data-selected="true"] p {font-weight: 650;}
[data-testid="stSidebar"] [data-testid="stRadioOption"][data-selected="true"] [role="img"] {color: var(--czerwien);}
[data-testid="stSidebar"] [data-testid="stRadioOption"][data-focus-visible] {outline: 2px solid #1E2329; outline-offset: 1px;}
.ozc-program {font-weight: 650; font-size: 1.02rem; margin: 0 0 1.2rem 0;}
.ozc-program span {display: block; font-weight: 400; font-size: .88rem; color: var(--tekst2);}

/* Pole na pliki po polsku */
[data-testid="stFileUploaderDropzone"] {background: #FAFBFC; border: 1.5px dashed #B9BFC9; padding: 1.1rem 1rem;}
[data-testid="stFileUploaderDropzone"]:hover {border-color: var(--czerwien);}
span:has(+ [data-testid="stFileUploaderDropzoneInstructions"]) button p {font-size: 0;}
span:has(+ [data-testid="stFileUploaderDropzoneInstructions"]) button p::after {content: "Wybierz pliki"; font-size: .95rem;}
[data-testid="stFileUploaderDropzoneInstructions"] span {font-size: 0;}
[data-testid="stFileUploaderDropzoneInstructions"] span::after {content: "albo przeciągnij je tutaj"; font-size: .92rem; color: var(--tekst2);}

/* Wynik audytu */
.st-key-wynik_gotowy, .st-key-wynik_wstepny {padding: 1.1rem 1.3rem !important;}
.st-key-wynik_gotowy {background: #F4F5F7;}
.st-key-wynik_wstepny {background: #FFF5DC; border-color: #EBD49A !important;}
[data-testid="stMetricValue"] {font-size: 2.3rem; font-weight: 650; letter-spacing: -.02em; font-variant-numeric: tabular-nums; line-height: 1.2;}
.ozc-fakty {display: grid; grid-template-columns: repeat(var(--kolumny), 1fr); gap: .7rem 1.4rem; margin: 0 0 1rem 0;}
.ozc-fakty dt {font-size: .84rem; color: #545C67; font-weight: 400;}
.ozc-fakty dd {margin: 0; font-weight: 600; font-variant-numeric: tabular-nums;}

/* Trzy kroki na pustym ekranie */
.ozc-kroki {display: grid; grid-template-columns: repeat(auto-fit, minmax(15rem, 1fr)); gap: 1.2rem 2.2rem; margin: 0 0 1rem 0; padding: 0; list-style: none; counter-reset: k;}
.ozc-kroki li {counter-increment: k; margin: 0; padding: .9rem 0 0 0; border-top: 1px solid var(--linia); color: var(--tekst2); line-height: 1.5; font-size: .95rem;}
.ozc-kroki b {display: block; color: #1E2329; font-weight: 650; font-size: 1.02rem; margin-bottom: .2rem;}
.ozc-kroki b::before {content: counter(k) ". ";}

/* Pasek z przyciskami zawsze pod ręką */
[data-testid="stLayoutWrapper"]:has(> .st-key-akcje) {position: sticky; bottom: 0; z-index: 5;}
.st-key-akcje {background: #FFFFFF; border-top: 1px solid var(--linia); padding: .8rem 0 .9rem 0;}

/* Lista adresów i ustawienia */
.st-key-lista [data-testid="stHorizontalBlock"] {border-top: 1px solid var(--linia); padding-top: .55rem;}
.st-key-lista [data-testid="stLayoutWrapper"]:first-child [data-testid="stHorizontalBlock"] {border-top: 0; padding-top: 0;}
.st-key-lista {gap: .55rem; font-variant-numeric: tabular-nums;}
.st-key-ustawienia {max-width: 46rem;}
@media (prefers-reduced-motion: reduce) {* {transition: none !important;}}
</style>"""

# Początek statusu → kolor znacznika w tabelach.
KOLORY_STATUSOW = (
    ("zapisano", "green"), ("gotowe", "green"), ("w porządku", "green"),
    ("potwierdź", "orange"), ("sprawdź", "orange"), ("uzupełnij", "orange"), ("ostrzeżenia", "orange"),
    ("potrzebny klucz", "blue"), ("błąd", "red"), ("popraw", "red"),
)


def wlacz_styl() -> None:
    st.markdown(STYL, unsafe_allow_html=True)


def naglowek(tytul: str, opis: str) -> None:
    st.title(tytul, anchor=False)
    st.markdown(f'<p class="ozc-opis">{opis}</p>', unsafe_allow_html=True)


def sekcja(tytul: str, opis: str | None = None) -> None:
    st.header(tytul, anchor=False)
    if opis:
        st.caption(opis)


def odmiana(n: int, jeden: str, kilka: str, wiele: str) -> str:
    """1 audyt, 2 audyty, 5 audytów, 22 audyty."""
    if n == 1:
        return f"{n} {jeden}"
    return f"{n} {kilka if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14) else wiele}"


def podsumowanie(calosc: str, czesci: list[str]) -> None:
    """Jedno zdanie zamiast rzędu kafelków z cyframi; zera pomija wywołujący."""
    reszta = f' <span>— {html.escape(", ".join(czesci))}</span>' if czesci else ""
    st.markdown(f'<p class="ozc-podsumowanie"><b>{html.escape(calosc)}</b>{reszta}</p>', unsafe_allow_html=True)


def fakty(pary: list[tuple[str, str]]) -> None:
    pola = "".join(f"<div><dt>{html.escape(n)}</dt><dd>{html.escape(w)}</dd></div>" for n, w in pary)
    st.markdown(f'<dl class="ozc-fakty" style="--kolumny: {2 if len(pary) == 4 else 3}">{pola}</dl>', unsafe_allow_html=True)


def kroki(lista: list[tuple[str, str]]) -> None:
    st.markdown('<ol class="ozc-kroki">' + "".join(f"<li><b>{t}</b>{o}</li>" for t, o in lista) + "</ol>",
                unsafe_allow_html=True)


def kolumna_statusu(etykieta: str, statusy: list[str]):
    """Kolumna tabeli z kolorowym znacznikiem; komórka to lista z jednym statusem."""
    opcje = sorted(set(statusy))
    kolory = [next((k for poczatek, k in KOLORY_STATUSOW if s.startswith(poczatek)), "gray") for s in opcje]
    return st.column_config.MultiselectColumn(etykieta, options=opcje, color=kolory)
