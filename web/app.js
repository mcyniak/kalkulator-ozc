// Kalkulator OZC w przeglądarce - ekrany. Liczeniem i odczytem zajmuje się silnik.js (Python w osobnym wątku).
import { el, ikona, odmiana, kW, kolorStatusu, pobierz, komunikat } from './widok.js';
import { adresy, folder, ustawienia } from './magazyn.js';

const $ = s => document.querySelector(s);
const tresc = $('#tresc');
const TYP = {
  docx: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', pdf: 'application/pdf',
  xlsx: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', zip: 'application/zip'
};
const ROWNOLEGLE_SKANY = 4;

// ---------------------------------------------------------------- silnik

const silnik = new Worker('silnik.js', { type: 'module' });
const czekajace = new Map();
let nrPolecenia = 0, opis = null, oznajmGotowosc;
const gotowosc = new Promise(ok => { oznajmGotowosc = ok; });

silnik.onmessage = ({ data }) => {
  if (data.id) {
    const c = czekajace.get(data.id);
    czekajace.delete(data.id);
    if (data.blad) c.zle(new Error(data.blad)); else c.ok(data.wynik);
  } else if (data.etap) stanSilnika(data.etap);
  else if (data.gotowe) { opis = data.gotowe; stanSilnika(''); oznajmGotowosc(); }
  else if (data.awaria) awaria(data.awaria);
};
silnik.onerror = e => awaria(e.message);
function stanSilnika(t) { $('#silnik').textContent = t; $('#silnik').className = t ? 'silnik pracuje' : 'silnik'; }
function awaria(t) {
  console.error(t);
  $('#silnik').textContent = 'Nie udało się uruchomić kalkulatora. Odśwież stronę.';
  $('#silnik').className = 'silnik blad';
}
const wyslij = (co, dane) => new Promise((ok, zle) => {
  const id = ++nrPolecenia;
  czekajace.set(id, { ok, zle });
  silnik.postMessage({ id, co, dane });
});
/** Funkcja z web/python/most.py */
const licz = (co, ...arg) => wyslij(co, { arg });

// ---------------------------------------------------------------- strony

const STRONY = { audyty: stronaAudyty, zapisane: stronaZapisane, purmo: stronaPurmo, ustawienia: stronaUstawienia };
let otwarta = 'audyty';
function pokaz(nazwa) {
  otwarta = nazwa;
  for (const b of document.querySelectorAll('#menu button')) {
    if (b.dataset.strona === nazwa) b.setAttribute('aria-current', 'page'); else b.removeAttribute('aria-current');
  }
  return STRONY[nazwa]();
}
$('#menu').addEventListener('click', e => { const s = e.target.closest('button')?.dataset.strona; if (s) pokaz(s); });

const przycisk = (tekst, rodzaj, onclick, nazwaIkony, inne = {}) =>
  el(`button.przycisk.${rodzaj}`, { type: 'button', onclick, ...inne }, nazwaIkony && ikona(nazwaIkony), tekst);
const naglowek = (tytul, tekst) => el('header.tytul', {}, el('h2', {}, tytul), tekst && el('p', {}, tekst));
const znaczek = s => el(`span.znaczek.${kolorStatusu(s)}`, {}, s === 'czyta' ? 'czytam…' : s);
const ramka = (tytul, punkty) => el('div.ramka', {}, ikona('uwaga'),
  el('div', {}, el('strong', {}, tytul), el('ul', {}, punkty.map(p => el('li', {}, p)))));

function strefaPlikow(pole, naPliki, tytul, podpis, mala = false) {
  const s = el(`button.upuszczanie${mala ? '.mala' : ''}`, { type: 'button', onclick: () => pole.click() },
    ikona('dodaj'), el('strong', {}, tytul), podpis && el('span', {}, podpis));
  s.addEventListener('dragover', e => { e.preventDefault(); s.classList.add('nad'); });
  s.addEventListener('dragleave', () => s.classList.remove('nad'));
  s.addEventListener('drop', e => { e.preventDefault(); s.classList.remove('nad'); naPliki([...e.dataTransfer.files]); });
  pole.onchange = () => { const p = [...pole.files]; pole.value = ''; if (p.length) naPliki(p); };
  return s;
}
// Plik upuszczony obok pola nie może zamknąć strony (przeglądarka otworzyłaby go zamiast programu).
for (const t of ['dragover', 'drop']) window.addEventListener(t, e => e.preventDefault());

function potwierdz(tytul, tekst, tak) {
  return new Promise(ok => {
    const okno = el('dialog.okno', { onclose: () => { ok(okno.returnValue === 'tak'); okno.remove(); } },
      el('h2', {}, tytul), el('p', {}, tekst), el('div.okno-przyciski', {},
        przycisk('Anuluj', 'duch', () => okno.close('nie')), przycisk(tak, 'glowny', () => okno.close('tak'))));
    document.body.append(okno);
    okno.showModal();
  });
}

// ---------------------------------------------------------------- Audyty

let lista = [], strefy = [], wybrany = null, strefa = '';
const kolejnosc = new Map(); // nr audytu -> układ kart; karta nie znika spod ręki, gdy pole zostanie poprawione

async function stronaAudyty() {
  if (!lista.length) { pustaPartia(); return; }
  if (!$('.boczny')) {
    tresc.replaceChildren(el('div.uklad', {}, el('aside.boczny'), el('section.audyt', { id: 'audyt' })));
  }
  await otworzAudyt(wybrany ?? lista[0].nr);
}

function wyborStrefy() {
  const s = el('select', { onchange: () => { strefa = s.value; } }, el('option', { value: '' }, 'Według gminy z audytu'));
  gotowosc.then(() => {
    s.append(...opis.strefy.map(x => el('option', { value: x.nazwa }, `Strefa ${x.nazwa} (${x.theta_e} °C)`)));
    s.value = strefa;
  });
  return el('label.pole', {}, el('span', {}, 'Strefa klimatyczna dodawanych audytów'), s);
}

function pustaPartia() {
  const szablon = el('a', { href: 'szablon_OZC.xlsx', download: 'szablon_OZC.xlsx' }, 'szablon Excel');
  tresc.replaceChildren(el('div.strona.powitanie', {},
    naglowek('Policz obciążenie cieplne z audytu', 'Dodaj audyty, sprawdź wątpliwe pola i odbierz raport w Wordzie i PDF.'),
    strefaPlikow($('#pliki'), dodajPliki, 'Wybierz audyty albo przeciągnij je tutaj',
      'PDF, zdjęcia (JPG, PNG, WEBP) lub Excel. Każdy PDF to osobny adres.'),
    wyborStrefy(),
    el('p.drobny', {}, 'Strefę program podpowie na podstawie gminy. Wybierz ją tutaj tylko wtedy, gdy wiesz, że ma być inna. Zdjęcia dodane razem to strony jednego protokołu. Nie masz audytu? Wypełnij ', szablon, '.'),
    el('dl.co-dalej', {},
      el('div', {}, el('dt', {}, 'Audyty komputerowe i Excel'), el('dd', {}, 'Program czyta je sam. Pliki nie opuszczają tego komputera.')),
      el('div', {}, el('dt', {}, 'Skany i zdjęcia'), el('dd', {}, 'Czyta je Claude, więc trafiają do Anthropic. Potrzebny jest klucz API z Ustawień.')),
      el('div', {}, el('dt', {}, 'Braki w audycie'), el('dd', {}, 'Program dopisuje typowe wartości jak projektanci w Purmo i wyraźnie je oznacza.')))));
}

async function dodajPliki(pliki) {
  const dobre = pliki.filter(p => /\.(pdf|jpe?g|png|webp|xlsx)$/i.test(p.name));
  if (dobre.length < pliki.length) komunikat('Pominięto pliki innego typu niż PDF, zdjęcie lub Excel.', true);
  if (!dobre.length) return;
  try {
    const dane = await Promise.all(dobre.map(async p => [p.name, new Uint8Array(await p.arrayBuffer())]));
    await gotowosc;
    stanSilnika('Wczytuję pliki…');
    const nowe = await licz('dodaj', dane, strefa || null, !!ustawienia.klucz);
    wybrany ??= nowe[0].nr;
    await odswiez();
    if (otwarta === 'audyty') await stronaAudyty();
    const skany = nowe.filter(n => n.tryb === 'ai').map(n => n.nr);
    const odczytSkanow = czytajSkany(skany);
    for (const { nr } of nowe.filter(n => n.tryb === 'program')) {
      await licz('czytaj_program', nr);
      await poOdczycie(nr);
    }
    stanSilnika(skany.length ? 'Claude czyta skany (1–3 min)…' : '');
    await odczytSkanow;
  } catch (e) { komunikat(`Nie udało się dodać plików: ${e.message}`, true); } finally { stanSilnika(''); }
}
async function czytajSkany(numery, dokladny = false) {
  const kolejka = [...numery];
  const pracownik = async () => {
    for (let nr; (nr = kolejka.shift()) !== undefined;) {
      if (!lista.some(a => a.nr === nr)) continue; // usunięty z listy, zanim przyszła na niego kolej
      const blad = await wyslij('czytajSkan', { nr, klucz: ustawienia.klucz, dokladny }).catch(e => e.message);
      if (!lista.some(a => a.nr === nr)) continue;
      if (blad && dokladny) komunikat(blad, true);
      if (!blad) kolejnosc.delete(nr);
      await poOdczycie(nr);
    }
  };
  await Promise.all(Array.from({ length: Math.min(ROWNOLEGLE_SKANY, kolejka.length) }, pracownik));
}
async function pobierzListe() { [lista, strefy] = await Promise.all([licz('lista'), licz('strefy')]); }
async function odswiez() {
  await pobierzListe();
  if (otwarta === 'audyty') rysujListe();
}
async function poOdczycie(nr) {
  await odswiez();
  if (otwarta === 'audyty' && nr === wybrany) await otworzAudyt(nr);
}

function rysujListe() {
  const b = $('.boczny');
  if (!b) return;
  if (!b.childNodes.length) {
    b.append(el('div.boczny-gora', {}, el('h2'), przycisk('Wyczyść', 'duch.maly', wyczysc)), el('div', { id: 'strefy' }), el('ul.lista'),
      el('div.boczny-dol', {}, przycisk('', 'drugi.szeroki', zapiszGotowe, null, { id: 'zapisz-gotowe' }),
        strefaPlikow($('#pliki'), dodajPliki, 'Dodaj audyty', null, true), wyborStrefy()));
  }
  const gotowe = lista.filter(a => /^(gotowe|dopisano)/.test(a.status)).length; // tak samo jak gotowe() w most.py
  b.querySelector('h2').textContent = odmiana(lista.length, 'audyt', 'audyty', 'audytów');
  $('#zapisz-gotowe').textContent = `Zapisz gotowe (${gotowe})`;
  $('#zapisz-gotowe').hidden = !gotowe;
  $('#strefy').replaceChildren(...strefyDoPotwierdzenia());
  const ul = b.querySelector('.lista'), fokus = ul.contains(document.activeElement);
  ul.replaceChildren(...lista.map(a => el('li', {},
    el('button', { type: 'button', 'aria-current': a.nr === wybrany && 'true', onclick: () => otworzAudyt(a.nr) },
      el('span.nazwa', {}, a.adres), el('span.kw', {}, a.kW === '—' ? '' : `${a.kW} kW`), znaczek(a.status)))));
  if (fokus) ul.querySelector('[aria-current]')?.focus();
}
/** Strefa podpowiedziana z gminy: potwierdza się ją raz dla wszystkich adresów z tej gminy. */
function strefyDoPotwierdzenia() {
  if (!strefy.length) return [];
  const pewne = strefy.filter(s => s.pewna), reszta = strefy.filter(s => !s.pewna);
  return [el('section.strefy', { 'aria-label': 'Strefa klimatyczna' }, el('strong', {}, 'Strefa klimatyczna'),
    pewne.length > 0 && [el('ul', {}, pewne.map(s => el('li', { title: s.opis }, `${s.gmina}: strefa ${s.strefa} (${s.theta_e} °C), ${odmiana(s.ile, 'audyt', 'audyty', 'audytów')}`))),
      przycisk(pewne.length > 1 ? 'Potwierdź strefy' : 'Potwierdź strefę', 'drugi.maly', potwierdzStrefy, 'ok')],
    reszta.map(s => el('p.drobny', {}, `${s.gmina}: ${s.strefa ? 'przy granicy stref' : 'kilka gmin o tej nazwie'}. `,
      el('button.link', { type: 'button', onclick: () => otworzAudyt(s.pierwszy) }, 'Sprawdź w audycie'))))];
}
async function potwierdzStrefy() {
  await zmianyWToku;
  await licz('potwierdz_strefy');
  for (const u of kolejnosc.values()) for (const g in u) u[g] = u[g].filter(k => k !== 'strefa');
  await odswiez();
  await otworzAudyt(wybrany);
  komunikat('Strefa potwierdzona.');
}
async function wyczysc() {
  const niezapisane = lista.filter(a => a.odczytany && !a.zapisano).length;
  if (niezapisane && !await potwierdz('Wyczyścić listę?', `${odmiana(niezapisane, 'audyt nie jest zapisany', 'audyty nie są zapisane', 'audytów nie jest zapisanych')}. Zapisane raporty zostaną.`, 'Wyczyść')) return;
  await licz('usun', null);
  lista = []; strefy = []; wybrany = null; kolejnosc.clear();
  pokaz('audyty');
}

// ------------------------------------------------ jeden audyt

let audyt = null, zmianyWToku = Promise.resolve();

async function otworzAudyt(nr) {
  await zmianyWToku;
  wybrany = nr;
  rysujListe();
  const dane = await licz('szczegoly', nr);
  if (wybrany !== nr || otwarta !== 'audyty') return;
  audyt = dane;
  rysujAudyt();
}

const GRUPY = [
  ['braki', 'Do uzupełnienia', 'Bez tych danych nie da się policzyć wyniku. Poszukaj ich w dokumencie. Jeśli ich tam nie ma, zapytaj audytora.'],
  ['niepewne', 'Do potwierdzenia', 'Odczytane niepewnie albo wyliczone. Porównaj z dokumentem. Jeśli się zgadza, niczego nie zmieniaj.'],
  ['dopisane', 'Dopisane przez program', 'Tego nie ma w audycie. Program przyjął typowe wartości jak projektanci w Purmo i zaznaczy to w raporcie. Nie musisz nic wpisywać.']
];

function rysujAudyt() {
  const a = audyt, miejsce = $('#audyt');
  if (a.czyta || !a.odczytany) {
    miejsce.replaceChildren(el('div.pusto', {}, a.czyta && el('div.krecek'),
      el('h2', {}, a.czyta ? 'Czytam audyt' : 'Nie odczytano audytu'),
      el('p', {}, a.czyta ? `${a.plik}. Skan zajmuje zwykle 1–3 minuty. W tym czasie możesz sprawdzać inne audyty.` : a.blad),
      !a.czyta && el('div.rzad', {},
        a.strony > 0 && !!ustawienia.klucz && przycisk('Czytaj jeszcze raz', 'glowny', () => czytajPonownie(false), 'odswiez'),
        !ustawienia.klucz && przycisk('Wpisz klucz API', 'glowny', () => pokaz('ustawienia')),
        przycisk('Usuń z listy', 'duch', usunAudyt, 'kosz'))));
    return;
  }
  if (!kolejnosc.has(a.nr)) kolejnosc.set(a.nr, { braki: [], niepewne: [], dopisane: [] });
  miejsce.replaceChildren(
    el('div.audyt-srodek', {},
      el('header.audyt-gora', {}, el('div', {}, el('h2', { id: 'a-adres' }), el('p.drobny', {}, a.plik)),
        przycisk('Usuń z listy', 'duch.maly', usunAudyt, 'kosz')),
      el('div', { id: 'a-wynik' }), el('div', { id: 'a-uwagi' }),
      GRUPY.map(([g, tytul, tekst]) => el('section.grupa', { id: `g-${g}`, hidden: true },
        el('h3', {}, tytul), el('p.drobny', {}, tekst), el('div.karty'))),
      rozwijane('Wszystkie dane audytu', wszystkieDane),
      rozwijane('Obliczenia krok po kroku', c => c.append(kroki(audyt.wynik?.kroki || ['Najpierw uzupełnij brakujące dane.'])), 'kroki'),
      a.strony > 0 && rozwijane('Podgląd całego dokumentu', podgladDokumentu),
      a.przez_ai && !a.dokladny && rozwijane('Odczyt wygląda źle?', c => c.append(
        el('p', {}, 'Dokładniejszy model lepiej czyta trudne pismo. Kosztuje ok. 0,25 USD za audyt (zwykły odczyt ok. 0,01 USD) i trwa 1–2 minuty. Zastąpi wpisane dotąd poprawki.'),
        przycisk('Przeczytaj dokładniej', 'drugi', () => czytajPonownie(true))))),
    el('footer.akcje', {}, el('p', { id: 'a-stan' }),
      przycisk('Zatwierdź i zapisz raport', 'glowny', zapiszJeden, 'ok', { id: 'zatwierdz' })));
  miejsce.scrollTop = 0;
  uaktualnij();
}
function rozwijane(tytul, rysuj, nazwa) {
  const cialo = el('div.rozwijane-cialo');
  const d = el('details.rozwijane', { 'data-nazwa': nazwa, ontoggle: () => {
    if (d.open && !cialo.childNodes.length) { rysuj(cialo); uaktualnijPola(); }
  } }, el('summary', {}, tytul), cialo);
  return d;
}

/** Odświeża wynik, ostrzeżenia i wartości w polach bez przebudowy formularza. */
function uaktualnij() {
  const a = audyt, w = a.wynik, uklad = kolejnosc.get(a.nr);
  $('#a-adres').textContent = a.adres;
  $('#a-wynik').replaceChildren(w ? kartaWyniku(w) : el('div.wynik.brak', {}, el('p', {}, a.braki.length ?
    `Wynik pojawi się po uzupełnieniu: ${odmiana(a.braki.length, 'pole', 'pola', 'pól')}.` : a.blad)));
  $('#a-uwagi').replaceChildren(...[
    w?.ostrzezenia.length > 0 && ramka('Do sprawdzenia', w.ostrzezenia),
    a.pytania.length > 0 && pytaniaDoAudytora(a),
    a.podsumowanie && el('p.drobny', {}, a.podsumowanie)].filter(Boolean));
  for (const [g] of GRUPY) {
    const sekcja = $(`#g-${g}`), juz = Object.values(uklad).flat(), karty = sekcja.querySelector('.karty');
    uklad[g].push(...a[g].filter(k => !juz.includes(k)));
    for (const k of uklad[g]) if (!karty.querySelector(`[data-karta="${k}"]`)) karty.append(kartaPola(k));
    sekcja.hidden = !uklad[g].length;
  }
  uaktualnijPola();
  const obliczenia = $('#audyt [data-nazwa="kroki"] .rozwijane-cialo');
  if (obliczenia.childNodes.length) obliczenia.replaceChildren(kroki(w?.kroki || ['Najpierw uzupełnij brakujące dane.']));
  const zostalo = [a.braki.length && `do wpisania: ${a.braki.length}`, a.niepewne.length && `do potwierdzenia: ${a.niepewne.length}`].filter(Boolean).join(', ');
  $('#a-stan').textContent = a.zapisano ? 'Zapisano. Raport jest w „Zapisanych adresach”.' :
    a.braki.length ? `Zostało ${zostalo}.` :
    a.niepewne.length ? 'Zatwierdzenie potwierdza też wartości odczytane niepewnie.' :
    a.dopisane.length ? 'Możesz zatwierdzić. Dopisane wartości będą wymienione w raporcie.' :
    w ? 'Wszystkie dane są gotowe.' : a.blad || '';
  $('#zatwierdz').lastChild.textContent = a.zapisano ? 'Zapisz ponownie' : 'Zatwierdź i zapisz raport';
}
function pytaniaDoAudytora(a) {
  return el('section.pytania', { 'aria-label': 'Pytania do audytora' }, el('div', {}, el('strong', {}, 'Pytania do audytora'),
    el('p.drobny', {}, a.wynik ? 'Raport możesz zapisać bez czekania. Z odpowiedzią wynik będzie dokładniejszy.' : 'Bez odpowiedzi nie da się policzyć wyniku.'),
    el('ul', {}, a.pytania.map(p => el('li', {}, p)))),
  przycisk('Skopiuj wiadomość', 'drugi.maly', async () => {
    try { await navigator.clipboard.writeText(a.wiadomosc); komunikat('Skopiowano. Wklej wiadomość do audytora.'); }
    catch { komunikat('Przeglądarka nie pozwoliła skopiować. Zaznacz pytania i skopiuj je ręcznie.', true); }
  }));
}
function kartaWyniku(w) {
  const fakty = [['Na metr', `${w.na_m2} W/m²`], ['Powierzchnia ogrzewana', `${w.pow} m²`],
    ['Kubatura', `${w.kubatura} m³`], ['Strefa', `${w.strefa} (${w.theta_e} °C)`]];
  return el('div.wynik', {},
    el('div.wynik-glowny', {}, el('p.wynik-kw', {}, w.kW, el('small', {}, ' kW')), el('p', {}, 'projektowe obciążenie cieplne'),
      w.zakres && el('p.zakres', {}, `Program dopisał część danych, więc prawdziwy wynik to zwykle ${w.zakres} kW.`)),
    el('dl.fakty', {}, fakty.map(([n, v]) => el('div', {}, el('dt', {}, n), el('dd', {}, v)))),
    el('ul.straty', { 'aria-label': 'Straty ciepła' }, w.rozbicie.filter(r => r.udzial >= 0.005).map(r => el('li', {},
      el('span', {}, r.nazwa),
      el('span.slupek', {}, el('i', { style: `width:${(100 * r.udzial / w.rozbicie[0].udzial).toFixed(1)}%` })),
      el('span.ile', {}, `${r.kW} kW`)))));
}
function uaktualnijPola() {
  const a = audyt;
  for (const pole of document.querySelectorAll('#audyt [data-klucz]')) {
    if (pole !== document.activeElement && !pole.classList.contains('zle')) pole.value = a.wartosci[pole.dataset.klucz] ?? '';
  }
  for (const s of document.querySelectorAll('#audyt [data-stan]')) {
    const k = s.dataset.stan;
    const [t, kolor] = a.braki.includes(k) ? ['uzupełnij', 'uwaga'] : a.niepewne.includes(k) ? ['potwierdź', 'uwaga'] :
      a.dopisane.includes(k) ? ['dopisane', 'info'] : a.zrodla[k] === 'uzupełnione przez człowieka' ? ['sprawdzone', 'ok'] : ['', ''];
    s.className = `znaczek ${kolor}`;
    s.textContent = t;
    s.hidden = !t;
  }
  for (const u of document.querySelectorAll('#audyt [data-uwaga]')) u.textContent = a.uwagi[u.dataset.uwaga] || '';
}

function poleWejsciowe(k, id) {
  const p = opis.pola[k];
  const wspolne = { id, 'data-klucz': k, onchange: e => zmien(e.target) };
  if (p.rodzaj === 'list') {
    return el('select', wspolne, el('option', { value: '' }, 'wybierz'), p.opcje.map(o => el('option', { value: o }, o)));
  }
  return el('input', { ...wspolne, type: 'text', autocomplete: 'off', inputmode: p.rodzaj === 'text' ? 'text' : 'decimal',
    onkeydown: e => { if (e.key === 'Enter') e.target.blur(); } });
}
const etykieta = (k, id) => el('label', { for: id }, opis.pola[k].etykieta, opis.pola[k].jednostka && el('small', {}, ` [${opis.pola[k].jednostka}]`));
const obrazek = (bajty, alt) => el('img', { alt, src: URL.createObjectURL(new Blob([bajty], { type: 'image/jpeg' })),
  onload: e => URL.revokeObjectURL(e.target.src) });

function kartaPola(k) {
  const p = opis.pola[k], id = `k-${k}`, miejsceObrazu = el('div.wycinek');
  if (audyt.miejsca.includes(k)) {
    licz('wycinek_pola', audyt.nr, k).then(w => {
      if (w) miejsceObrazu.append(obrazek(w.obraz, `Fragment audytu: ${p.etykieta}`), el('span', {}, `strona ${w.strona}`));
    }).catch(() => {});
  } else if (audyt.strony) miejsceObrazu.append(el('p.drobny', {}, 'Nie ma tego w dokumencie.'));
  return el('article.karta', { 'data-karta': k },
    el('div', {}, el('div.karta-gora', {}, etykieta(k, id), el('span', { 'data-stan': k })), el('p.dzial', {}, p.dzial),
      poleWejsciowe(k, id), el('p.blad-pola', { role: 'alert' }), el('p.drobny', { 'data-uwaga': k })),
    audyt.strony > 0 && miejsceObrazu);
}
function wszystkieDane(c) {
  for (const s of opis.sekcje) {
    c.append(el('fieldset', {}, el('legend', {}, s.tytul), s.klucze.map(k => el('div.wiersz', {}, etykieta(k, `w-${k}`),
      el('div', {}, poleWejsciowe(k, `w-${k}`), el('p.blad-pola', { role: 'alert' })),
      el('div', {}, el('span', { 'data-stan': k }), el('p.drobny', { 'data-uwaga': k }),
        opis.pola[k].podpowiedz && el('p.drobny', {}, opis.pola[k].podpowiedz))))));
  }
}
function zmien(pole) {
  const nr = audyt.nr;
  zmianyWToku = zmianyWToku.then(async () => {
    const w = await licz('zmien', nr, pole.dataset.klucz, pole.value);
    pole.classList.toggle('zle', !!w.blad_pola);
    pole.parentElement.querySelector('.blad-pola').textContent = w.blad_pola || '';
    if (w.blad_pola) return;
    if (audyt.nr === nr) { audyt = w; if (otwarta === 'audyty') uaktualnij(); }
    await odswiez();
  }).catch(e => komunikat(`Nie udało się przeliczyć: ${e.message}`, true));
}
function kroki(linie) {
  const c = el('div.kroki-obliczen');
  let tabela = null;
  for (const l of linie.flatMap(x => x.split('\n'))) {
    if (l.startsWith('|')) {
      if (/^\|[-:|]+\|$/.test(l)) continue;
      const kom = l.slice(1, -1).split('|').map(x => x.trim());
      if (tabela) tabela.append(el('tr', {}, kom.map(x => el('td', {}, x))));
      else c.append(el('div.przewijana', {}, tabela = el('table', {}, el('tr', {}, kom.map(x => el('th', {}, x))))));
      continue;
    }
    tabela = null;
    if (l.startsWith('### ')) c.append(el('h4', {}, l.slice(4)));
    else if (l.trim()) c.append(el('p', {}, l.replace(/^- /, '').replaceAll('**', '')));
  }
  return c;
}
function podgladDokumentu(c) {
  const nr = audyt.nr;
  for (let s = 1; s <= audyt.strony; s++) {
    const m = el('div.strona-dokumentu', {}, el('span', {}, `Strona ${s}`));
    c.append(m);
    new IntersectionObserver((w, o) => { // strona rysuje się dopiero, gdy ktoś do niej przewinie
      if (!w.some(x => x.isIntersecting)) return;
      o.disconnect();
      licz('strona', nr, s).then(j => { if (j) m.append(obrazek(j, `Strona ${s} audytu`)); }).catch(() => {});
    }, { rootMargin: '300px' }).observe(m);
  }
}
async function czytajPonownie(dokladny) {
  if (!ustawienia.klucz) { komunikat('Najpierw wpisz klucz API w Ustawieniach.', true); return; }
  const nr = audyt.nr;
  audyt = { ...audyt, czyta: true };
  rysujAudyt();
  await czytajSkany([nr], dokladny);
}
async function usunAudyt() {
  const { nr, adres, odczytany, zapisano } = audyt;
  if (odczytany && !zapisano && !await potwierdz('Usunąć audyt z listy?', `${adres}. Audyt nie jest zapisany.`, 'Usuń')) return;
  await licz('usun', nr);
  kolejnosc.delete(nr);
  const i = lista.findIndex(a => a.nr === nr);
  await pobierzListe();
  wybrany = (lista[i] || lista[i - 1])?.nr ?? null;
  pokaz('audyty');
}

// ------------------------------------------------ zapis raportów

let zapisuje = false;
async function zapiszRaport(nr, doFolderu) {
  const r = await licz('raport', nr);
  await adresy.zapisz({ id: r.id, adres: r.adres, kW: r.kW, obliczono: r.obliczono, nazwa: r.nazwa,
    docx: new Blob([r.docx], { type: TYP.docx }), pdf: new Blob([r.pdf], { type: TYP.pdf }), xlsx: new Blob([r.xlsx], { type: TYP.xlsx }) });
  if (!doFolderu) return r;
  try {
    await folder.zapisz(`${r.nazwa}.docx`, r.docx);
    await folder.zapisz(`${r.nazwa}.pdf`, r.pdf);
  } catch (e) {
    throw new Error(`Raport jest w „Zapisanych adresach”, ale nie udało się go zapisać w folderze „${folder.nazwa}” (${e.message}).`);
  }
  return r;
}
async function podczasZapisu(praca) {
  if (zapisuje) return;
  zapisuje = true;
  document.body.classList.add('zapisuje');
  try {
    const doFolderu = await folder.zgoda().catch(() => false); // najpierw zgoda: przeglądarka pyta tylko tuż po kliknięciu
    stanSilnika('Tworzę raport Word i PDF…');
    await praca(doFolderu);
    if (folder.nazwa && !doFolderu) komunikat(`Raport jest w „Zapisanych adresach”. Bez zgody przeglądarki nie zapisano go w folderze „${folder.nazwa}”.`, true);
  } catch (e) { komunikat(e.message, true); } finally {
    zapisuje = false;
    document.body.classList.remove('zapisuje');
    stanSilnika('');
    await odswiez();
  }
}
const zapiszJeden = () => podczasZapisu(async doFolderu => {
  await zmianyWToku;
  const zle = $('#audyt .zle');
  if (zle) { zle.focus(); throw new Error('Popraw wartość zaznaczoną na czerwono.'); }
  const nr = audyt.nr, powod = await licz('zatwierdz', nr);
  if (powod) {
    audyt = await licz('szczegoly', nr);
    uaktualnij();
    $(`#k-${audyt.braki[0]}`)?.focus();
    throw new Error(`Nie zapisano. ${powod}`);
  }
  const r = await zapiszRaport(nr, doFolderu);
  komunikat(`Zapisano: ${r.adres}, ${kW(r.kW)} kW${doFolderu ? ` (też w folderze „${folder.nazwa}”)` : ''}.`);
  await pobierzListe();
  if (otwarta === 'audyty') await otworzAudyt(await licz('nastepny', nr) ?? nr);
});
const zapiszGotowe = () => podczasZapisu(async doFolderu => {
  await zmianyWToku;
  const numery = await licz('gotowe');
  for (const [i, nr] of numery.entries()) {
    stanSilnika(`Tworzę raporty: ${i + 1} z ${numery.length}…`);
    await zapiszRaport(nr, doFolderu);
  }
  komunikat(`Zapisano ${odmiana(numery.length, 'raport', 'raporty', 'raportów')}.`);
  if (otwarta === 'audyty') await otworzAudyt(numery.includes(wybrany) ? await licz('nastepny', wybrany) ?? wybrany : wybrany);
});
window.addEventListener('beforeunload', e => {
  if (lista.some(a => !a.zapisano && (a.odczytany || a.status === 'czyta'))) e.preventDefault();
});

// ---------------------------------------------------------------- Zapisane adresy

async function stronaZapisane() {
  const wszystkie = await adresy.wszystkie().catch(() => []);
  if (otwarta !== 'zapisane') return;
  const s = el('div.strona', {}, naglowek('Zapisane adresy',
    'Lista jest tylko w tej przeglądarce, na tym komputerze. Wyczyszczenie danych przeglądarki ją usunie, dlatego warto wskazać folder na raporty.'), ustawFolder());
  tresc.replaceChildren(s);
  if (!wszystkie.length) {
    s.append(el('div.pusto', {}, el('h3', {}, 'Nie ma jeszcze zapisanych adresów'), el('p', {}, 'Zatwierdź audyt, a jego raport pojawi się tutaj.')));
    return;
  }
  const szukaj = el('input', { type: 'search', placeholder: 'Szukaj adresu', 'aria-label': 'Szukaj adresu', oninput: () => rysuj() });
  const cialo = el('tbody');
  const otworzPdf = a => { const u = URL.createObjectURL(a.pdf); window.open(u, '_blank', 'noopener'); setTimeout(() => URL.revokeObjectURL(u), 60000); };
  const usun = async a => {
    if (!await potwierdz('Usunąć zapisany adres?', `${a.adres}. Pliki zapisane wcześniej w folderze zostaną.`, 'Usuń')) return;
    await adresy.usun(a.id);
    stronaZapisane();
  };
  const rysuj = () => {
    const q = szukaj.value.trim().toLocaleLowerCase('pl');
    const pasujace = wszystkie.filter(a => a.adres.toLocaleLowerCase('pl').includes(q));
    cialo.replaceChildren(...pasujace.map(a => el('tr', {},
      el('td', {}, a.adres), el('td.liczba', {}, kW(a.kW)), el('td', {}, a.obliczono.slice(0, 10)),
      el('td', {}, el('div.rzad', {},
        przycisk('Word', 'drugi.maly', () => pobierz(a.docx, `${a.nazwa}.docx`)),
        przycisk('PDF', 'drugi.maly', () => otworzPdf(a)),
        przycisk('Dane', 'drugi.maly', () => pobierz(a.xlsx, `${a.nazwa} - dane.xlsx`), null, { title: 'Excel z danymi. Możesz go potem dodać w „Audytach” i poprawić.' }),
        przycisk('', 'duch.maly', () => usun(a), 'kosz', { 'aria-label': `Usuń ${a.adres}` }))))));
    if (!pasujace.length) cialo.append(el('tr', {}, el('td', { colspan: '4' }, 'Brak pasującego adresu.')));
  };
  const sprobuj = praca => async () => { try { await praca(); } catch (e) { komunikat(e.message, true); } };
  rysuj();
  s.append(el('div.rzad.nad-tabela', {}, szukaj,
    przycisk('Tabela Excel', 'drugi', sprobuj(async () => pobierz(
      await licz('tabela_excel', wszystkie.map(a => ({ adres: a.adres, kW: a.kW, obliczono: a.obliczono, nazwa: a.nazwa }))), 'OZC_adresy.xlsx', TYP.xlsx)), 'pobierz'),
    przycisk('Wszystkie raporty (ZIP)', 'drugi', sprobuj(async () => {
      const pliki = [];
      for (const a of wszystkie) for (const r of ['docx', 'pdf']) pliki.push([`${a.nazwa}.${r}`, new Uint8Array(await a[r].arrayBuffer())]);
      pobierz(await licz('spakuj', pliki), 'OZC_raporty.zip', TYP.zip);
    }), 'pobierz')),
  el('div.tabela', {}, el('table', {}, el('thead', {}, el('tr', {},
    el('th', {}, 'Adres'), el('th.liczba', {}, 'OZC [kW]'), el('th', {}, 'Obliczono'), el('th', {}, 'Raport'))), cialo)));
}
function ustawFolder() {
  const r = el('div.folder');
  const rysuj = () => r.replaceChildren(...[ikona('folder'),
    el('p', {}, !folder.obslugiwany ? 'Automatyczny zapis do folderu działa w Chrome i Edge. Tutaj pobieraj raporty z listy.' :
      folder.nazwa ? ['Raporty Word i PDF trafiają też do folderu ', el('strong', {}, folder.nazwa), '.'] :
      'Wskaż folder, np. na wspólnym dysku, a każdy raport zapisze się tam sam.'),
    folder.obslugiwany && przycisk(folder.nazwa ? 'Zmień folder' : 'Wybierz folder', 'drugi.maly', async () => {
      try { await folder.wybierz(); rysuj(); } catch (e) { if (e.name !== 'AbortError') komunikat(`Nie udało się użyć tego folderu: ${e.message}`, true); }
    }),
    folder.nazwa && przycisk('Odłącz', 'duch.maly', async () => { await folder.odlacz(); rysuj(); })].filter(Boolean));
  rysuj();
  return r;
}

// ---------------------------------------------------------------- Kontrola Purmo

let projekty = [];
const KOLUMNY_PURMO = ['Na zewnątrz [°C]', 'W domu [°C]', 'Purmo [kW]', 'Przy 20 °C [kW]', 'Różnica'];
async function sprawdzProjekty(pliki) {
  try {
    await gotowosc;
    stanSilnika('Sprawdzam projekty…');
    projekty = [];
    for (const p of pliki) projekty.push(await licz('kontrola_purmo', p.name, new Uint8Array(await p.arrayBuffer())));
  } catch (e) { komunikat(e.message, true); }
  stanSilnika('');
  if (otwarta === 'purmo') stronaPurmo();
}
function stronaPurmo() {
  const dobre = projekty.filter(p => p.wiersz), zle = projekty.filter(p => p.blad), zUwagami = dobre.filter(p => p.uwagi.length);
  tresc.replaceChildren(el('div.strona', {},
    naglowek('Kontrola Purmo', 'Sprawdza projekty policzone w Purmo lub Audytorze OZC: szuka błędów w danych i podaje wynik przy 20 °C w domu. Plików nie zmienia ani nigdzie nie wysyła.'),
    strefaPlikow($('#pliki-purmo'), sprawdzProjekty, 'Wybierz wyniki Purmo albo przeciągnij je tutaj',
      'Najlepiej plik .ozr, który powstaje obok projektu po „Obliczeniach”. Z raportu PDF da się sprawdzić tylko temperaturę.'),
    zle.length > 0 && ramka('Nie odczytano', zle.map(p => `${p.plik}: ${p.blad}`)),
    dobre.length > 0 && [
      el('div.tabela', {}, el('table', {},
        el('thead', {}, el('tr', {}, el('th', {}, 'Adres'), KOLUMNY_PURMO.map(k => el('th.liczba', {}, k)), el('th', {}, 'Ocena'))),
        el('tbody', {}, dobre.map(({ wiersz: w }) => el('tr', {}, el('td', {}, w.Adres, el('p.drobny', {}, w.Plik)),
          KOLUMNY_PURMO.map(k => el('td.liczba', {}, w[k])), el('td', {}, znaczek(w.Ocena))))))),
      el('p.drobny', {}, '„Przy 20 °C” to ta sama bryła i te same U z Purmo, ale 20 °C w domu i bez strat między ogrzewanymi piętrami.'),
      zUwagami.map(p => el('section.grupa', {}, el('h3', {}, p.wiersz.Adres), el('ul.uwagi-purmo', {}, p.uwagi.map(u => el('li', {},
        el(`span.znaczek.${u.waga === 'błąd' ? 'blad' : 'uwaga'}`, {}, u.waga), el('span', {}, u.tekst)))))),
      !zUwagami.length && el('p.dobrze', {}, ikona('ok'), 'Nie znaleziono błędów.')]));
}

// ---------------------------------------------------------------- Ustawienia

const zastosujUstawienia = () => licz('ustaw', ustawienia.wysokosc, ustawienia.oknaStandard);

function stronaUstawienia() {
  const klucz = el('input', { type: 'password', autocomplete: 'off', spellcheck: 'false', placeholder: 'sk-ant-…' });
  const stan = el('p.drobny', { role: 'status' });
  const usun = przycisk('Usuń klucz', 'duch', () => { ustawienia.zapisz({ klucz: '' }); opisKlucza(); });
  const opisKlucza = () => {
    stan.textContent = ustawienia.klucz ? `Klucz jest zapisany (…${ustawienia.klucz.slice(-4)}). Skany będą odczytywane.` : 'Brak klucza. Audyty komputerowe i Excel działają bez niego.';
    usun.hidden = !ustawienia.klucz;
  };
  const sprawdz = przycisk('Sprawdź i zapisz', 'glowny', async () => {
    const k = klucz.value.trim();
    if (!k) { klucz.focus(); return; }
    sprawdz.disabled = true;
    stan.textContent = 'Sprawdzam klucz…';
    try {
      await gotowosc;
      const blad = await wyslij('sprawdzKlucz', { klucz: k, model: opis.model });
      if (blad) { stan.textContent = blad; return; }
      if (!ustawienia.zapisz({ klucz: k })) komunikat('Przeglądarka nie pozwala zapisać klucza, więc zadziała tylko do zamknięcia strony.', true);
      klucz.value = '';
      opisKlucza();
    } catch (e) { stan.textContent = e.message; } finally { sprawdz.disabled = false; }
  });
  opisKlucza();
  const zmienLiczenie = async z => {
    ustawienia.zapisz(z);
    try { await zastosujUstawienia(); await odswiez(); komunikat('Zapisano. Otwarte audyty są przeliczone.'); } catch (e) { komunikat(e.message, true); }
  };
  const wysokosci = [[2.5, '2,5 m (Strzałkowo, Łowicz)'], [3, '3,0 m (Zagórów)']].map(([v, t]) => el('label.wybor', {},
    el('input', { type: 'radio', name: 'wysokosc', checked: ustawienia.wysokosc === v, onchange: () => zmienLiczenie({ wysokosc: v }) }), t));
  const wersja = el('p.drobny');
  gotowosc.then(() => { wersja.textContent = `Wersja ${opis.wersja}, te same wzory co w programie na Windows.`; });
  tresc.replaceChildren(el('div.strona.waska', {}, naglowek('Ustawienia', 'Zapisują się tylko w tej przeglądarce, na tym komputerze.'),
    el('section.grupa', {}, el('h3', {}, 'Klucz API Anthropic'),
      el('p.drobny', {}, 'Potrzebny tylko do skanów i zdjęć. Odczyt kosztuje ok. 0,01 USD za audyt. Klucz utworzysz na platform.claude.com w „API Keys”.'),
      el('label.pole', {}, el('span', {}, 'Nowy klucz'), klucz), el('div.rzad', {}, sprawdz, usun), stan),
    el('section.grupa', {}, el('h3', {}, 'Zgodność z Purmo'),
      el('p.drobny', {}, 'Ustaw tak jak w szablonie projektantów. Wtedy te same dane dają ten sam wynik.'),
      el('fieldset.wybory', {}, el('legend', {}, 'Wysokość kondygnacji w szablonie'), wysokosci),
      el('label.wybor', {}, el('input', { type: 'checkbox', checked: ustawienia.oknaStandard, onchange: e => zmienLiczenie({ oknaStandard: e.target.checked }) }),
        'Okna co najmniej U = 1,6 i drzwi 1,5, jak w szablonie'),
      el('p.drobny', {}, 'Odznacz, żeby liczyć dokładnie z U podanym w audycie. Wartość wpisana ręcznie zawsze ma pierwszeństwo.')),
    el('section.grupa', {}, el('h3', {}, 'Folder na raporty'), ustawFolder()),
    el('section.grupa', {}, el('h3', {}, 'Jak liczy program'),
      el('p', {}, 'Obciążenie cieplne całego budynku według PN-EN 12831:2006, a straty do gruntu według PN-EN ISO 13370. Bryła domu powstaje tak, jak rysują ją projektanci w Purmo OZC 6.7. Na 44 domach średnia różnica to 0,2%.'),
      wersja)));
}

// ---------------------------------------------------------------- start

ustawienia.wczytaj();
folder.przypomnij();
stanSilnika('Wczytuję kalkulator…');
pokaz('audyty');
zastosujUstawienia().catch(() => {});
