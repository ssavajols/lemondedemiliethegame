// Joue les cartes sans affichage, bien plus vite que le temps reel. Usage : node simule.js [carte,...] [parties] [dif]
const fs = require('fs'), vm = require('vm'), W = './Web/';
const [q = '', nb = '4', dif = '0'] = process.argv.slice(2);
const rien = () => {}, el = () => ({ getContext: () => new Proxy({}, { get: (o, k) => k === 'measureText' ? () => ({ width: 9 }) : k === 'createLinearGradient' ? () => ({ addColorStop: rien }) : rien, set: () => true }), style: {}, getBoundingClientRect: () => ({}), dataset: {} });
const g = { console: { log: rien, warn: rien }, setTimeout, clearTimeout, Promise, Math, performance, URLSearchParams, Uint8Array, atob, localStorage: { getItem: () => null, setItem: rien }, navigator: {}, location: { search: '?robot=1&dif=' + dif + (process.env.DUO ? '&duo=1' : '') }, document: { getElementById: el, createElement: el, querySelectorAll: () => [] },
  addEventListener: rien, requestAnimationFrame: rien, devicePixelRatio: 1, innerWidth: 1280, innerHeight: 720, Audio: class { play() { return Promise.resolve(); } pause() {} }, Image: class { set src(v) { setImmediate(() => this.onload()); } } };
g.window = g; vm.createContext(g); vm.runInContext(fs.readFileSync(W + 'donnees/jeu.js', 'utf8'), g); vm.runInContext('const R = new Proxy({}, { get: () => undefined });', g); vm.runInContext(fs.readFileSync(W + 'jeu.js', 'utf8').replace(/R\.patiente\(dt\)/, 'false'), g);
const tic = () => new Promise(r => setImmediate(r));
(async () => {
  await new Promise(r => setTimeout(r, 200)); const E = g.EMILIE, l = q ? q.split(',') : g.DONNEES.cartes.map(c => c.id);
  for (const id of l) {
    const t = [], pertes = {}, morts = {}; let ok = 0, reste = [];
    for (let k = 0; k < +nb; k++) {
      E.va(id); while (E.etat.ecran === 'charge' || !E.C || E.C.id !== id) await tic(); let n = 0, c = E.P.coeurs, m = E.P.morts; E.P.dif = +dif; E.P.duo = process.env.DUO ? 1 : 0;
      while (n < 60 * 240 && E.C.id === id && E.etat.ecran !== 'charge' && E.etat.ecran !== 'fin') { E.pas(1 / 60); if (E.etat.ecran === 'jeu') { n++; if (process.env.TRACE && k === 0 && n < 60 * +process.env.TRACE && n % 15 === 0) console.log(n / 60, E.J.x | 0, E.J.z | 0, 'vz', E.J.vz | 0, E.J.sol ? 'sol' : 'air', 'c', E.P.coeurs, E.J.dort ? 'dort' : ''); } if (E.P.coeurs < c) { const e = E.ens.filter(e => !e.dodo).sort((a, b) => Math.abs(a.x - E.J.x) - Math.abs(b.x - E.J.x))[0], x = Math.round(E.J.x / 40) * 40 + (E.boss ? ' BOSS' : e && Math.abs(e.x - E.J.x) < 90 ? ' ' + e.g : E.J.z > 0 && E.J.vz === 0 ? ' trou' : ''); pertes[x] = (pertes[x] || 0) + 1; } c = E.P.coeurs; if (E.P.morts > m) { m = E.P.morts; const x = Math.round(E.J.x / 40) * 40; morts[x] = (morts[x] || 0) + 1; } if (n % 3000 === 0) await tic(); }
      if (n < 60 * 240) { ok++; t.push(Math.round(n / 60)); reste.push(c); } while (E.etat.ecran === 'charge') await tic();
    }
    console.log(id.padEnd(9), `fini ${ok}/${nb}`, 'temps', t.join(' '), '| pertes', Object.entries(pertes).filter(e => e[1] > 1).map(e => `${e[0]}:${e[1]}`).join(' '), '| morts', JSON.stringify(morts));
  }
  process.exit(0);
})().catch(e => { console.log('ERREUR', e.stack); process.exit(1); });


