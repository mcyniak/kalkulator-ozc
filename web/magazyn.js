// Pamięć strony na tym komputerze: zapisane adresy z raportami (IndexedDB), folder na raporty i ustawienia.

const otworz = () => new Promise((ok, zle) => {
  const q = indexedDB.open('kalkulator-ozc', 1);
  q.onupgradeneeded = () => {
    q.result.createObjectStore('adresy', { keyPath: 'id' });
    q.result.createObjectStore('uchwyty');
  };
  q.onsuccess = () => ok(q.result);
  q.onerror = () => zle(q.error);
});
async function wBazie(sklep, tryb, praca) {
  const db = await otworz();
  try {
    return await new Promise((ok, zle) => {
      const t = db.transaction(sklep, tryb), q = praca(t.objectStore(sklep));
      t.oncomplete = () => ok(q?.result);
      t.onerror = t.onabort = () => zle(t.error);
    });
  } finally { db.close(); }
}

export const adresy = {
  wszystkie: async () => (await wBazie('adresy', 'readonly', s => s.getAll())).sort((a, b) => b.obliczono.localeCompare(a.obliczono)),
  async zapisz(a) {
    await wBazie('adresy', 'readwrite', s => s.put(a));
    navigator.storage?.persist?.().catch(() => {}); // prosi przeglądarkę, żeby nie czyściła listy sama z siebie
  },
  usun: id => wBazie('adresy', 'readwrite', s => s.delete(id))
};

// ---------------------------------------------------------------- folder na raporty (Chrome i Edge)

let uchwyt = null;
export const folder = {
  obslugiwany: typeof window.showDirectoryPicker === 'function',
  get nazwa() { return uchwyt?.name || ''; },
  async przypomnij() { uchwyt = await wBazie('uchwyty', 'readonly', s => s.get('raporty')).catch(() => null) || null; },
  async wybierz() {
    uchwyt = await window.showDirectoryPicker({ id: 'ozc-raporty', mode: 'readwrite' });
    await wBazie('uchwyty', 'readwrite', s => s.put(uchwyt, 'raporty'));
  },
  async odlacz() { uchwyt = null; await wBazie('uchwyty', 'readwrite', s => s.delete('raporty')); },
  /** Przeglądarka po ponownym otwarciu pyta o zgodę - musi to być od razu po kliknięciu, przed długą pracą. */
  async zgoda() {
    if (!uchwyt) return false;
    const o = { mode: 'readwrite' };
    return await uchwyt.queryPermission(o) === 'granted' || await uchwyt.requestPermission(o) === 'granted';
  },
  async zapisz(nazwa, tresc) {
    const w = await (await uchwyt.getFileHandle(nazwa, { create: true })).createWritable();
    try { await w.write(tresc); } catch (e) { await w.abort().catch(() => {}); throw e; }
    await w.close();
  }
};

// ---------------------------------------------------------------- ustawienia

const DOMYSLNE = { klucz: '', wysokosc: 2.5, oknaStandard: true };
export const ustawienia = {
  ...DOMYSLNE,
  wczytaj() { try { Object.assign(this, JSON.parse(localStorage.getItem('kalkulator-ozc') || '{}')); } catch { /* prywatne okno */ } },
  zapisz(zmiany) {
    Object.assign(this, zmiany);
    const { klucz, wysokosc, oknaStandard } = this;
    try { localStorage.setItem('kalkulator-ozc', JSON.stringify({ klucz, wysokosc, oknaStandard })); return true; } catch { return false; }
  }
};
