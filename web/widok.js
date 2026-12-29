// Małe pomocniki do budowania strony. Teksty z audytów trafiają na stronę tylko jako tekst, nigdy jako HTML.

/** el('div.karta', { onclick }, dziecko, 'tekst', …) */
export function el(opis, atrybuty = {}, ...dzieci) {
  const [znacznik, ...klasy] = opis.split('.');
  const e = document.createElement(znacznik);
  if (klasy.length) e.className = klasy.join(' ');
  for (const [k, v] of Object.entries(atrybuty)) {
    if (v === undefined || v === null || v === false) continue;
    if (k.startsWith('on')) e.addEventListener(k.slice(2), v);
    else if (k in e && typeof v !== 'string') e[k] = v;
    else e.setAttribute(k, v === true ? '' : v);
  }
  e.append(...dzieci.flat().filter(d => d !== null && d !== undefined && d !== false));
  return e;
}

const IKONY = {
  plik: 'M7 3h7l5 5v13H7zM14 3v5h5', dodaj: 'M12 16V4m0 0 4.5 4.5M12 4 7.500 8.500M4 16v3a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-3',
  kosz: 'M5 7h14M10 7V4h4v3M7 7l1 13h8l1-13', ok: 'M5 12.500l4.500 4.500L19 7.500', uwaga: 'M12 4 2.500 20h19zM12 10v4.500M12 17.500v.1',
  pobierz: 'M12 4v12m0 0 4.500-4.500M12 16l-4.500-4.500M4 18v1a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-1',
  folder: 'M3 6h6l2 2.500h10V19H3z', odswiez: 'M19 12a7 7 0 1 1-2-5M19 3v5h-5'
};
export function ikona(nazwa) {
  const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  s.setAttribute('viewBox', '0 0 24 24'); s.setAttribute('aria-hidden', 'true');
  const p = document.createElementNS('http://www.w3.org/2000/svg', 'path');
  p.setAttribute('d', IKONY[nazwa]); s.append(p);
  return s;
}

/** 1 audyt, 2 audyty, 5 audytów, 22 audyty */
export function odmiana(n, jeden, kilka, wiele) {
  if (n === 1) return `1 ${jeden}`;
  return `${n} ${[2, 3, 4].includes(n % 10) && ![12, 13, 14].includes(n % 100) ? kilka : wiele}`;
}
export const kW = x => x.toFixed(2).replace('.', ',');

const KOLORY = [['zapisano', 'ok'], ['gotowe', 'ok'], ['w porządku', 'ok'], ['czyta', 'info'], ['dopisano', 'info'], ['potrzebny', 'info'],
  ['potwierdź', 'uwaga'], ['sprawdź', 'uwaga'], ['uzupełnij', 'uwaga'], ['ostrzeżenia', 'uwaga'], ['błąd', 'blad'], ['popraw', 'blad']];
export const kolorStatusu = s => KOLORY.find(([p]) => s.startsWith(p))?.[1] || 'info';

export function pobierz(tresc, nazwa, typ) {
  const url = URL.createObjectURL(tresc instanceof Blob ? tresc : new Blob([tresc], { type: typ }));
  el('a', { href: url, download: nazwa }).click();
  setTimeout(() => URL.revokeObjectURL(url), 60000);
}

let zegar;
export function komunikat(tekst, blad = false) {
  const k = document.getElementById('komunikat');
  k.textContent = tekst;
  k.classList.toggle('blad', blad);
  k.classList.add('widoczny');
  clearTimeout(zegar);
  zegar = setTimeout(() => k.classList.remove('widoczny'), blad ? 8000 : 4500);
}
