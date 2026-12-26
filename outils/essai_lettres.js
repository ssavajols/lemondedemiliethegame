// Chaque lettre E-M-I-L-I-E est-elle attrapable avec la vraie physique ? Sans affichage. Usage : node essai_lettres.js [carte,...]
// A pied : pose sur la surface juste dessous puis saut. Glisse : lance 420 px avant, saut au bon moment. Vol : approche a la hauteur voulue.
const fs = require('fs'), vm = require('vm'), W = './Web/', rien = () => {};
const el = () => ({ getContext: () => new Proxy({}, { get: (o, k) => k === 'measureText' ? () => ({ width: 9 }) : rien, set: () => true }), style: {}, getBoundingClientRect: () => ({}), dataset: {} }), mem = {};
const g = { console: { log: rien, warn: rien }, setTimeout, clearTimeout, Promise, Math, performance, URLSearchParams, Uint8Array, atob, localStorage: { getItem: k => mem[k] ?? null, setItem: (k, v) => { mem[k] = String(v); } }, navigator: {}, location: { search: '' }, document: { getElementById: el, createElement: el, querySelectorAll: () => [] },
  addEventListener: rien, requestAnimationFrame: rien, devicePixelRatio: 1, innerWidth: 1280, innerHeight: 720, Audio: class { play() { return Promise.resolve(); } pause() {} }, Image: class { set src(v) { setImmediate(() => this.onload()); } } };
g.window = g; vm.createContext(g); const run = s => vm.runInContext(s, g);
run(fs.readFileSync(W + 'donnees/jeu.js', 'utf8')); run('const R = new Proxy({}, { get: () => undefined });'); run(fs.readFileSync(W + 'jeu.js', 'utf8').replace(/R\.patiente\(dt\)/, 'false'));
run('var HH = {}; lit = function () { for (const k in CLES) { T[k] = !!HH[k]; V[k] = T[k] && !avant[k]; avant[k] = T[k]; } };');
const tic = () => new Promise(r => setImmediate(r));
(async () => {
  await new Promise(r => setTimeout(r, 200)); const l = process.argv[2] ? process.argv[2].split(',') : g.DONNEES.cartes.map(c => c.id); let rate = 0; run('P.dif = 0');
  for (const id of l) {
    if (process.argv[2]) run('P.mot = 0');
    run(`va('${id}')`); while (run('etat.ecran') === 'charge' || run('C && C.id') !== id) await tic();
    run('cine = null; etat.ecran = "jeu"; ens = []; C.boss = null; C.cines = []; C.fin = null; P.max = P.coeurs = 9');
    for (const [x, z, k] of run(`JSON.parse(JSON.stringify(C.lettres))`)) {
      const mode = run('C.mode'); let pris = false, essais = mode === 'glisse' ? [120, 90, 150, 60, 180, 210] : [0];
      for (const av of essais) {
        run(`HH = {}; gel = 0; J.choc = J.dort = 0; J.invul = 99; J.vx = J.vz = 0; J.inv = false`);
        if (mode === 'glisse') run(`J.x = ${x - 380}; J.z = solA(J.x) + 2; cam.x = J.x + 60`);
        else if (mode === 'vol') run(`cam.x = ${x - 150}; J.x = ${x - 260}; J.z = 280`);
        else run(`J.x = ${x}; { const p = C.plats.filter(p => p[0] <= ${x} && p[1] >= ${x} && p[2] < ${z}).map(p => p[2]); J.z = Math.max(solA(${x}), ...p) + 2; } J.sol = false; cam.x = lim(J.x, 320, C.largeur - 320)`);
        for (let n = 0; n < 60 * 5 && !pris; n++) {
          if (mode === 'glisse') { const s = run('J.x') > x - av; run(`HH.saut = ${s}; HH.droite = true`); } else if (mode === 'vol') run(`HH.haut = J.z < ${z - 8}; HH.bas = J.z > ${z + 8}; HH.droite = J.x < ${x} - 5 && J.x < cam.x + 200`); else run(`HH.saut = ${n > 12 && n < 70}`);
          run('pas(1 / 60)'); pris = !!(run('P.mot') >> k & 1); if (mode === 'glisse' && run('J.x') > x + 80) break;
        }
        if (pris) break;
      }
      if (!pris) rate++; console.log(id.padEnd(9), 'ÉMILIE'[k], Math.round(x), Math.round(z), pris ? 'attrapee' : 'RATEE', run('J.x | 0'), run('J.z | 0'));
    }
    if (run('P.mot') === 63) console.log('   mot complet : vies', run('P.max'), 'niveaux finis', run('bits(P.finis)'), 'sauvegarde', mem.emilie_mot);
  }
  console.log(rate ? `${rate} lettre(s) ratee(s)` : 'toutes les lettres sont attrapables'); process.exit(0);
})().catch(e => { console.log('ERREUR', e.stack); process.exit(1); });
