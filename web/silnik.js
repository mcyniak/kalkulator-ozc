// Wątek z kalkulatorem: uruchamia Pythona (Pyodide) z tym samym kodem ozc/, co program na Windows.
// Strona wysyła {id, co, dane}, a dostaje {id, wynik} albo {id, blad}. Pliki nie wychodzą z komputera -
// wyjątkiem są skany, które na życzenie czyta Claude (zapytanie idzie stąd prosto do API Anthropic).
import { loadPyodide } from './python/pyodide.mjs';

const adres = p => new URL(p, import.meta.url).href;
let py, most, paczki, raporty;

const wczytaj = lista => py.loadPackage(lista.map(p => adres('python/' + p)), { messageCallback() {}, errorCallback() {} });

async function start() {
  const etap = opis => postMessage({ etap: opis });
  etap('Wczytuję kalkulator…');
  paczki = await (await fetch(adres('paczki.json'), { cache: 'no-cache' })).json();
  const program = fetch(adres(paczki.program)).then(r => {
    if (!r.ok) throw new Error('Brak pliku programu.');
    return r.arrayBuffer();
  });
  py = await loadPyodide({ indexURL: adres('python/') });
  etap('Przygotowuję odczyt audytów…');
  await wczytaj(paczki.start);
  py.unpackArchive(await program, 'zip', { extractDir: '/home/pyodide' });
  most = py.pyimport('most');
  const opis = naJs(most.opis());
  postMessage({ gotowe: opis });
  // Word, PDF i wykresy potrzebne są dopiero przy zapisie - doczytują się w tle.
  raporty = wczytaj(paczki.raport);
  raporty.catch(() => {});
}
const uruchomienie = start();
uruchomienie.catch(e => postMessage({ awaria: String(e?.message || e) }));

function naJs(w) {
  if (!w?.toJs) return w;
  const js = w.toJs({ dict_converter: Object.fromEntries, create_pyproxies: false });
  w.destroy();
  return js;
}
/** Wywołuje funkcję z most.py na zwykłych danych JS. */
function wywolaj(nazwa, ...arg) {
  const f = most[nazwa];
  const pyArg = arg.map(a => (a == null ? undefined : typeof a === 'object' ? py.toPy(a) : a)); // undefined = None
  try {
    return naJs(f(...pyArg));
  } finally {
    pyArg.forEach(a => a?.destroy?.());
    f.destroy();
  }
}

// ---------------------------------------------------------------- odczyt skanów przez Claude

let sdk;
const klient = async (klucz, opcje = {}) => {
  sdk ??= (await import('./vendor/anthropic.mjs')).default;
  // Klucz podaje użytkownik i zostaje w jego przeglądarce - stąd dangerouslyAllowBrowser.
  return new sdk({ apiKey: klucz, dangerouslyAllowBrowser: true, maxRetries: 4, ...opcje });
};
const tekst = odp => odp.content.filter(b => b.type === 'text').map(b => b.text).join('');

function opisBledu(e) {
  if (e?.status === 401) return 'Nieprawidłowy klucz API. Wpisz poprawny w Ustawieniach.';
  if (e?.status === 403) return 'Klucz nie ma dostępu do modelu. Sprawdź uprawnienia w konsoli Anthropic.';
  if (e?.status === 429) return 'Przekroczony limit zapytań API. Spróbuj za minutę.';
  if (e?.status === 400 || e?.status === 413) return `API odrzuciło zapytanie: ${e?.error?.error?.message || e.message}`;
  if (e?.status) return `Błąd API (${e.status}). Spróbuj ponownie później.`;
  return 'Brak połączenia z API. Sprawdź internet.';
}

async function czytajSkan({ nr, klucz, dokladny }) {
  const c = await klient(klucz);
  let odpowiedz;
  try {
    const strony = wywolaj('ai_strony', nr);
    let wskazane = null;
    if (strony) {
      try { wskazane = tekst(await c.messages.create(JSON.parse(strony))); }
      catch (e) { if (e?.status === 401 || e?.status === 403) throw e; } // bez wyboru stron czytamy całość
    }
    const zapytanie = JSON.parse(wywolaj('ai_zapytanie', nr, wskazane, dokladny));
    odpowiedz = await (dokladny ? c.beta.messages : c.messages).stream(zapytanie).finalMessage();
  } catch (e) {
    return wywolaj('ai_blad', nr, opisBledu(e));
  }
  return wywolaj('ai_wynik', nr, odpowiedz.stop_reason, tekst(odpowiedz), dokladny);
}

async function sprawdzKlucz({ klucz, model }) {
  try { await (await klient(klucz, { maxRetries: 0, timeout: 20000 })).models.retrieve(model); return null; }
  catch (e) { return opisBledu(e); }
}

// ---------------------------------------------------------------- polecenia strony

const POLECENIA = {
  czytajSkan, sprawdzKlucz,
  async raport({ arg }) {
    try { await raporty; } catch { raporty = wczytaj(paczki.raport); await raporty; } // np. chwilowy brak internetu
    return wywolaj('raport', ...arg);
  }
};

onmessage = async ({ data: { id, co, dane } }) => {
  try {
    await uruchomienie;
    postMessage({ id, wynik: await (POLECENIA[co] ? POLECENIA[co](dane) : wywolaj(co, ...(dane?.arg || []))) });
  } catch (e) {
    console.error(e);
    const linie = String(e?.message || e).trim().split('\n');
    postMessage({ id, blad: linie[linie.length - 1] });
  }
};
