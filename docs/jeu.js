'use strict';
// Le Monde d'Emilie, le jeu : moteur navigateur. Memes donnees que la version Unreal (donnees/jeu.json).
// Monde en pixels, x vers la droite, z vers le haut ; ecran de 640 x 360.
const L = 640, H = 360, Q = new URLSearchParams(location.search);
const ROBOT = Q.has('robot'), VITE = +(Q.get('vite') || 1);
const cv = document.getElementById('jeu'), cx = cv.getContext('2d');
let S = 2, D = null, son = null;
const VIDE = { n: 1, ips: 1 }, im = {}, etat = { ecran: 'charge', temps: 0 };
const ENCRE = '#180e1e', HAS = Object.prototype.hasOwnProperty;
const lim = (v, a, b) => v < a ? a : v > b ? b : v, mel = (a, b, k) => a + (b - a) * k, alea = (a, b) => a + Math.random() * (b - a);

// ------------------------------------------------------------------ fichiers
function image(n) {
  if (im[n]) return im[n].p;
  const i = new Image(), o = im[n] = { i, ok: false };
  o.p = new Promise(r => { i.onload = () => { o.ok = true; r(); }; i.onerror = () => { console.warn('image absente', n); r(); }; });
  i.src = 'donnees/' + n; return o.p;
}
const Son = {
  c: null, b: {}, mus: null, musNom: '', voix: null, vm: 10, ve: 10, fixe: false, // volumes de 0 a 10 : musique, effets et voix
  ouvre() {
    if (this.c) { this.c.resume(); return; }
    const A = window.AudioContext || window.webkitAudioContext; if (!A) return;
    this.c = new A(); const a = new Audio(); a.volume = .5; this.fixe = a.volume !== .5 && location.protocol.startsWith('http'); this.regle(); // iPhone : volume des balises impose, on passe par un gain
    const S64 = window.SONS || {}, lis = n => S64[n] ? Promise.resolve(Uint8Array.from(atob(S64[n]), c => c.charCodeAt(0)).buffer) : fetch(`donnees/sons/${n}.mp3`).then(r => r.arrayBuffer());
    for (const n of D.sons) lis(n).then(b => this.c.decodeAudioData(b)).then(b => { this.b[n] = b; }).catch(() => {});
  },
  joue(n, v = 1, t = 1) {
    if (R.hote) R.evt('s', n, v, t); if (R.predit && n !== 'saut') return;
    if (!this.c || !this.b[n] || muet) return;
    const s = this.c.createBufferSource(), g = this.c.createGain(); s.buffer = this.b[n]; s.playbackRate.value = t * alea(.96, 1.04); g.gain.value = v * .05 * this.ve; s.connect(g).connect(this.c.destination); s.start();
  },
  musique(n) {
    if (R.hote) R.evt('m', n);
    if (this.musNom === n) return; this.musNom = n; if (this.mus) this.mus.pause();
    if (!n) return; this.mus = new Audio(`donnees/musiques/${n}.mp3`); this.mus.loop = true; this.regle(); this.mus.play().catch(() => {});
  },
  dit(f) {
    this.tais(); if (!f) return; this.voix = new Audio(`donnees/voix/${f}.mp3`); this.regle(); this.voix.play().catch(() => {});
  },
  tais() { if (this.voix) { this.voix.pause(); this.voix = null; } this.regle(); },
  niveau(a, v) { if (!a) return; if (this.fixe && !a.g) { a.g = this.c.createGain(); this.c.createMediaElementSource(a).connect(a.g).connect(this.c.destination); } if (a.g) a.g.gain.value = v; else a.volume = v; },
  regle() { this.niveau(this.mus, muet ? 0 : (this.voix ? .012 : .034) * this.vm); this.niveau(this.voix, muet ? 0 : .1 * this.ve); },
  change(k, h) { if (muet) muet = false; else this[k] = h ? lim(this[k] + h, 0, 10) : (this[k] + 1) % 11; this.regle(); try { localStorage.setItem('emilie_vol', `${this.vm},${this.ve}`); } catch (e) { /* prive */ } },
};
let muet = ROBOT;
try { const v = (localStorage.getItem('emilie_vol') || '').split(',').map(Number); if (v.length === 2 && v.every(x => x >= 0 && x <= 10)) [Son.vm, Son.ve] = v; } catch (e) { /* prive */ }

// ------------------------------------------------------------------ commandes : clavier, manette, tactile
let T = {}, V = {}, avant = {};             // etat, appui a cette image ; ceux du joueur en cours
const TACT = 'ontouchstart' in window;
const CLES = {
  gauche: ['ArrowLeft', 'KeyA', 'KeyQ'], droite: ['ArrowRight', 'KeyD'], haut: ['ArrowUp', 'KeyW', 'KeyZ'], bas: ['ArrowDown', 'KeyS'],
  saut: ['Space', 'KeyK'], tir: ['KeyX', 'KeyJ', 'ControlLeft', 'ControlRight', 'KeyF'], ok: ['Enter', 'Space'], pause: ['Escape', 'KeyP'],
  bloc: ['KeyR', 'KeyL'], // toujours en dernier : l'ordre des touches est celui du reseau
};
// a deux sur un seul clavier : lettres et espace pour l'un, fleches pour l'autre
const CL1 = { gauche: ['KeyA'], droite: ['KeyD'], haut: ['KeyW'], bas: ['KeyS'], saut: ['Space'], tir: ['KeyF', 'KeyG'], pause: ['Escape', 'KeyP'], bloc: ['KeyR'] };
const CL2 = { gauche: ['ArrowLeft'], droite: ['ArrowRight'], haut: ['ArrowUp'], bas: ['ArrowDown'], saut: ['ShiftRight', 'Numpad0'], tir: ['Enter', 'ControlRight', 'NumpadDecimal'], bloc: ['KeyL', 'Numpad1'] };
const touches = new Set(), breves = new Set(), doigts = {}; // breves : appuis plus courts qu'une image
addEventListener('keydown', e => {
  if (R.saisie) return;
  if (['Space', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight'].includes(e.code)) e.preventDefault();
  if (e.code === 'KeyM' && !e.repeat) { muet = !muet; Son.regle(); }
  touches.add(e.code); if (!e.repeat) breves.add(e.code); premier();
});
addEventListener('keyup', e => touches.delete(e.code)); addEventListener('blur', () => { touches.clear(); breves.clear(); });
const rang = e => { const b = cv.getBoundingClientRect(), y = (e.clientY - b.top) / b.height * H, x = (e.clientX - b.left) / b.width * L, z = etat.zones; if (!z || !(etat.ecran === 'titre' || etat.pause) || Math.abs(x - z.x) > 150) return -1; const i = Math.floor((y - z.y) / z.p); return i >= 0 && i < z.n ? i : -1; };
addEventListener('pointermove', e => { const i = D ? rang(e) : -1; if (i >= 0) etat.sel = i; });
addEventListener('pointerdown', e => { premier(); if (R.saisie) return; if (!D) return; const i = rang(e); if (i >= 0) { etat.sel = i; etat.clic = 1; } else if (['bravo', 'fin'].includes(etat.ecran)) breves.add('Enter'); });
function premier() { if (D) Son.ouvre(); }
// mobile : un joystick apparait sous le pouce gauche, les boutons sont a droite
const manche = { id: null, x: 0, y: 0, bloc: false };
function tactile() {
  const z = document.getElementById('tactile'); if (!TACT) return; document.body.classList.add('tactile'); z.hidden = false; const base = document.getElementById('base'), bille = document.getElementById('bille'); let plein = false;
  const suit = e => {
    if (e.target.closest && e.target.closest('#menu, #tourne, #ligne, #plein')) { premier(); return; }
    if (R.saisie) return;
    if (e.cancelable) e.preventDefault(); premier(); for (const k in doigts) delete doigts[k];
    if (!plein && !MOB.refus && e.type === 'touchend') { plein = true; const d = document.documentElement; if (d.requestFullscreen) d.requestFullscreen().then(() => screen.orientation.lock('landscape')).catch(() => {}); }
    const jeu = etat.ecran === 'jeu' && !etat.pause; let tenu = false;
    if (e.type === 'touchstart') for (const p of e.changedTouches) if (jeu && manche.id === null && p.clientX < innerWidth * .46 && p.clientY > innerHeight * .2) { manche.id = p.identifier; manche.x = p.clientX; manche.y = p.clientY; }
    if (!jeu) manche.bloc = false; if (e.type === 'touchstart') for (const p of e.changedTouches) { const b = document.elementFromPoint(p.clientX, p.clientY); if (b && b.closest && b.closest('#bbloc')) manche.bloc = !manche.bloc; } // un appui bloque, un autre libere
    for (const p of e.touches) {
      if (p.identifier === manche.id) {
        tenu = true; const R = Math.min(innerWidth, innerHeight) * .13; let x = p.clientX - manche.x, y = p.clientY - manche.y; const d = Math.hypot(x, y);
        if (d > R * 1.5) { manche.x += x * (1 - R * 1.5 / d); manche.y += y * (1 - R * 1.5 / d); x = p.clientX - manche.x; y = p.clientY - manche.y; } // le socle suit un pouce qui derive
        if (d > R * .3) { const g = Math.atan2(-y, x) * 180 / Math.PI, h = Math.abs(g); if (h < 68) doigts.droite = 1; if (h > 112) doigts.gauche = 1; if (g > 26 && g < 154) doigts.haut = 1; if (g < -34 && g > -146) doigts.bas = 1; }
        const q = Math.min(1, R / Math.max(1, d)); base.style.transform = `translate(${manche.x}px,${manche.y}px)`; bille.style.transform = `translate(${x * q}px,${y * q}px)`; continue;
      }
      const b = document.elementFromPoint(p.clientX, p.clientY), k = b && b.closest && b.closest('[data-t]'); if (k) { if (k.id !== 'bbloc') doigts[k.dataset.t] = 1; } else if (etat.ecran === 'cine') doigts.ok = 1;
    }
    if (manche.bloc) doigts.bloc = 1; if (!tenu) manche.id = null; base.classList.toggle('actif', tenu); z.querySelectorAll('[data-t]').forEach(b => b.classList.toggle('actif', !!doigts[b.dataset.t]));
  };
  for (const n of ['touchstart', 'touchmove', 'touchend', 'touchcancel']) addEventListener(n, suit, { passive: false });
}
function lit() {
  if (R.hote) R.lit();
  const pads = (navigator.getGamepads ? [...navigator.getGamepads()] : []).filter(p => p && p.connected);
  const M = pads.map(g => { const b = i => !!(g.buttons[i] && g.buttons[i].pressed), ax = i => g.axes[i] || 0; return { gauche: b(14) || ax(0) < -.4, droite: b(15) || ax(0) > .4, haut: b(12) || ax(1) < -.5, bas: b(13) || ax(1) > .5, saut: b(0) || b(1), tir: b(2) || b(3) || b(7), ok: b(0) || b(9), pause: b(9), bloc: b(4) || b(5) || b(6) }; });
  if (Son.c && M.some(m => Object.values(m).some(Boolean))) Son.c.resume();
  const lis = (cles, ms, d) => k => (cles[k] || []).some(c => touches.has(c) || breves.has(c)) || ms.some(m => m[k]) || !!(d && doigts[k]);
  let un = lis(CLES, M, true), deux = () => false; const n = TACT && M.length < 2 ? 0 : 1; // ecran tactile : la premiere manette est au joueur 2
  if (R.hote && K) deux = k => R.loin(k); else if (K && !R.client && etat.ecran === 'jeu' && !etat.pause) [un, deux] = [lis(CL1, M.slice(0, n), true), lis(CL2, M.slice(n))];
  if (R.hote && etat.ecran === 'cine') { const u = un; un = k => u(k) || (k === 'ok' || k === 'saut' || k === 'tir') && R.loin(k); }
  for (const k in CLES) { T[k] = un(k); if (K) K.T[k] = deux(k); }
  breves.clear(); if (ROBOT) { robot(); if (K && !R.hote) { echange(); robot(); echange(); } }
  for (const k in CLES) { V[k] = T[k] && !avant[k]; avant[k] = T[k]; if (K) { K.V[k] = K.T[k] && !K.avant[k]; K.avant[k] = K.T[k]; } }
  if (K && K.V.pause) V.pause = true;
}

// ------------------------------------------------------------------ deux joueurs
// Toutes les regles parlent du joueur en cours (J, T, V, P.coeurs). K garde l'autre ; echange() passe de l'un a l'autre.
let K = null, moi = 0, repTab;
function echange() {
  [J, K.J] = [K.J, J]; [T, K.T] = [K.T, T]; [V, K.V] = [K.V, V]; [avant, K.avant] = [K.avant, avant]; [P.coeurs, K.coeurs] = [K.coeurs, P.coeurs]; [RB, K.RB] = [K.RB, RB]; moi = 1 - moi;
}
function chacunV(f) { f(); if (K) { echange(); f(); echange(); } }
function chacun(f) { f(); if (K && etat.ecran === 'jeu') { echange(); f(); echange(); } }
function quelquun(f) { if (f()) return true; if (!K) return false; echange(); const v = f(); echange(); return v; }
const visAutre = (x, z) => !!K && !K.J.dort && (!!J.dort || Math.hypot(K.J.x - x, K.J.z - z) < Math.hypot(J.x - x, J.z - z)); // l'adversaire vise le plus proche
const tete = () => !K || K.J.dort ? J : J.dort ? K.J : (C.vertical ? K.J.z > J.z + 6 : K.J.x > J.x + 6) ? K.J : J; // celui que la camera suit
const petit = () => moi === 1 && C.duo === 'boulon';
function rejoint() {
  const a = K.J; J.x = a.x; J.z = a.z + (C.mode === 'vol' ? -34 : 6); J.vx = a.vx; J.vz = C.mode === 'vol' ? 0 : 160; J.inv = a.inv; J.sol = false; J.dort = 0; J.invul = 2; eclat(J.x, J.z + 30, 12, ['#fff', '#bfe6ff', '#7fe6d8']); Son.joue('rebond', .5, 1.4);
}
const ensemble = () => !!K && !J.dort && !K.J.dort;
let perdu = 0;
function attend(xa) { // celui qui est devant ne peut pas semer l'autre : au sol il s'arrete, en l'air il a de quoi finir son saut
  if (!ensemble() || boss || J.porte) return; const o = K.J, d = J.x - o.x, m = (C.mode === 'glisse' ? 300 : 460) + (J.sol ? 0 : 130), av = Math.abs(xa - o.x);
  if (Math.abs(d) > m && Math.abs(d) > av) { J.x = av > m ? xa : o.x + Math.sign(d) * m; J.vx = C.mode === 'glisse' ? Math.min(J.vx, o.vx) : 0; o.appel = .5; }
  if (C.vertical && J.z - o.z > 230 && J.vz > 0) { J.vz = 0; o.appel = .5; }
}
function suiveur(dt) { // secours : si l'un est vraiment tombe hors de l'image, il retrouve l'autre
  if (C.mode === 'vol') return; if (boss) { chacun(() => { J.x = lim(J.x, cam.x - 306, cam.x + 306); }); return; }
  perdu = ensemble() && (Math.abs(J.x - K.J.x) > 700 || Math.abs(J.z - K.J.z) > 330) ? perdu + dt : 0; if (perdu < 1.2) return; perdu = 0;
  chacun(() => { if (J !== tete()) rejoint(); });
}

// ------------------------------------------------------------------ partie
const P = { etoiles: 0, coeurs: 5, max: 5, morts: 0, dif: 0, duo: 0, mot: 0, finis: 0, base: 0, nt: 0, tps: 0, motT: 0 }; // dif 0 facile : 5 coeurs, reprise sur place ; 1 normal : 3 coeurs, une mort ramene au debut du niveau
const debutNiveau = id => { let i = D.cartes.findIndex(c => c.id === id); while (i > 0 && !/^NIVEAU/.test(D.cartes[i].titre)) i--; return D.cartes[i].id; };
// lettres E-M-I-L-I-E : P.mot = lettres du niveau en cours, P.finis = niveaux dont le mot est complet (une vie de plus chacun), base et nt : etoiles au debut du niveau et a trouver
const bits = n => { let k = 0; for (; n; n &= n - 1) k++; return k; }, vies = () => (P.dif ? 3 : 5) + bits(P.finis), rangNiv = () => NIV().findIndex(c => c.id === debutNiveau(C.id));
function garde() { try { localStorage.setItem('emilie_mot', `${P.finis},${P.mot}`); } catch (e) { /* prive */ } }
function refait() { P.etoiles = P.base; va(debutNiveau(C.id)); }
function prendLettre(k) {
  P.mot |= 1 << k; Son.joue('etoile', 1, .8 + k * .12);
  if (P.mot === 63) { const n = 1 << rangNiv(); if (P.finis & n) P.coeurs = P.max; else { P.finis |= n; P.max++; P.coeurs++; if (K) K.coeurs++; } P.motT = 3; Son.joue('bravo', .8); note('mot complet, vies ' + P.max); } garde();
}
function finNiveau(t, vers) { bravo = { t, vers, s: NIV()[rangNiv()].sous, ne: P.etoiles - P.base, nt: P.nt, mot: P.mot, tps: Math.round(P.tps), v: P.max }; etat.ecran = 'bravo'; etat.t = 0; Son.joue('bravo'); }
let C = null, J = null, cam = { x: 320, z: 180 }, ens = [], tirs = [], balles = [], fx = [], amb = [], prises = [], boss = null, gel = 0, secousse = 0, titre = 0, reprise = null, cinesVues = new Set(), piste = [], fondu = 1, suite = null, bravo = null, t0 = 0;
const JOURNAL = [];
const note = s => { JOURNAL.push(`${etat.temps.toFixed(1)} ${s}`); if (ROBOT) console.log(s); };

function fichiersCarte(c) {
  const f = c.tableaux.filter(t => !c.vertical || t.z === 0 || !c.relief).map(t => `decors/${t.nom}.${c.relief ? 'webp' : 'png'}`); for (const k in c.couches || {}) c.couches[k].forEach((v, i) => v && f.push(`decors/${k}_${c.id}_${i}.webp`)); for (const t of c.tableaux) if ((D.loins || []).includes(t.nom)) f.push(`decors/loin_${t.nom}.png`); if (c.ciel && !c.couches) f.push(`decors/${c.ciel}.png`); if (c.montant) f.push(`sprites/${c.montant}_a.png`, `sprites/${c.montant}_b.png`);
  const g = new Set(c.ennemis.map(e => G[e[0]].a)); if (c.nacelle) { g.add(c.nacelle); } if (c.boss) [BO[c.boss.genre].r, BO[c.boss.genre].a, ...{ dino: ['onde'], klaxon: ['anneau'], artichaut: ['feuille', 'petitpois'], biff: [], grincheux: ['chaussebal', 'glacon', 'cloche'] }[c.boss.genre]].forEach(x => g.add(x));
  if (P.duo) { const q = c.duo; (c.duov ? [c.duov, c.persoduo || ''] : GESTES.map(x => nomP(q, x)).filter(x => D.anims[x])).forEach(x => x && g.add(x)); }
  c.ennemis.forEach(e => G[e[0]].b && g.add(G[e[0]].b)); if (c.poursuite) g.add(c.poursuite);
  ['lettre', 'lettre_vide', 'gde_etoile', 'gde_vide', 'repos'].forEach(x => g.add(x)); f.push('bilan.png'); if (P.duo) g.add(c.duo === 'boulon' ? 'boulon_marche' : 'val_repos');
  if (c.geant) g.add(c.geant); if (c.compagnon) (c.compagnon === 'boulon' ? ['boulon_marche'] : c.compagnon === true ? ['val_course', 'val_repos'] : [c.compagnon + '_course', c.compagnon + '_repos']).forEach(x => g.add(x)); c.objets.forEach(o => g.add(o[0]));
  (c.mode === 'vol' || c.mode === 'glisse' && D.anims[c.perso] ? [c.perso] : c.perso !== 'emilie' ? GESTES.map(x => c.perso + '_' + x).filter(x => D.anims[x]) : GESTES).forEach(x => g.add(x));
  for (const n of g) if (D.anims[n]) f.push(`sprites/${n}.png`); return f;
}
const GESTES = ['repos', 'course', 'saut', 'lancer', 'touchee', 'reception'];
const nomP = (q, x) => q === 'boulon' && x === 'course' ? 'boulon_marche' : `${q}_${x}`;
function poseCarte(c) {
  C = c; C.zmax = c.hr || Math.max(...c.tableaux.map(t => t.z + 555)); C.sols = c.tableaux.flatMap(t => t.sol.slice(1).map((b, i) => [...t.sol[i], ...b])).filter(s => s[2] - s[0] > 0 && Math.abs(s[3] - s[1]) < 2 * (s[2] - s[0]) && !(s[1] === s[3] && c.tableaux.some(t => t.z === s[1] && t.sol.some(p => p[0] === s[0] && p[1] === s[1]))));
  C.plats = c.tableaux.flatMap(t => t.plats);
}
async function ouvreCarte(id) {
  const c = D.cartes.find(x => x.id === id); etat.ecran = 'charge'; Son.musique(c.musique); note('carte ' + id);
  const f = fichiersCarte(c); let n = 0; etat.part = 0; await Promise.all(f.map(x => image(x).then(() => { etat.part = ++n / f.length; })));
  for (const [, s] of c.cines) D.suites[s].forEach(p => image(`cine/${p.id}.jpg`));
  poseCarte(c); if (/^NIVEAU/.test(c.titre)) { P.mot = 0; P.base = P.etoiles; P.nt = 0; P.tps = 0; } P.nt += c.etoiles.length; P.motT = 0; garde(); P.max = vies(); P.coeurs = P.max; cinesVues = new Set(); boss = null; tirs = []; balles = []; fx = []; piste = []; titre = 3; gel = 0;
  J = { x: c.debut[0], z: c.debut[1] + 4, vx: 0, vz: 0, sens: 1, sol: false, invul: 0, froid: 0, lance: 0, choc: 0, t: 0, appui: 0, tampon: 0, phase: 0, triple: 0 };
  repTab = undefined; RB = { t: 0, x: 0, bloc: 0 }; K = null; moi = 0;
  J.z = Math.max(J.z, solA(J.x) + (c.mode === 'vol' ? 0 : 1)); reprise = [J.x, J.z]; t0 = etat.temps;
  if (P.duo) { const x = Math.max(16, J.x - 34); K = { J: { ...J, x, z: C.mode === 'vol' ? J.z - 50 : Math.max(J.z, solA(x) + 1) }, T: {}, V: {}, avant: {}, coeurs: P.max, RB: { t: 0, x: 0, bloc: 0 } }; }
  ens = c.ennemis.map(e => ennemi(...e)); prises = c.etoiles.map(e => ({ g: 'etoile', x: e[0], z: e[1], t: alea(0, 1) })).concat(c.coeurs.map(e => ({ g: 'coeur', x: e[0], z: e[1], t: 0 })), (c.caisses || []).map(e => ({ g: 'cube', x: e[0], z: e[1], t: 0 })), (c.lettres || []).filter(e => !(P.mot >> e[2] & 1)).map(e => ({ g: 'lettre', x: e[0], z: e[1], t: 0, k: e[2] })));
  cam.x = lim(J.x + 60, 320, c.largeur - 320); cam.z = camZ(); amb = Array.from({ length: 46 }, () => ({ x: alea(0, L), y: alea(0, H), v: alea(.4, 1), t: alea(0, 9) }));
  fondu = 1; etat.ecran = 'jeu'; if (c.intro) joueSuite(c.intro);
}
const hP = (p, x) => p[2] + (p[3] - p[2]) * lim((x - p[0]) / (p[1] - p[0]), 0, 1); // hauteur d'une plateforme, en pente ou plate
function solA(x) { let m = -999; for (const s of C.sols) if (x >= s[0] && x <= s[2]) m = Math.max(m, s[1] + (s[3] - s[1]) * (x - s[0]) / (s[2] - s[0])); return m; }
const plafA = x => (C.tableaux.find(k => x >= k.x && x < k.x + 832) || C.tableaux[0]).plafond || 430;
function camZ() { // a deux, la camera se place entre les joueurs
  if (!ensemble()) return camZde(tete()); return (camZde(J) + camZde(K.J)) / 2 - (C.vertical ? Math.min(54, Math.abs(J.z - K.J.z) * .25) : 0);
}
function camZde(J) {
  if (J.inv) return lim(J.z - 82, 180, 375);
  if (C.mode === 'vol') return 278; if (C.vertical) return lim(J.z + 90, 180, C.zmax - 180);
  const t = C.tableaux.find(k => J.x >= k.x && J.x < k.x + 832) || C.tableaux[0]; return C.mode === 'glisse' ? lim(J.z + 55, t.z + 180, C.zmax - 180) : lim(J.z + 82, 180, Math.max(375, C.zmax - 180));
}
function va(id) {
  if (id === 'generique') { etat.ecran = 'fin'; etat.t = 0; Son.musique('douce'); note('FIN DU JEU etoiles ' + P.etoiles); return; }
  try { localStorage.setItem('emilie_carte', id); } catch (e) { /* prive */ } ouvreCarte(id);
}

// ------------------------------------------------------------------ cinematiques
let cine = null;
function joueSuite(nom, apres) { note('cine ' + nom); cine = { nom, l: D.suites[nom], i: -1, t: 0, apres }; etat.ecran = 'cine'; planSuivant(); }
function planSuivant() {
  Son.tais(); cine.i++; cine.t = 0;
  if (cine.i >= cine.l.length) { const a = cine.apres; cine = null; etat.ecran = 'jeu'; if (a) a(); return; }
  for (let k = 0; k < 3; k++) if (cine.l[cine.i + k]) image(`cine/${cine.l[cine.i + k].id}.jpg`); Son.dit(cine.l[cine.i].voix);
}
function pasCine(dt) {
  const p = cine.l[cine.i]; cine.t += dt; cine.tenu = T.ok || T.saut ? (cine.tenu || 0) + dt : 0;
  if (cine.tenu > 1.1) { cine.i = cine.l.length; cine.tenu = 0; planSuivant(); return; }
  if ((V.ok || V.saut || V.tir) && cine.t > .25 || cine.t > (ROBOT ? .25 : p.dur)) planSuivant();
}

// ------------------------------------------------------------------ effets
function eclat(x, z, n = 6, c = ['#fff6c8', '#ffd032', '#ff9a28']) { if (R.hote) R.evt('e', x | 0, z | 0, n, c); for (let i = 0; i < n; i++) { const a = alea(0, 6.28), v = alea(40, 170); fx.push({ g: 'p', x, z, vx: Math.cos(a) * v, vz: Math.sin(a) * v + 40, t: 0, d: alea(.2, .5), c: c[i % c.length], r: alea(1, 3) | 0 }); } }
function poussiere(x, z, n = 3) { if (R.hote) R.evt('p', x | 0, z | 0, n); for (let i = 0; i < n; i++) fx.push({ g: 'f', x: x + alea(-8, 8), z: z + alea(0, 5), vx: alea(-26, 26), vz: alea(8, 34), t: 0, d: alea(.25, .5), r: alea(2, 5) }); }
function eventail() { if (J.triple > 0) { const t = tirs[tirs.length - 1]; for (const k of [-.18, .18]) tirs.push({ ...t, vx: t.vx * Math.cos(k) - t.vz * Math.sin(k), vz: t.vx * Math.sin(k) + t.vz * Math.cos(k) }); J.triple = Math.max(0, J.triple - J.froid); } } // le tir triple ne s'use qu'en tirant
function dodo(x, z) { if (R.hote) R.evt('d', x | 0, z | 0); for (let i = 0; i < 3; i++) fx.push({ g: 'z', x: x + i * 4, z: z + i * 6, vx: 9, vz: 26, t: -i * .28, d: 1.1, r: 7 + i * 2 }); }
function choc(dir, n = 1) {
  if (R.predit || J.invul > 0 || etat.ecran !== 'jeu' || J.dort) return; P.coeurs -= n; J.invul = 1.5; J.choc = .32; secousse = .25; gel = .05; Son.joue('aie'); if (TACT && navigator.vibrate) navigator.vibrate(60); eclat(J.x, J.z + 40, 5, ['#fff', '#ff8a9a']);
  if (C.mode === 'pied') { J.vx = dir * 210; J.vz = J.inv ? -250 : 250; J.sol = false; }
  if (P.coeurs <= 0) { P.morts++; note('repos au point de reprise x=' + (J.x | 0)); J.dort = 1.3; if (K && P.dif) { if (K.J.dort) K.J.dort = 1.3; else J.dort = 6; } dodo(J.x, J.z + 60); }
}

// ------------------------------------------------------------------ joueur
function pasJoueur(dt) {
  J.t += dt; J.invul = Math.max(0, J.invul - dt); J.froid -= dt; J.lance = Math.max(0, J.lance - dt); J.choc = Math.max(0, J.choc - dt); J.tampon -= dt; J.appui -= dt;
  if (J.dort) {
    if (K && Math.random() < dt * .7) dodo(J.x, J.z + 60); J.dort -= dt; if (J.dort <= 0 && K && !K.J.dort) { if (K.J.sol || C.mode !== 'pied') { P.coeurs = P.dif ? 2 : P.max; J.triple = 0; rejoint(); } else J.dort = .05; return; }
    if (J.dort <= 0 && P.dif) { J.dort = .001; P.morts++; note('retour au debut du niveau ' + debutNiveau(C.id)); refait(); return; } if (J.dort <= 0) { J.dort = 0; J.triple = 0; J.inv = false; P.coeurs = P.max; J.x = reprise[0]; J.z = reprise[1] + 4; J.vx = J.vz = 0; J.invul = 2; balles = []; if (C.mode === 'vol') J.z = 280, J.x = cam.x - 180; } return; }
  if (C.mode === 'vol') return pasVol(dt);
  const glisse = C.mode === 'glisse', gr = C.grav || 1, xa = J.x; let s = (T.droite ? 1 : 0) - (T.gauche ? 1 : 0); if (glisse) s = 1; const bloc = T.bloc && J.sol && !glisse; if (bloc && s) { J.sens = s; s = 0; } // L ou R : les pieds restent la, on vise
  if (J.choc > 0 && !glisse) s = 0; else { const v = glisse ? (T.droite ? 330 : T.gauche ? 235 : 285) * (C.rapide || 1) : 215; const a = (J.sol ? 1700 : 1300) * dt; J.vx += lim(s * v - J.vx, -a, a); }
  if (s) J.sens = s; if (V.saut) J.tampon = .12; if (J.sol) J.appui = .09;
  if (J.tampon > 0 && J.appui > 0) { J.vz = J.inv ? -592 : 592; J.sol = false; J.tampon = J.appui = 0; J.tenu = true; Son.joue('saut', .6); poussiere(J.x, J.z, 4); }
  const hv = J.inv ? -J.vz : J.vz; if (J.tenu && !T.saut && hv > 230 && !ROBOT) { J.vz = J.inv ? -230 : 230; J.tenu = false; } if (hv <= 0) J.tenu = false;
  // horizontal : une marche trop haute arrete
  let nx = J.x + J.vx * dt; const d = Math.sign(J.vx); if (d && !J.inv && solA(nx + d * 11) > J.z + 13) { nx = J.x; J.vx = 0; J.mur = d; } else J.mur = 0;
  const g = boss && !boss.fini ? C.boss.arene + 40 : 12; J.x = lim(nx, g, C.largeur - 12); attend(xa); J.porte = 0; J.appel = Math.max(0, (J.appel || 0) - dt);
  // vertical
  for (const [bx, sb] of C.bascules || []) if ((xa < bx) !== (J.x < bx)) { const v = (J.x >= bx) === (sb > 0); if (v !== !!J.inv) { J.inv = v; J.sol = false; J.vz = v ? 260 : -200; Son.joue('siffle', .7); eclat(J.x, J.z + (v ? 40 : -40), 10); } }
  const z0 = J.z; J.vz -= (J.inv ? -1519 : 1519) * gr * dt; J.vz = lim(J.vz, -720 * Math.sqrt(gr), J.inv ? 720 : 2000); J.z += J.vz * dt; let sol = solA(J.x), pose = false; const chute = J.vz;
  if (J.inv) { const pl = plafA(J.x); if (J.z >= pl) { if (!J.sol && chute > 330) { poussiere(J.x, pl, 5); Son.joue('pas', .5); } J.z = pl; J.vz = 0; pose = true; } }
  else if (J.vz <= 0) {
    for (const p of C.plats) { const pente = p[2] !== p[3], m = pente ? 0 : 7, h = hP(p, J.x), tol = pente && J.sol ? 2 + Math.abs(J.vx) * dt * 1.6 : 0; if (J.x >= p[0] - m && J.x <= p[1] + m && z0 >= h - 1.5 - (pente ? tol : 13) && J.z <= h + tol && !(T.bas && V.saut)) sol = Math.max(sol, h); }
    for (const t of trains()) if (J.x > t.x - 66 && J.x < t.x + 66 && z0 >= t.z + 36 && J.z <= t.z + 41 + (J.sol ? 4 : 0)) { sol = Math.max(sol, t.z + 41); J.x += t.vx * dt; J.porte = 1; }
    if (J.z <= sol || (J.sol && J.z - sol < 9 + Math.abs(J.vx) * dt)) { if (!J.sol && chute < -330) { poussiere(J.x, sol, 5); Son.joue('pas', .5); } J.z = sol; J.vz = 0; pose = true; }
  } else if (J.z < sol) J.z = sol;
  J.sol = pose; for (const t of C.tambours) if (Math.abs(J.x - t[0]) < 36 && J.z > t[1] + 4 && J.z < t[1] + 38 && J.vz <= 0) { J.z = t[1] + 38; J.vz = 930; J.sol = false; Son.joue('rebond'); eclat(t[0], t[1] + 34, 6); }
  if (J.sol && Math.abs(J.vx) > 90) { J.phase += dt; if (J.phase > .24) { J.phase = 0; poussiere(J.x - J.sens * 10, J.z, 1); } }
  // lancer d'etoiles, tout droit ou vers le haut
  if (R.predit) return; if (T.tir && J.froid <= 0) {
    const hb = petit() ? 24 : 43, cote = T.gauche || T.droite || C.mode === 'glisse', vise = T.haut ? (cote ? .785 : 1.571) : T.bas && (!J.sol || T.bloc && cote) ? -.785 : 0, c = Math.cos(vise), s = Math.sin(vise), inv = J.inv ? -1 : 1; // haut + cote : diagonale ; haut : vertical ; bas en l'air : diagonale vers le sol
    J.froid = .22; J.lance = .26; J.vise = vise; tirs.push({ x: J.x + J.sens * 24 * c, z: J.z + inv * (hb + 30 * s), vx: c * 460 * J.sens + J.vx * .3 * c, vz: s * 460 * inv, t: 0, d: .95 }); eventail(); Son.joue('tir', .5);
    eclat(J.x + J.sens * 26 * c, J.z + inv * (hb + 1 + 30 * s), 2);
  }
  // point de reprise a l'entree de chaque tableau, chute dans un trou
  const i = C.vertical ? Math.floor(J.z / 555) : Math.floor((J.x - 30) / 832); if (J.sol && !J.inv && (repTab === undefined || i > repTab) && !boss && (C.vertical || [-80, -40, 40, 80].every(d => Math.abs(solA(J.x + d) - J.z) < 60))) { // jamais au bord d'un trou
    repTab = i; reprise = [J.x, J.z]; }
  if (K && J.sol && !J.inv && !J.porte && [-26, 26].every(d => Math.abs(solA(J.x + d) - J.z) < 40 || platA(J.x + d, J.z))) J.sur = [J.x, J.z]; // a deux, on repart de son dernier appui sur
  if (J.z < (C.mode === 'glisse' ? -50 : -40)) { const p = K && J.sur || reprise; J.inv = false; J.x = p[0]; J.z = p[1] + 30; J.vx = J.vz = 0; J.invul = 0; choc(1); J.vx = 0; J.vz = 0; }
}
function pasVol(dt) {
  if (cam.x < C.largeur - 320) { if (!moi) cam.x += C.vitesse * dt; J.x += C.vitesse * dt; }
  const sx = (T.droite ? 1 : 0) - (T.gauche ? 1 : 0), sz = (T.haut ? 1 : 0) - (T.bas ? 1 : 0), k = 1 - Math.pow(.001, dt); J.vx = mel(J.vx, sx * 190, k); J.vz = mel(J.vz, sz * 175, k);
  J.x = lim(J.x + J.vx * dt, cam.x - 280, cam.x + (cam.x >= C.largeur - 321 ? 330 : 230)); J.z = lim(J.z + J.vz * dt, cam.z - 150, cam.z + 118); J.sens = 1;
  if (T.tir && J.froid <= 0) { J.froid = .17; J.lance = .2; tirs.push({ x: J.x + 46, z: J.z + 8, vx: 470, vz: 0, t: 0, d: 1.1, b: C.perso === 'grillon' }); eventail(); Son.joue(C.perso === 'grillon' ? 'bulle' : 'tir', .45); }
  if (C.perso === 'grillon' && Math.random() < dt * 9) fx.push({ g: 'b', x: J.x - 48, z: J.z + alea(-6, 6), vx: -50, vz: alea(20, 50), t: 0, d: 1, r: alea(1, 4) });
}
const trains = () => C.trains.map(t => { const w = etat.temps * .9 + (t[4] || 0), a = t[2] === undefined ? 148 : t[2], b = t[3] || 0; return { x: t[0] + Math.sin(w) * a, z: t[1] + Math.sin(w) * b, vx: Math.cos(w) * a * .9, t }; });
// boite du joueur : centre et demi-tailles
const boite = () => C.mode === 'vol' ? [J.x + 4, J.z, 30, 22] : petit() ? [J.x, J.z + (J.inv ? -22 : 22), 11, 20] : [J.x, J.z + (J.inv ? -36 : 36), 11, 34];
const touche = (x, z, l, h) => { const b = boite(); return Math.abs(x - b[0]) < l + b[2] && Math.abs(z - b[1]) < h + b[3]; };

// ------------------------------------------------------------------ ennemis
const G = { // vie, demi-largeur, hauteur, anim
  soldat: { v: 2, l: 13, h: 70, a: 'soldat', f: 1 }, ours: { v: 4, l: 22, h: 72, a: 'ours_quilles', f: -1 }, voiture: { v: 1, l: 26, h: 36, a: 'voiture', f: -1 }, lapin: { v: 3, l: 18, h: 72, a: 'lapin_chante', f: -1 },
  crabe: { v: 1, l: 20, h: 32, a: 'crabe', f: 0 }, mouette: { v: 1, l: 22, h: 34, a: 'mouette', f: -1, vole: 1 }, baril: { v: 2, l: 18, h: 36, a: 'baril', f: 0 }, ecaille: { v: 99, l: 9, h: 24, a: 'ecaille', f: 0, fixe: 1 },
  avion: { v: 2, l: 28, h: 40, a: 'avion', f: -1, vole: 1 }, ballon: { v: 4, l: 24, h: 74, a: 'ballon', f: 0, vole: 1 }, meduse: { v: 2, l: 20, h: 46, a: 'meduse', f: 0, vole: 1 }, poisson: { v: 2, l: 20, h: 38, a: 'poisson', f: -1, vole: 1 },
  // niveaux 3 a 5 ; c : se comporte comme, b : ce qu'il lance
  brocoloup: { v: 1, l: 20, h: 38, a: 'brocoloup', f: -1, c: 'crabe' }, brocohaut: { v: 1, l: 20, h: 38, a: 'brocoloup', f: -1, c: 'haut', vole: 1 }, pois: { v: 3, l: 17, h: 58, a: 'pois', f: -1, c: 'ours', b: 'petitpois' }, carotte: { v: 2, l: 16, h: 52, a: 'carotte', f: 0, c: 'saute' },
  poule: { v: 1, l: 18, h: 34, a: 'poule', f: -1, c: 'crabe' }, pigeon: { v: 1, l: 20, h: 32, a: 'pigeon', f: -1, c: 'mouette', vole: 1 }, velo: { v: 2, l: 30, h: 44, a: 'velo', f: -1, c: 'voiture' }, foin: { v: 2, l: 18, h: 36, a: 'foin', f: 0, c: 'baril' },
  chat: { v: 1, l: 20, h: 34, a: 'chat', f: -1, c: 'crabe' }, cageot: { v: 99, l: 16, h: 22, a: 'cageot', f: 0, c: 'ecaille', fixe: 1 }, souche: { v: 99, l: 14, h: 22, a: 'souche', f: 0, c: 'ecaille', fixe: 1 },
  canard: { v: 1, l: 19, h: 36, a: 'canard', f: -1, c: 'soldat' }, bonhomme: { v: 4, l: 20, h: 60, a: 'bonhomme', f: -1, c: 'ours', b: 'neige' }, chaussette: { v: 2, l: 16, h: 46, a: 'chaussette', f: -1, c: 'saute' }, glacon: { v: 2, l: 10, h: 52, a: 'glacon', f: 0, c: 'tombe', vole: 1 },
};
function ennemi(g, x, z) { const k = G[g]; return { g, k, x, z, x0: x, z0: z, v: k.v, sens: -1, t: alea(0, 2), at: alea(.6, 1.6), eclair: 0, vz: 0, vx: 0 }; }
function blesse(e, n, dir) {
  e.v -= n; e.eclair = .1; if (e.k && e.k.fixe) { Son.joue('touche', .3); return; }
  if (e.v > 0) { Son.joue('touche', .5); if (!e.k.vole) e.x += dir * 2; return; }
  e.dodo = .001; e.vz = 210; e.vx = dir * 60; Son.joue('pouf', .7); gel = Math.max(gel, .035); eclat(e.x, e.z + e.k.h / 2, 9); poussiere(e.x, e.z + e.k.h / 2, 6); dodo(e.x, e.z + 40); P.score = (P.score || 0) + 1;
}
function pasEnnemi(e, dt) {
  const a = visAutre(e.x, e.z); if (a) echange(); const v = pasE(e, dt); if (a) echange(); if (v && K && e.vu) chacun(() => { if (!e.dodo) contactE(e); }); return v;
}
function pasE(e, dt) {
  e.vu = 0;
  e.t += dt; e.eclair -= dt; const k = e.k, b = k.c || e.g, dx = J.x - e.x, pres = Math.abs(dx);
  if (e.dodo) { e.dodo += dt; e.vz -= 700 * dt; e.x += e.vx * dt; e.z += e.vz * dt; const s = solA(e.x); if (!k.vole && e.z < s) { e.z = s; e.vz = 0; e.vx = 0; } return e.dodo < 1.5; }
  if (C.mode === 'vol' ? e.x > cam.x + 350 : Math.abs(e.x - cam.x) > 430 || Math.abs(e.z - cam.z) > 330) return true;
  if (C.mode === 'vol' && e.x < cam.x - 400) return false;
  if (b === 'soldat' || b === 'crabe') { const p = b === 'crabe' ? 62 : 80, v = b === 'crabe' ? 74 : 46; if (Math.abs(e.x - e.x0) > p) e.sens = e.x > e.x0 ? -1 : 1; const nx = e.x + e.sens * v * dt; if (Math.abs(solA(nx + e.sens * 12) - solSous(e)) > 14 && !surPlat(e)) e.sens *= -1; else if (surPlat(e) && !platA(nx + e.sens * 10, e.z)) e.sens *= -1; else e.x = nx; e.z = solSous(e); }
  else if (b === 'voiture') { if (!e.part && dx < 0 && pres < 330 && Math.abs(J.z - e.z) < 130) { e.part = 1; Son.joue('moteur', .5); } if (e.part) { e.x -= 200 * dt; const s = solA(e.x); if (s < e.z - 14 || s > e.z + 16) { if (s > e.z) return blesse(e, 9, 1), true; e.vz -= 1200 * dt; e.z += e.vz * dt; if (e.z <= s) { e.z = s; e.vz = 0; } } else { e.z = s; e.vz = 0; } if (Math.random() < dt * 12) poussiere(e.x + 26, e.z, 1); if (e.z < -60) return false; } }
  else if (b === 'baril') { if (!e.part && pres < 300 && Math.abs(J.z - e.z) < 150) e.part = Math.sign(dx) || -1; if (e.part) { e.x += e.part * 128 * dt; e.a = (e.a || 0) + e.part * dt * 7; const s = Math.max(solA(e.x), surPlat(e) ? hP(surPlat(e), e.x) : -999); if (s > e.z + 14 || e.x < 20 || e.x > C.largeur - 20) return blesse(e, 9, 1), true; if (s < e.z - 3) { e.vz -= 1200 * dt; e.z = Math.max(s, e.z + e.vz * dt); } else { e.z = s; e.vz = 0; } if (e.z < -60) return false; } }
  else if (b === 'ours') { e.sens = Math.sign(dx) || -1; e.at -= dt; if (e.at < 0 && pres < 380) { e.at = 2.5; e.anim = .001; } if (e.anim) { e.anim += dt; if (e.anim > .5 && !e.lache) { e.lache = 1; balles.push({ g: 'boule', s: k.b, x: e.x + e.sens * 26, z: e.z + 12, vx: e.sens * 165, vz: 0, t: 0, d: 4 }); Son.joue('boule', .5); } if (e.anim > 1.1) { e.anim = 0; e.lache = 0; } } }
  else if (b === 'lapin') { e.sens = Math.sign(dx) || -1; e.at -= dt; if (e.at < 0 && pres < 360) { e.at = 1.7; balles.push({ g: 'note', x: e.x + e.sens * 20, z: e.z + 50, z0: e.z + 46, vx: e.sens * 105, vz: 0, t: 0, d: 4 }); Son.joue('note', .4, alea(.8, 1.3)); } }
  else if (b === 'mouette') { e.at -= dt; if (e.pique) { e.pique += dt; e.x += e.sens * 150 * dt; e.z = e.z0 - Math.sin(Math.min(1, e.pique / 1.5) * Math.PI) * e.prof; if (e.pique > 1.5) { e.pique = 0; e.at = 1.6; } } else { e.sens = Math.sign(dx) || -1; e.z = e.z0 + Math.sin(e.t * 3) * 7; e.x += (C.mode === 'glisse' ? -40 : e.sens * 18) * dt; if (e.at < 0 && pres < 190) { e.pique = .001; e.prof = lim(e.z - J.z - 34, 0, 190); Son.joue('mouette', .4); } } }
  else if (b === 'avion') { e.x -= 78 * dt; e.z = e.z0 + Math.sin(e.t * 2.4) * 26; e.at -= dt; if (e.at < 0 && dx < -60) { e.at = 2.6; balles.push({ g: 'boule', x: e.x - 20, z: e.z, vx: -120, vz: 40, t: 0, d: 4, p: 260 }); } }
  else if (b === 'ballon') { e.x -= 8 * dt; e.z = e.z0 + Math.sin(e.t * 1.1) * 34; e.at -= dt; if (e.at < 0) { e.at = 2.3; balles.push({ g: 'cube', x: e.x, z: e.z, vx: -30, vz: 60, t: 0, d: 4, p: 300 }); } }
  else if (b === 'meduse') { e.z = e.z0 + Math.sin(e.t * 1.5) * 38; e.x -= 9 * dt; }
  else if (b === 'poisson') { e.x -= 92 * dt; e.z = e.z0 + Math.sin(e.t * 2) * 18; }
  else if (b === 'haut') { if (Math.abs(e.x - e.x0) > 70) e.sens = e.x > e.x0 ? -1 : 1; e.x += e.sens * 78 * dt; e.z = plafA(e.x) - 19; }
  else if (b === 'saute') { const s = solSous(e); e.vz -= 1100 * dt; e.z += e.vz * dt; if (e.z <= s) { e.z = s; e.vz = 0; e.at -= dt; if (e.at < 0) { e.at = alea(.35, .8); e.vz = 330; e.sens = pres < 240 ? Math.sign(dx) || -1 : e.x > e.x0 ? -1 : 1; } } else { const nx = e.x + e.sens * 72 * dt; if (Math.abs(nx - e.x0) < 120 && Math.abs(solA(nx + e.sens * 14) - solA(e.x)) < 16) e.x = nx; } }
  else if (b === 'tombe') { if (!e.part && pres < 74 && J.z < e.z) { e.part = .001; Son.joue('siffle', .3); } if (e.part) { e.part += dt; if (e.part < .4) e.x = e.x0 + Math.sin(e.part * 70) * 2; else { e.vz -= 900 * dt; e.z += e.vz * dt; if (e.z < Math.max(-50, solA(e.x)) + 22) { eclat(e.x, e.z - 10, 8, ['#e8fbff', '#9fdcf4', '#fff']); Son.joue('choc', .5); return false; } } } }
  e.vu = 1; if (!K && !e.dodo) contactE(e); return e.x > -80;
}
function contactE(e) { // saut sur la tete, ou choc
  const k = e.k;
  const cz = k.vole ? e.z : e.z + k.h / 2;
  if (!J.dort && touche(e.x, cz, k.l * .8, k.h * .42)) {
    if (C.mode !== 'vol' && !k.fixe && !J.inv && J.vz < -40 && J.z > cz + k.h * .08) { J.vz = 430; J.sol = false; blesse(e, 3, J.sens); Son.joue('rebond', .7); } else choc(J.x < e.x ? -1 : 1);
  }
}
const platA = (x, z) => C.plats.find(p => x >= p[0] && x <= p[1] && Math.abs(hP(p, x) - z) < 5), surPlat = e => platA(e.x, e.z), solSous = e => { const p = surPlat(e); return p ? hP(p, e.x) : Math.max(solA(e.x), -50); };

// ------------------------------------------------------------------ boss
// Chaque boss a sa regle : dino = l'attirer pour qu'il se coince ; klaxon = viser le pavillon quand il aspire ; artichaut = l'effeuiller ; biff = corrida ; grincheux = faire sonner les cloches.
const BO = { // vie, hauteur touchee, nom, repos, attaque, duree d'une attaque
  dino: { v: 30, h: 190, n: 'DINO-ÉCHELLE', r: 'dino_jouet', a: 'dino_attaque', d: .95 }, klaxon: { v: 26, h: 152, n: 'LE GRAND KLAXON', r: 'klaxon', a: 'klaxon_tir', d: .42 }, artichaut: { v: 30, h: 180, n: 'LE GROS ARTICHAUT', r: 'artichaut', a: 'artichaut_tir', d: .5 },
  biff: { v: 30, h: 112, n: 'BIFF', r: 'biff', a: 'biff_charge', d: 0 }, grincheux: { v: 36, h: 146, n: 'LE GRINCHEUX', r: 'grincheux', a: 'grincheux_tir', d: .5 },
};
function entreeBoss() {
  const b = C.boss, k = BO[b.genre]; boss = { g: b.genre, k, x: b.x, z: b.z, x0: b.x, sens: 1, v: k.v, vm: k.v, t: 0, e: 'attend', te: 1.4, n: 0, eclair: 0, fait: 0, feuilles: b.genre === 'artichaut' ? 6 : 0, pv: 2, cloches: b.genre === 'grincheux' ? [130, 320, 510].map(x => ({ x: b.arene + x, z: b.z + 212, t: 0, repos: 0 })) : [] };
  reprise = [b.entree + 20, solA(b.entree + 20) + 2]; Son.musique('boss');
}
const PORTEE = 200, sonnable = c => boss.e !== 'sonne' && !boss.fini && !c.repos && Math.abs(c.x - boss.x) < PORTEE; // une cloche au moins l'atteint, ou qu'il soit dans l'arene
function etatB(e, d) { boss.e = e; boss.te = d; boss.t = 0; boss.fait = 0; }
const fragile = b => b.g === 'dino' ? b.e === 'coince' : b.g === 'klaxon' ? b.e === 'aspire' : b.g === 'artichaut' ? b.e === 'coeur' : b.e === 'sonne'; // seul moment ou les tirs font mal
function pasBoss(dt) {
  if (boss.e === 'attend' && boss.te < dt) boss.cible = boss.n % 2; const a = !!K && !K.J.dort && (!!J.dort || !!boss.cible); if (a) echange(); pasB(dt); if (a) echange(); if (boss && !boss.fini) chacun(contactB);
}
function contactB() {
  const b = boss; if (!b || J.dort) return; if (b.g === 'dino' && b.e === 'mord' && b.t > .26 && touche(b.x - 150, b.z + 62, 78, 40)) choc(-1);
  if (b.g === 'biff') { if (b.e !== 'sonne' && touche(b.x, b.z + 34, 28, 28)) choc(J.x < b.x ? -1 : 1); return; } if (b.g === 'grincheux' && b.e === 'sonne') return;
  const dino = b.g === 'dino', l = dino ? 74 : b.g === 'grincheux' ? 52 : 78, h = dino ? 88 : 60; if (touche(b.x + 6, b.z + h * .8, l * .8, h * .75)) { choc(-1); if (b.g === 'klaxon' && b.e === 'aspire') J.x -= 40; }
}
function pasB(dt) {
  const b = boss, ar = C.boss.arene; b.eclair -= dt; b.t += dt; b.te -= dt; const rage = b.v < b.vm * .5;
  if (b.fini) { b.fini += dt; if (Math.random() < dt * 16) { eclat(b.x + alea(-80, 80), b.z + alea(20, 170), 7); poussiere(b.x + alea(-80, 80), b.z + alea(0, 120), 4); Son.joue('pouf', .5); } secousse = .1; if (b.fini > 2.6) { const c = C.boss; boss = null; note('boss vaincu'); joueSuite(c.apres, () => { if (c.bravo) finNiveau(c.bravo, c.vers); else va(c.vers); }); } return; }
  const vent = v => { chacun(() => { if (!J.dort) J.x = lim(J.x + v * dt * (J.sol ? 1 : 1.25), ar + 40, C.largeur - 12); }); if (Math.random() < dt * 40) fx.push({ g: 'p', x: v > 0 ? b.x - alea(140, 420) : b.x - alea(90, 160), z: b.z + alea(20, 150), vx: v * 3, vz: 60, t: 0, d: .5, c: '#f4e6cc', r: 2 }); };
  if (b.g === 'dino') {
    if (b.e === 'attend' && b.te < 0) { b.n++; const pres = b.x - J.x < 335; if (pres && b.n % 3) etatB('annonce', rage ? .42 : .6); else etatB('queue', rage ? 1.5 : 1); }
    else if (b.e === 'annonce' && b.te < 0) { etatB('mord', .55); Son.joue('rugit'); secousse = .3; }
    else if (b.e === 'mord') { if (b.te < 0) { etatB('coince', rage ? 1.5 : 2.1); Son.joue('choc'); secousse = .3; poussiere(b.x - 160, b.z, 8); } } // la tete reste plantee dans le plancher
    else if (b.e === 'queue') { const N = rage ? 2 : 1; if (b.fait < N && b.t > .3 + b.fait * .62) { balles.push({ g: 'onde', x: b.x - 90, z: b.z + 13, vx: rage ? -270 : -220, vz: 0, t: 0, d: 4 }); b.fait++; secousse = .25; Son.joue('choc', .8); poussiere(b.x - 90, b.z, 8); } if (b.te < 0) etatB('attend', .7); }
    else if (b.e === 'coince' && b.te < 0) etatB('attend', rage ? .5 : .9);
  } else if (b.g === 'klaxon') {
    if (b.e === 'attend' && b.te < 0) { b.n++; etatB(b.n % 2 ? 'souffle' : 'aspire', b.n % 2 ? (rage ? 2.6 : 2) : 2.7); Son.joue('klaxon', .7, b.n % 2 ? .8 : .5); }
    else if (b.e === 'aspire') { vent(rage ? 150 : 112); if (b.te < 0) etatB('attend', .45); }
    else if (b.e === 'souffle') { vent(rage ? -120 : -85); const N = rage ? 4 : 3; if (b.fait < N && b.t > .3 + b.fait * .56) { const h = (b.n + b.fait) % 2; balles.push({ g: 'anneau', x: b.x - 120, z: b.z + (h ? 96 : 26), vx: -215, vz: 0, t: 0, d: 4 }); b.fait++; secousse = .18; Son.joue('klaxon', .7, h ? 1.2 : .9); } if (b.te < 0) etatB('attend', .8); }
  } else if (b.g === 'artichaut') { // six feuilles le protegent ; toutes tombees, son coeur est a decouvert
    b.x = b.x0 + Math.sin(etat.temps * .5) * 30;
    if (b.e === 'coeur') { if (b.te < 0) { b.feuilles = 6; b.pv = 2; etatB('attend', .8); eclat(b.x, b.z + 100, 14, ['#8fd06a', '#d8f0a0', '#a070c0']); Son.joue('siffle', .7); } }
    else if (b.feuilles <= 0) { etatB('coeur', rage ? 2.8 : 3.6); Son.joue('coeur'); }
    else if (b.e === 'attend' && b.te < 0) { b.n++; etatB('annonce', .55); }
    else if (b.e === 'annonce' && b.te < 0) { etatB('tir', 1.1); Son.joue('atchoum', .8); secousse = .2; }
    else if (b.e === 'tir') { if (!b.fait) { b.fait = 1; const N = rage ? 5 : 4; for (let i = 0; i < N; i++) balles.push({ g: 'cube', s: 'petitpois', x: b.x - 70, z: b.z + 120, vx: -110 - i * 62, vz: 170 - i * 14, t: 0, d: 4, p: 430 }); } if (b.te < 0) etatB('attend', rage ? .9 : 1.5); } // l'eternuement : une pluie de petits pois en eventail
  } else if (b.g === 'biff') { // corrida : il ne craint rien tant qu'il n'est pas sonne
    if (b.e === 'attend' && b.te < 0) { b.n++; b.feinte = rage && b.n % 2 === 0; b.sens = J.x < b.x ? 1 : -1; etatB('annonce', rage ? .45 : .7); }
    else if (b.e === 'annonce' && b.te < 0) { etatB('charge', 9); Son.joue('moteur', .8); }
    else if (b.e === 'charge') {
      b.x -= b.sens * (rage ? 410 : 340) * dt; if (Math.random() < dt * 20) poussiere(b.x + 30 * b.sens, b.z, 2);
      if (b.feinte && Math.abs(b.x - J.x) < 150) { b.feinte = false; etatB('freine', .5); poussiere(b.x, b.z, 8); Son.joue('pas'); } // il freine net, puis repart
      else if (b.x < ar + 90 || b.x > ar + 760) { b.x = lim(b.x, ar + 90, ar + 760); secousse = .35; Son.joue('choc'); eclat(b.x - 40 * b.sens, b.z + 50, 10); etatB('sonne', rage ? 1.5 : 2.2); }
    } else if (b.e === 'freine' && b.te < 0) { b.sens = J.x < b.x ? 1 : -1; etatB('charge', 9); }
    else if (b.e === 'sonne' && b.te < 0) etatB('attend', .5);
  } else { // grincheux : sa fourrure amortit les tirs (un quart des degats) ; une cloche qui sonne au-dessus de lui le fait se boucher les oreilles
    for (const c of b.cloches) { c.t = Math.max(0, c.t - dt); c.repos = Math.max(0, c.repos - dt); if (c.t > 0 && b.e !== 'sonne' && Math.abs(c.x - b.x) < PORTEE) { c.t = .6; etatB('sonne', rage ? 2.1 : 2.8); balles = balles.filter(q => q.s !== 'chaussebal'); secousse = .3; note('cloche'); } }
    if (b.e !== 'sonne' && b.e !== 'pied') { const but = lim(J.x + 95, ar + 150, b.x0), v = (rage ? 58 : 40) * dt; b.x += lim(but - b.x, -v, v); }
    if (b.e === 'sonne') { if (b.te < 0) etatB('attend', .6); }
    else if (b.e === 'attend' && b.te < 0) { b.n++; etatB('annonce', .5); }
    else if (b.e === 'annonce' && b.te < 0) { etatB(b.n % 3 === 0 ? 'pied' : 'tir', b.n % 3 === 0 ? 2 : 1.2); if (b.e === 'pied') { secousse = .4; Son.joue('rugit', .8); } }
    else if (b.e === 'tir') { const N = rage ? 2 : 1; if (b.fait < N && b.t > .25 + b.fait * .5) { const d = lim(b.x - 60 - J.x, 60, 620); balles.push({ g: 'cube', s: 'chaussebal', x: b.x - 60, z: b.z + 96, vx: -d / 1.15 + alea(-20, 20), vz: 205, t: 0, d: 4, p: 520, omb: b.z }); b.fait++; Son.joue('tir', .6, .6); } if (b.te < 0) etatB('attend', rage ? .9 : 1.5); }
    else if (b.e === 'pied') { if (b.fait < (rage ? 4 : 2) && b.t > .2 + b.fait * .34) { balles.push({ g: 'cube', s: 'glacon', x: J.x + alea(-60, 60), z: b.z + 330, vx: 0, vz: 0, t: 0, d: 4, p: 430, omb: b.z }); b.fait++; Son.joue('siffle', .3); } if (b.te < 0) etatB('attend', 1); }
  }
}
// un tir touche-t-il le boss ? la zone suit la regle du moment
const TETE = { dino: [-146, 138], klaxon: [-78, 148], artichaut: [-22, 192], biff: [4, 118], grincheux: [-14, 154] }; // sommet de la tete, pour la fleche et les etoiles
const CORPS = { dino: [-100, 94, 200], klaxon: [-108, 64, 150], artichaut: [-76, 52, 190], biff: [-44, 44, 120], grincheux: [-56, 56, 156] }; // le corps dessine
function toucheBoss(t) {
  const b = boss, [g, d, h] = b.g === 'dino' && b.e === 'coince' ? [-182, 80, 175] : CORPS[b.g], x = t.x - b.x; return x > g && x < d && t.z > b.z - 4 && t.z < b.z + h;
}
function blesseBoss(n, t) {
  const b = boss; if (b.fini) return;
  if (b.g === 'artichaut' && b.feuilles > 0) { b.eclair = .06; Son.joue('touche', .5, 1.2); if (--b.pv <= 0) { b.pv = 2; b.feuilles--; balles.push({ g: 'feuille', x: b.x - 60, z: b.z + (b.feuilles % 2 ? 34 : 88), vx: -300, vz: 0, t: 0, d: 3.4 }); Son.joue('siffle', .5); eclat(t.x, t.z, 6, ['#8fd06a', '#d8f0a0']); } return; }
  if (b.g === 'grincheux' && !fragile(b)) n *= .25; else if (!fragile(b)) { eclat(t.x, t.z, 3, ['#fff', '#cfe6ff']); Son.joue('pas', .5, 1.8); return; }
  b.v -= n; b.eclair = .08; Son.joue('touche', .5, .8); if (b.v <= 0) { b.fini = .001; ens.forEach(e => { if (!e.dodo) blesse(e, 99, 1); }); balles = []; gel = .2; secousse = .5; Son.musique(''); note('boss au tapis'); }
}

// ------------------------------------------------------------------ pas de jeu
function pas(dt) {
  if (R.client) { R.pas(dt); return; } etat.temps += dt; lit(); if (R.saisie || R.patiente(dt)) return; if (etat.ecran !== 'charge') fondu = Math.max(0, fondu - dt * 2.4);
  if (etat.ecran === 'titre') { etat.t += dt; if (!ROBOT) { pasMenu(menuTitre()); return; } if (V.ok || V.saut || V.tir || (ROBOT && etat.t > .3)) { premier(); const r = Q.get('carte') || (V.tir && !ROBOT && reprendre()); va(r || NIV()[etat.niv || 0].id); } const n = NIV().length, h = (T.droite ? 1 : 0) - (T.gauche ? 1 : 0); if (h && h !== etat.hv) { etat.niv = ((etat.niv || 0) + h + n) % n; Son.joue('pas'); } etat.hv = h; return; }
  if (etat.ecran === 'fin') { etat.t += dt; if (V.ok && etat.t > 2 && etat.t < TFIN && !ROBOT) etat.t = TFIN; else if (V.ok && etat.t > TFIN + 2 && !ROBOT) { P.etoiles = 0; P.coeurs = P.max; etat.ecran = 'titre'; etat.t = 0; Son.musique('boutique'); } return; }
  if (etat.ecran === 'cine') { pasCine(dt); return; }
  if (etat.ecran === 'bravo') { etat.t += dt; const fin = tempsBilan(bravo).fin, ok = V.ok || V.tir || V.saut; if (ok && etat.t < fin) etat.t = fin; else if (ok || etat.t > fin + (ROBOT ? .5 : 9)) { const s = bravo.vers; P.coeurs = P.max; va(s); } return; }
  if (etat.ecran !== 'jeu') return;
  if (V.pause) { etat.pause = !etat.pause; etat.sel = 0; Son.tais(); V.ok = V.saut = V.tir = false; } if (etat.pause) { if (!etat.fige) pasMenu(menuPause()); return; }
  if (gel > 0) { gel -= dt; return; } secousse = Math.max(0, secousse - dt); titre = Math.max(0, titre - dt); P.tps += dt; P.motT = Math.max(0, P.motT - dt);
  chacun(() => pasJoueur(dt)); if (!C || etat.ecran !== 'jeu') return; if (K) suiveur(dt);
  tirs = tirs.filter(t => {
    t.t += dt; t.x += t.vx * dt; t.z += t.vz * dt; if (Math.random() < dt * 26) fx.push({ g: 'p', x: t.x, z: t.z, vx: 0, vz: 0, t: 0, d: .25, c: t.b ? '#bff' : '#ffe27a', r: 1 });
    for (const e of ens) { const k = e.k; if (e.dodo) continue; const cz = k.vole ? e.z : e.z + k.h / 2; if (Math.abs(t.x - e.x) < k.l + 8 && Math.abs(t.z - cz) < k.h / 2 + 8) { blesse(e, 1, Math.sign(t.vx) || 1); eclat(t.x, t.z, 4); return false; } }
    if (boss && !boss.fini) for (const c of boss.cloches) if (!c.repos && Math.abs(t.x - c.x) < 24 && Math.abs(t.z - c.z) < 26) { c.t = 1.2; c.repos = 4.5; Son.joue('coeur', 1, .6); eclat(c.x, c.z, 10); return false; }
    if (boss && !boss.fini && toucheBoss(t)) { blesseBoss(1, t); eclat(t.x, t.z, 5); return false; }
    for (const b of balles) if (b.g !== 'anneau' && b.g !== 'onde' && !b.fin && Math.hypot(b.x - t.x, b.z - t.z) < 18) { b.fin = 1; eclat(b.x, b.z, 5); return false; }
    if (C.mode !== 'vol' && t.z < solA(t.x) - 2) { eclat(t.x, t.z, 3); return false; } return t.t < t.d;
  });
  balles = balles.filter(b => {
    b.t += dt; b.x += b.vx * dt; if (b.fin) return false;
    if (b.g === 'note') b.z = b.z0 + Math.sin(b.t * 5) * 20; else if (b.p) { b.vz -= b.p * dt; b.z += b.vz * dt; if (C.mode !== 'vol' && b.z < solA(b.x) + 12) { eclat(b.x, b.z, 7, ['#e8b060', '#c04030', '#4070d0']); poussiere(b.x, b.z, 4); Son.joue('choc', .5); return false; } if (b.z < -40) return false; }
    else if (b.g === 'feuille') { b.vx += 230 * dt; b.z += Math.sin(b.t * 6) * 22 * dt; if (boss && b.vx > 0 && b.x > boss.x - 40) return false; }
    else if (b.g === 'boule') { const s = Math.max(solA(b.x), platA(b.x, b.z - 12) ? hP(platA(b.x, b.z - 12), b.x) : -999); if (s > b.z + 8) { eclat(b.x, b.z, 4); return false; } if (s < b.z - 13) { b.vz -= 900 * dt; b.z = Math.max(s + 12, b.z + b.vz * dt); } else { b.z = s + 12; b.vz = 0; } }
    const r = b.g === 'anneau' ? [9, 22] : b.g === 'onde' ? [13, 11] : b.g === 'cube' ? [13, 13] : [9, 9]; chacun(() => { if (!b.fin && !J.dort && J.invul <= 0 && touche(b.x, b.z, r[0], r[1])) { choc(Math.sign(b.vx) || 1); if (b.g !== 'anneau' && b.g !== 'onde') b.fin = 1; } }); return !b.fin && b.t < b.d && b.z > -60;
  });
  ens = ens.filter(e => pasEnnemi(e, dt)); if (boss) pasBoss(dt);
  prises = prises.filter(p => { p.t += dt; let pris = false; chacun(() => { if (!pris && !J.dort && touche(p.x, p.z, 12, 12)) { pris = true; if (p.g === 'lettre') { prendLettre(p.k); eclat(p.x, p.z, 16); } else if (p.g === 'etoile') { P.etoiles++; Son.joue('etoile', .5); } else if (p.g === 'cube') { J.triple = 12; Son.joue('coeur', 1, 1.4); eclat(p.x, p.z, 14); } else { P.coeurs = Math.min(P.max, P.coeurs + 2); Son.joue('coeur'); } eclat(p.x, p.z, 6); } }); return !pris; });
  fx = fx.filter(f => { f.t += dt; if (f.t > 0) { f.x += f.vx * dt; f.z += f.vz * dt; if (f.g === 'p') f.vz -= 330 * dt; } return f.t < f.d; }); if (fx.length > 260) fx.splice(0, fx.length - 260);
  // camera
  const mil = K && !J.dort && !K.J.dort ? (J.x + K.J.x) / 2 + 40 : 0;
  if (C.mode !== 'vol') { const J = tete(), cible = boss ? lim(((mil || J.x) + boss.x) / 2 + 20, C.boss.arene + 320, C.boss.arene + 512) : mil ? mil + (C.mode === 'glisse' ? 50 : -40) : J.x + (C.mode === 'glisse' ? 150 : 60 * (J.sens > 0 ? 1 : .2)); cam.x = lim(mel(cam.x, cible, 1 - Math.pow(.004, dt)), 320, C.largeur - 320); if (!mil && !boss && Math.abs(J.x - cam.x) > 250) cam.x = lim(J.x - Math.sign(J.x - cam.x) * 250, 320, C.largeur - 320); cam.z = mel(cam.z, boss ? Math.min(camZ(), boss.z + 140) : camZ(), 1 - Math.pow(.007, dt)); }
  if (C.compagnon) { piste.push([J.x, J.z, J.sens, J.sol, Math.abs(J.vx)]); if (piste.length > 34) piste.shift(); }
  // declencheurs
  for (const [x, s] of C.cines) if (!cinesVues.has(s) && quelquun(() => J.x > x && J.sol)) { cinesVues.add(s); joueSuite(s); return; }
  if (C.boss && !cinesVues.has('boss') && quelquun(() => J.x > C.boss.entree && J.sol)) { cinesVues.add('boss'); joueSuite(C.boss.avant, entreeBoss); return; }
  const f = C.fin; if (f && !cinesVues.has('fin') && quelquun(() => J.x > f.x && (f.z === undefined || J.z > f.z - 4) && (C.mode === 'vol' || J.sol))) {
    cinesVues.add('fin'); note(`fin de carte ${C.id} en ${(etat.temps - t0).toFixed(0)} s, coeurs ${P.coeurs}, reprises ${P.morts}`); joueSuite(f.suite, () => { if (f.bravo) finNiveau(f.bravo, f.vers); else va(f.vers); });
  }
}
// menu : [libelle, action, choix ?] ; un choix se change avec gauche et droite
const titreNiv = () => { const n = NIV()[etat.niv || 0]; return `${n.titre[0] + n.titre.slice(1).toLowerCase()} : ${n.sous}`; };
function demarre(id, suite) { premier(); P.finis = P.mot = 0; if (suite) try { [P.finis, P.mot] = (localStorage.getItem('emilie_mot') || '0,0').split(',').map(Number); } catch (e) { /* prive */ } P.base = P.nt = P.tps = 0; P.etoiles = 0; P.morts = 0; try { localStorage.setItem('emilie_dif', P.dif); localStorage.setItem('emilie_duo', P.duo); } catch (e) { /* prive */ } va(id); }
function auMenu() { if (R.client) { R.quitte(); return; } etat.pause = false; Son.tais(); boss = null; C = null; K = null; etat.ecran = 'titre'; etat.t = 0; etat.sel = 0; fondu = 1; Son.musique('boutique'); note('retour au menu'); }
function menuTitre() {
  if (R.client) return [['L\'hôte prépare la partie...', () => {}], ['Quitter la partie en ligne', () => R.quitte()]];
  const n = NIV().length, r = reprendre(), m = []; if (r && r !== 'boutique' && D.cartes.some(c => c.id === r)) m.push(['Continuer', () => demarre(P.dif ? debutNiveau(r) : r, 1)]);
  m.push(['Nouvelle partie', () => demarre(NIV()[0].id)], [titreNiv(), h => { if (h) etat.niv = ((etat.niv || 0) + h + n) % n; else demarre(NIV()[etat.niv || 0].id); }, 1], [P.duo ? '2 joueurs' : '1 joueur', () => { P.duo = R.hote ? 1 : P.duo ? 0 : 1; }, 1], [`Difficulté : ${P.dif ? 'normal' : 'facile'}`, () => { P.dif = P.dif ? 0 : 1; }, 1], [`Son : ${muet ? 'coupé' : 'activé'}`, () => { muet = !muet; Son.regle(); }, 1], ['Quitter le jeu', quitte]); if (R.possible) m.splice(-2, 0, [R.libelle(), () => R.ouvre()]); return m;
}
const menuSon = () => [['Musique', 'vm'], ['Effets et voix', 've']].map(([n, k]) => [`${n} : ${muet ? 'coupé' : Son[k] * 10 + ' %'}`, h => Son.change(k, h), 1]);
const menuPause = () => R.client ? [['Reprendre', () => { R.cumul |= 1 << R.touches().indexOf('pause'); }], ...menuSon(), ['Quitter la partie en ligne', () => R.quitte()]] : [['Reprendre', () => { etat.pause = false; }], ['Recommencer le niveau', () => { etat.pause = false; refait(); }], ...menuSon(), ['Retour au menu', auMenu]];
function quitte() { Son.musique(''); window.close(); setTimeout(() => { etat.ecran = 'adieu'; }, 150); } // un onglet ouvert a la main ne peut pas se fermer seul
function pasMenu(m) {
  const v = (T.bas ? 1 : 0) - (T.haut ? 1 : 0), h = (T.droite ? 1 : 0) - (T.gauche ? 1 : 0); etat.sel = lim(etat.sel || 0, 0, m.length - 1);
  if (v && v !== etat.vv) { etat.sel = (etat.sel + v + m.length) % m.length; Son.joue('pas'); } etat.vv = v; const c = m[etat.sel];
  if (h && h !== etat.hv && c[2]) { c[1](h); Son.joue('pas'); } etat.hv = h;
  if (V.ok || V.saut || etat.clic) { etat.clic = 0; V.saut = V.ok = V.tir = false; Son.joue('etoile', .7); c[1](0); }
}
const NIV = () => D.cartes.filter(c => /^NIVEAU/.test(c.titre));
function reprendre() { try { return localStorage.getItem('emilie_carte'); } catch (e) { return null; } }

// ------------------------------------------------------------------ robot d'essai
let RB = { t: 0, x: 0, bloc: 0 };
function robot() {
  for (const k in CLES) T[k] = false; if (etat.ecran === 'cine' || etat.ecran === 'titre' || !J || etat.ecran !== 'jeu') return;
  T.tir = true; RB.t++; const saute = () => { T.saut = !avant.saut || !J.sol; };
  if (C.mode === 'vol') { const c = [...ens.filter(e => !e.dodo), ...balles].filter(e => e.x > J.x - 20 && e.x < J.x + 130).sort((a, b) => a.x - b.x)[0]; const cible = c ? (c.z > J.z ? J.z - 60 : J.z + 60) : 280; T.haut = cible > J.z + 8; T.bas = cible < J.z - 8; if (cam.x >= C.largeur - 321) T.droite = true; return; }
  if (C.vertical) {
    const f = C.fin, l = C.plats.slice().sort((a, b) => a[2] - b[2]), n = RB.but = J.sol || !RB.but ? l.find(p => p[2] > J.z + 20) : RB.but; if (!n || J.z > f.z - 6) { T.droite = J.x < f.x + 8; return; }
    const a = lim(J.x, n[0] + 24, n[1] - 24), ici = platA(J.x, J.z) || [0, 832]; const bord = lim(a, ici[0] + 6, ici[1] - 6); if (J.sol) { if (Math.abs(J.x - bord) > 8) { T.droite = bord > J.x; T.gauche = bord < J.x; } if (Math.abs(J.x - bord) < 12) saute(); } else { T.droite = a > J.x + 4; T.gauche = a < J.x - 4; } return;
  }
  if (boss) {
    const b = boss, m = balles.find(q => Math.abs(q.x - J.x) < (q.g === 'cube' ? 60 : 92) && (q.g === 'cube' || q.z < J.z + 60)), ar = C.boss.arene; let d = b.x - (b.g === 'dino' ? 285 : 260);
    if (b.g === 'biff') { if (b.e === 'charge' && Math.abs(b.x - J.x) < 130) { T.droite = b.sens > 0; T.gauche = !T.droite; saute(); return; } if (b.e === 'sonne') { d = b.x + (J.x < b.x ? -110 : 110); if (Math.abs(J.x - d) < 40 && (J.x < b.x) !== (J.sens > 0)) d = b.x; } else d = ar + 400; }
    if (b.g === 'grincheux' && b.e !== 'sonne') { const c = b.cloches.filter(q => !q.repos && q.x < b.x + 60).sort((p, q) => Math.abs(p.x - b.x) - Math.abs(q.x - b.x))[0]; if (c) { d = c.x; T.haut = true; T.tir = Math.abs(c.x - b.x) < 190; } } else if (b.g === 'grincheux') d = b.x - 130;
    T.droite = J.x < d - 10; T.gauche = J.x > d + 10; if (T.haut && Math.abs(J.x - d) < 22) T.droite = T.gauche = false; if (b.x > J.x && J.sens < 0 && !T.gauche && !T.haut) T.droite = true;
    if (m && m.g === 'cube') { T.gauche = m.x > J.x; T.droite = !T.gauche; } else if (m) saute(); return;
  }
  T.droite = true; const devant = J.x + 34, trou = !J.inv && solA(devant) < -20 && !C.plats.some(p => devant > p[0] && devant < p[1] && p[2] < J.z + 13 && p[2] > J.z - 60), mur = !J.inv && solA(J.x + 24) > J.z + 13;
  const danger = [...ens.filter(e => !e.dodo && (G[e.g].c || e.g) !== 'mouette'), ...balles].some(e => e.x > J.x && e.x < J.x + (C.mode === 'glisse' ? 66 : 74) && Math.abs(e.z - J.z) < 60);
  if (C.grav && !J.sol && solA(J.x) < -50 && C.plats.some(p => J.x > p[0] + 8 && J.x < p[1] - 8 && p[2] < J.z + 5)) T.droite = false; // au-dessus d'une dalle : on se laisse descendre dessus
  if (trou || mur || danger || J.mur) saute(); if (Math.abs(J.x - RB.x) > 30) { RB.x = J.x; RB.bloc = 0; } else RB.bloc++;
  if (RB.bloc > 150) saute(); if (RB.bloc > 420) { T.droite = false; T.gauche = true; if (RB.bloc > 500) { note('BLOQUE x=' + (J.x | 0) + ' z=' + (J.z | 0)); RB.bloc = 0; } }
}

// ------------------------------------------------------------------ dessin
const X = x => Math.round((x - cam.x + 320) * S) / S, Y = z => Math.round((180 - (z - cam.z)) * S) / S;
function dessine(n, i, x, y, sens = 1, o = {}) {
  const a = D.anims[n], g = im[`sprites/${n}.png`]; if (!a || !g || !g.ok) return; i = ((i % a.n) + a.n) % a.n;
  cx.save(); cx.translate(x, y); if (o.rot) cx.rotate(o.rot); if (sens < 0) cx.scale(-1, 1); if (o.env) cx.scale(1, -1); if (o.alpha !== undefined) cx.globalAlpha = o.alpha; if (o.ech) cx.scale(o.ech, o.ech);
  const c = o.pend ? [-a.w / 2, 0] : o.centre ? [-a.w / 2, -a.h / 2] : [-a.px, -(a.h - a.dessous)]; const k = o.coupe; // coupe : [debut, fin] en part de hauteur
  const y0 = k ? Math.round(a.h * k[0]) : 0, y1 = k ? Math.round(a.h * k[1]) : a.h;
  if (o.eclair) cx.filter = 'brightness(2.4) saturate(.4)'; cx.drawImage(g.i, i * a.w, y0, a.w, y1 - y0, c[0], c[1] + y0, a.w, y1 - y0); cx.restore();
}
function txt(s, x, y, t, c = '#fff6d6', al = 'center', b = 3) { cx.font = `700 ${t}px Fredoka, "Trebuchet MS", Verdana, sans-serif`; cx.textAlign = al; cx.lineJoin = 'round'; cx.lineWidth = b; cx.strokeStyle = ENCRE; cx.strokeText(s, x, y); cx.fillStyle = c; cx.fillText(s, x, y); }
function rendu() {
  cx.setTransform(S, 0, 0, S, 0, 0); cx.imageSmoothingEnabled = false; cx.globalAlpha = 1; cx.filter = 'none'; if (etat.ecran === 'titre') cx.clearRect(0, 0, L, H); else { cx.fillStyle = '#0a0612'; cx.fillRect(0, 0, L, H); }
  const e = etat.ecran; if (e === 'charge') { txt('Chargement...', 320, 176, 16); cx.fillStyle = '#ffffff22'; cx.fillRect(220, 192, 200, 6); cx.fillStyle = '#ffd032'; cx.fillRect(220, 192, 200 * (etat.part || 0), 6); return; }
  if (e === 'adieu') { txt('À bientôt !', 320, 170, 30, '#ffd032', 'center', 6); txt('Tu peux fermer cet onglet.', 320, 200, 14); return; } if (e === 'titre') return renduTitre(); if (e === 'fin') return renduFin(); if (e === 'cine') return renduCine(); monde();
  if (e === 'bravo') renduBilan();
  if (etat.pause && !etat.fige) { cx.fillStyle = '#0a0612a0'; cx.fillRect(0, 0, L, H); if (!TACT) txt('PAUSE', 320, 104, 32, '#ffd032', 'center', 6); renduMenu(menuPause(), 320, 134, 26, 16); }
}
function monde() {
  const s = secousse > 0 ? [alea(-3, 3) * secousse * 5, alea(-3, 3) * secousse * 5] : [0, 0]; cx.save(); cx.translate(s[0], s[1]);
  if (C.ciel && !C.couches && im[`decors/${C.ciel}.png`].ok) { const i = im[`decors/${C.ciel}.png`].i, d = -((cam.x * (C.geant ? .12 : .25)) % 832), y = C.mode === 'glisse' ? -195 * (C.zmax - 180 - cam.z) / (C.zmax - 360) : Math.min(0, -120 + (cam.z - 180) * .12); for (let k = 0; k < 3; k++) cx.drawImage(i, Math.round(d + k * 832), Math.round(y)); }
  if (C.geant) { const a = D.anims[C.geant] || VIDE, w = 120 + (cam.x - 320) * .62 + Math.sin(etat.temps * .12) * 60; dessine(C.geant, Math.floor(etat.temps * a.ips), Math.round(320 + (w - cam.x) * .55 + cam.x * .16), Math.round(Y(120) * .5 + 190), 1); cx.fillStyle = '#2a2f6a38'; cx.fillRect(0, 0, L, H); }
  couche('lo', .2); couche('mo', .5);
  for (const t of C.tableaux) { const x = X(t.x), y = Y(t.z + (C.hr || 555)), i = im[`decors/${t.nom}.${C.relief ? 'webp' : 'png'}`]; if (x >= L || x < -833 || !i || !i.ok) continue;
    const l = im[`decors/loin_${t.nom}.png`]; if (l && l.ok) { const k = 1 / 1.35, u = (1 - k) / 2 - .19 * (cam.x - t.x - 416) / 1123, v = lim((1 - k) / 2 + .19 * (cam.z - t.z - 277) / 749, 0, 1 - k); cx.imageSmoothingEnabled = true; cx.drawImage(l.i, u * 832, v * 555, k * 832, k * 555, x, y, 832, 555); cx.imageSmoothingEnabled = false; }
    cx.drawImage(i.i, x, y); }
  if (C.vertical && !C.relief) for (const p of C.plats) if (p[2] < 1420) dessine('palier', 0, X((p[0] + p[1]) / 2), Y(p[2]));
  for (const o of C.objets) if (!(K && C.duo === 'boulon' && o[0] === 'boulon_bras')) dessine(o[0], Math.floor(etat.temps * 8), X(o[1]), Y(o[2]), 1);
  if (C.trains.length) for (const t of trains()) { cx.fillStyle = '#ffe27a'; cx.globalAlpha = .5; for (let k = -6; k < 7; k++) cx.fillRect(X(t.t[0] + k / 6 * t.t[2]), Y(t.t[1] + 24 + k / 6 * t.t[3]), 2, 2); cx.globalAlpha = 1; dessine(C.nacelle || 'train', 0, X(t.x), Y(t.z), 1); }
  for (const t of C.tambours) dessine('tambour', 0, X(t[0]), Y(t[1]));
  for (const p of prises) dessine(p.g, p.g === 'lettre' ? p.k : Math.floor(p.t * 8), X(p.x), Y(p.z + Math.sin(p.t * 3) * 3), 1, { centre: 1 });
  for (const e of ens) {
    const k = e.k, x = X(e.x), y = Y(e.z); if (x < -90 || x > L + 90) continue; const o = { eclair: e.eclair > 0 }; if (e.dodo) { o.rot = Math.min(1.45, e.dodo * 5) * (e.vx < 0 ? -1 : 1); o.alpha = lim((1.5 - e.dodo) * 2, 0, 1); }
    const cb = k.c || e.g; if (cb === 'haut') o.env = 1; if (cb === 'baril') { o.rot = e.a || 0; o.centre = 1; dessine(k.a, 0, x, y - 18, 1, o); continue; } if (k.vole) o.centre = 1; const a = D.anims[k.a] || VIDE; let i = Math.floor(e.t * a.ips); if (cb === 'ours') i = e.anim ? Math.floor(e.anim / 1.1 * a.n) : 0; if (cb === 'voiture' && !e.part) i = 0;
    dessine(k.a, i, x, y, k.f ? (e.sens === k.f ? 1 : -1) : 1, o);
  }
  if (boss) { const b = boss, x = X(b.x), y = Y(b.z), o = { eclair: b.eclair > 0 }; if (b.fini) o.alpha = lim(3 - b.fini, 0, 1); let n = b.k.r, i = Math.floor(etat.temps * 12), dx = 0; if (b.e === 'charge' || b.e === 'retour') { n = b.k.a; i = Math.floor(etat.temps * 22); } if (b.e === 'annonce') dx = Math.sin(b.t * 60) * 2; if (b.e === 'coince') { n = b.k.a; i = (D.anims[n] || VIDE).n - 1; dx = Math.sin(b.t * 40) * 1.5; } if (b.e === 'freine') { n = b.k.a; i = 3; } if (b.e === 'mord' || b.e === 'tir' || b.e === 'souffle' || b.e === 'aspire' || b.e === 'coeur' || b.e === 'queue') { n = b.k.a; const a = D.anims[n] || VIDE, d = b.k.d, q = b.e === 'mord' ? Math.min(.5, b.t / 1.1) : b.e === 'aspire' || b.e === 'coeur' ? .5 : (b.t % d) / d; i = Math.min(a.n - 1, Math.floor((q < .5 ? q * 2 : 2 - q * 2) * a.n)); } const rot = b.g === 'dino' ? (b.e === 'mord' ? -.45 * lim((b.t - .1) / .16, 0, 1) : b.e === 'coince' ? -.45 * lim(b.te / .3, 0, 1) + Math.sin(b.t * 40) * .012 : 0) : 0, dy = rot ? 60 * Math.sin(rot) : 0; if (rot) { dx += 60 * Math.cos(rot) - 60; o.rot = rot; } dessine(n, i, x + dx, y + dy, b.sens, o); if (!b.fini) for (let q = 0; q < b.feuilles; q++) { const w = etat.temps * 1.3 + q * 6.283 / b.feuilles; dessine('feuille', 0, x + Math.cos(w) * 72, y - 96 + Math.sin(w) * 62, 1, { centre: 1, rot: w }); } if (fragile(b) && !b.fini) { cx.globalCompositeOperation = 'lighter'; dessine(n, i, x + dx, y + dy, b.sens, { rot, alpha: .28 + .24 * Math.sin(b.t * 14) }); cx.globalCompositeOperation = 'source-over'; const [hx, hz] = TETE[b.g], u = x + hx * b.sens, v = y - hz - 12 - Math.abs(Math.sin(b.t * 7)) * 7; fleche(u, v, 1); if (b.g !== 'klaxon' && b.g !== 'artichaut') for (let q = 0; q < 3; q++) dessine('etoile', Math.floor(b.t * 8), u + Math.cos(b.t * 5 + q * 2.1) * 30, y - hz + 4 + Math.sin(b.t * 5 + q * 2.1) * 7, 1, { centre: 1, ech: .6 }); } for (const c of b.cloches) dessine('cloche', 0, X(c.x), Y(c.z + 24), 1, { rot: c.t > 0 ? Math.sin(c.t * 30) * .4 : 0, alpha: c.repos > 0 && !c.t ? .45 : 1, pend: 1 });
    for (const c of b.cloches) if (sonnable(c)) { cx.globalCompositeOperation = 'lighter'; dessine('cloche', 0, X(c.x), Y(c.z + 24), 1, { alpha: .3 + .3 * Math.sin(etat.temps * 8), pend: 1 }); cx.globalCompositeOperation = 'source-over'; fleche(X(c.x), Y(c.z - 24) + Math.abs(Math.sin(etat.temps * 6)) * 6, -1); }
  }
  if (C.compagnon && piste.length > 30 && !(K && C.duo === (C.compagnon === true ? 'val' : C.compagnon))) { const p = piste[0]; const q = C.compagnon === true ? 'val' : C.compagnon; dessine(q === 'boulon' ? 'boulon_marche' : p[4] > 40 ? q + '_course' : q + '_repos', q === 'boulon' && p[4] <= 40 ? 0 : Math.floor(etat.temps * (p[4] > 40 ? 24 : 10)), X(p[0] - (Math.abs(J.vx) < 20 ? 26 * J.sens : 14 * J.sens)), Y(p[1]), p[2]); }
  if (C.poursuite) dessine(C.poursuite, Math.floor(etat.temps * 22), X(cam.x - 262 + Math.sin(etat.temps * 1.7) * 22), Y(solA(cam.x - 262)), -1);
  for (const [bx, sb] of C.bascules || []) { const z = solA(bx) > -50 ? solA(bx) : 110, h = plafA(bx) - z, a = .55 + .45 * Math.sin(etat.temps * 4); for (let q = 0; q < 14; q++) { const u = (q / 14 + etat.temps * .25 * (sb > 0 ? 1 : -1) + 9) % 1; cx.globalAlpha = a * Math.sin(u * Math.PI); cx.fillStyle = q % 2 ? '#ffd86a' : '#fff4c0'; cx.beginPath(); cx.arc(X(bx) + Math.sin(u * 9 + q) * 9, Y(z + u * h), 2.4, 0, 7); cx.fill(); } cx.globalAlpha = 1; }
  if (K) { echange(); joueur(); echange(); } joueur(); if (K) for (const q of [J, K.J]) if (q.appel > 0) txt('Attends-moi !', X(q.x), Y(q.z + 98), 11, '#fff6d6'); if (K && titre > 0) { txt('J1', X(J.x), Y(J.z + 92), 11, '#ffd650'); txt('J2', X(K.J.x), Y(K.J.z + (C.duo === 'boulon' ? 58 : 88)), 11, '#7fe6d8'); }
  for (const b of balles) { if (b.omb !== undefined) { cx.fillStyle = '#0008'; cx.fillRect(X(b.x) - 12, Y(b.omb) - 2, 24, 3); } if (b.g === 'onde') dessine('onde', Math.floor(b.t * 14), X(b.x), Y(b.z), 1, { centre: 1 }); else if (b.g === 'anneau') dessine('anneau', Math.floor(b.t * 12), X(b.x), Y(b.z), 1, { centre: 1 }); else dessine(b.s || b.g, 0, X(b.x), Y(b.z), 1, { centre: 1, rot: b.s === 'glacon' ? 0 : b.g === 'note' ? Math.sin(b.t * 5) * .3 : b.t * (b.vx < 0 ? -7 : 7) }); }
  for (const t of tirs) t.b ? dessine('bulle', 0, X(t.x), Y(t.z), 1, { centre: 1 }) : dessine('etoile', Math.floor(t.t * 24), X(t.x), Y(t.z), 1, { centre: 1, rot: t.t * 12, ech: .8 });
  for (const f of fx) { if (f.t < 0) continue; const x = X(f.x), y = Y(f.z), k = 1 - f.t / f.d; if (f.g === 'p') { cx.fillStyle = f.c; cx.fillRect(x, y, f.r, f.r); } else if (f.g === 'f') { cx.globalAlpha = k * .7; cx.fillStyle = '#f4e6cc'; cx.beginPath(); cx.arc(x, y, f.r * (1.6 - k * .6), 0, 7); cx.fill(); cx.globalAlpha = 1; } else if (f.g === 'z') { cx.globalAlpha = k; txt('Z', x, y, f.r, '#dff', 'center', 2); cx.globalAlpha = 1; } else { cx.globalAlpha = k; dessine('bulle', 0, x, y, 1, { centre: 1, ech: f.r / 9, alpha: k }); cx.globalAlpha = 1; } }
  if (C.montant) for (let i = 1; i < C.tableaux.length; i++) { const x = X(C.tableaux[i].x); if (x > -320 && x < L + 320) dessine(`${C.montant}_${i % 2 ? 'b' : 'a'}`, 0, x, Y(-100)); }
  if (C.montant && C.tableaux.some((t, i) => i && Math.abs(t.x - J.x) < 90)) { cx.globalAlpha = .4; joueur(); cx.globalAlpha = 1; } // reste visible derriere le premier plan
  couche('av', 1); couche('pp', 1.3); ambiance(); cx.restore(); hud(); if (fondu > 0) { cx.globalAlpha = fondu; cx.fillStyle = '#0a0612'; cx.fillRect(0, 0, L, H); cx.globalAlpha = 1; }
}
// couche du decor en relief : f = vitesse par rapport au sol ; les lointains glissent de haut en bas selon la camera
function couche(k, f) {
  const n = C.couches && C.couches[k]; if (!n) return; const K = lim((C.zmax - 180 - cam.z) / Math.max(1, C.zmax - 360), 0, 1); const x0 = (cam.x - 320) * f;
  for (let i = 0; i < n.length; i++) { const x = Math.round((i * 832 - x0) * S) / S, g = im[`decors/${k}_${C.id}_${i}.webp`]; if (x < L && x > -832 && g && g.ok) cx.drawImage(g.i, x, f < 1 ? Math.round((360 - g.i.naturalHeight) * K * S) / S : Y(C.zmax)); }
}
const VU = [{ sol: true, t: -9 }, { sol: true, t: -9 }]; // moment ou chacun a touche le sol, pour montrer la reception
function joueur() {
  const vu = VU[moi]; if (J.sol && !vu.sol) vu.t = etat.temps; vu.sol = J.sol;
  if (J.invul > 0 && !J.dort && J.invul % .14 > .08 && J.choc <= 0) return; const x = X(J.x), y = Y(J.z), q = { mar: 'mar_', pyj: 'pyj_' }[C.perso] || '', V1 = J.inv ? 1 : 0, S0 = moi ? C.duov : K && C.persoduo || C.perso, N = m => moi ? nomP(C.duo, m) : q + m; let n, i;
  if (C.mode === 'glisse' && D.anims[S0]) { dessine(S0, Math.floor(etat.temps * 18), x, y, 1, { rot: J.dort ? -.5 : J.sol ? (C.pente || 0) : -J.vz / 2600 }); if (J.sol && Math.random() < .4) poussiere(J.x - 30, J.z, 1); return; }
  if (C.mode === 'vol') { dessine(S0, Math.floor(etat.temps * 24), x, y, 1, { centre: 1, rot: -J.vz / 900 }); return; }
  if (J.dort) { dessine(N('touchee'), 0, x, y, J.sens, { rot: -J.sens * Math.min(1.2, (1.3 - J.dort) * 3) }); return; } if (J.choc > 0) { dessine(N('touchee'), 0, x, y, J.sens, { env: V1 }); return; }
  if (C.mode === 'glisse' && J.sol) { dessine(N('saut'), 0, x, y + 2, 1, { rot: .13 }); if (Math.random() < .5) poussiere(J.x - 16, J.z, 1); return; }
  if (!J.sol) { n = N('saut'); i = Math.floor(lim((520 - (V1 ? -J.vz : J.vz)) / 1000, 0, .98) * (D.anims[n] || VIDE).n); } else if (Math.abs(J.vx) > 25) { n = N('course'); i = Math.floor(J.t * 24); } else if (D.anims[N('reception')] && etat.temps - vu.t >= 0 && etat.temps - vu.t < .12) { n = N('reception'); i = 0; } else { n = N('repos'); i = Math.floor(J.t * 10); }
  if (J.lance > 0) { const a = D.anims[N('lancer')] || VIDE, k = Math.min(a.n - 1, Math.floor((1 - J.lance / .26) * a.n)); if (J.sol && Math.abs(J.vx) <= 25) { dessine(N('lancer'), k, x, y, J.sens, { env: V1 }); return; } if (J.sol) { dessine(n, i, x, y, J.sens, { coupe: [.62, 1], env: V1 }); dessine(N('lancer'), k, x, y, J.sens, { coupe: [0, .66], env: V1 }); return; }
    const b = D.anims[n] || VIDE, z = (q, m) => lim((q.h - q.dessous - m) / q.h, 0, 1); if (b.n > 3) { dessine(n, i, x, y, J.sens, { coupe: [z(b, 33), 1], env: V1 }); dessine(N('lancer'), k, x, y, J.sens, { coupe: [0, z(a, 29)], env: V1 }); return; } } // en l'air : jambes du saut, buste du lancer
  dessine(n, i, x, y, J.sens, { env: V1 });
}
function ambiance() {
  const a = C.ambiance; for (const p of amb) {
    p.t += .016; let y = p.y, x = ((p.x - cam.x * (.6 + p.v * .6)) % (L + 20) + L + 20) % (L + 20) - 10;
    if (a === 'bulles') { y = ((p.y - p.t * 26 * p.v) % (H + 20) + H + 20) % (H + 20); cx.fillStyle = '#d8ffff66'; cx.beginPath(); cx.arc(x + Math.sin(p.t * 2) * 5, y, 1 + p.v * 2, 0, 7); cx.fill(); }
    else if (a === 'duvets') { y = ((p.y - p.t * 20 * p.v) % (H + 20) + H + 20) % (H + 20); cx.fillStyle = '#e4eefa90'; cx.beginPath(); cx.ellipse(x + Math.sin(p.t * 1.4) * 14, y, 2.2 * p.v + .8, 1, Math.sin(p.t * 1.4) * .6, 0, 7); cx.fill(); }
    else if (a === 'neige') { y = ((p.y + p.t * 34 * p.v) % (H + 20) + H + 20) % (H + 20); cx.fillStyle = '#ffffffd0'; const q = p.v > .75 ? 2 : 1.2; cx.fillRect(x + Math.sin(p.t * 1.2) * 12, y, q, q); }
    else if (a === 'pluie') { y = ((p.y + p.t * 420 * p.v) % (H + 40) + H + 40) % (H + 40) - 20; cx.fillStyle = '#bcd4f070'; cx.save(); cx.translate(x, y); cx.rotate(.2); cx.fillRect(0, 0, 1, 13 * p.v); cx.restore(); }
    else if (a === 'plumes') { y = ((p.y + p.t * 24 * p.v) % (H + 20) + H + 20) % (H + 20); cx.fillStyle = '#dfeaff80'; cx.beginPath(); cx.ellipse(x + Math.sin(p.t * 1.6) * 14, y, 1.6 * p.v + .6, .9, Math.sin(p.t * 1.6) * .5, 0, 7); cx.fill(); }
    else if (a === 'lucioles') { const k = .5 + .5 * Math.sin(p.t * 2.2); y += Math.sin(p.t * .7) * 14; cx.globalAlpha = k * .85; cx.fillStyle = '#ffe98a'; cx.fillRect(x, y, 2, 2); cx.globalAlpha = k * .18; cx.beginPath(); cx.arc(x + 1, y + 1, 6, 0, 7); cx.fill(); cx.globalAlpha = 1; }
    else { y += Math.sin(p.t * .5) * 10; cx.globalAlpha = .12 + .1 * Math.sin(p.t); cx.fillStyle = '#ffd890'; cx.beginPath(); cx.arc(x, y, .9, 0, 7); cx.fill(); cx.globalAlpha = 1; }
  }
}
function fleche(u, v, s) { cx.beginPath(); cx.moveTo(u, v); for (const [a, b] of [[-12, 14], [-5, 14], [-5, 24], [5, 24], [5, 14], [12, 14]]) cx.lineTo(u + a, v - b * s); cx.closePath(); cx.lineJoin = 'round'; cx.lineWidth = 5; cx.strokeStyle = ENCRE; cx.stroke(); cx.fillStyle = '#ffd032'; cx.fill(); } // s = 1 vers le bas, -1 vers le haut
function hud() {
  if (etat.ecran === 'bravo') return;
  chacunV(() => { // joueur 1 a gauche, joueur 2 a droite
    const g = moi ? 620 : 20, d = moi ? -1 : 1, e = Math.min(21, 126 / P.max); for (let i = 0; i < P.max; i++) dessine('coeur', 0, g + d * i * e, 20, 1, { centre: 1, alpha: i < P.coeurs ? 1 : .25 }); if (K) txt(moi ? (C.duo === 'boulon' ? 'Boulon' : 'Valentin') : 'Émilie', g + d * (P.max * e - 4 + (21 - e) / 2), 25, 12, moi ? '#7fe6d8' : '#ffd650', moi ? 'right' : 'left', 2);
    if (J.triple > 0) { const y = moi ? 44 : 70, x = moi ? 542 : 34; dessine('cube', 0, g, y, 1, { centre: 1, ech: .55 }); cx.fillStyle = ENCRE; cx.fillRect(x, y - 4, 64, 8); cx.fillStyle = '#ffd032'; cx.fillRect(x + 1, y - 3, 62 * J.triple / 12, 6); }
  });
  dessine('etoile', 0, 20, 44, 1, { centre: 1 }); txt(String(P.etoiles).padStart(2, '0'), 36, 50, 15, '#ffec96', 'left');
  for (let k = 0; k < 6; k++) dessine(P.mot >> k & 1 ? 'lettre' : 'lettre_vide', k, 88 + k * 18, 44, 1, { centre: 1, ech: .6 });
  if (P.motT > 0) { const a = lim(Math.min(P.motT * 2, (3 - P.motT) * 4), 0, 1); for (let k = 0; k < 6; k++) dessine('lettre', k, 215 + k * 42, 150 - Math.abs(Math.sin(P.motT * 5 - k * .5)) * 12, 1, { centre: 1, ech: 1.4, alpha: a }); cx.globalAlpha = a; txt('Une vie de plus !', 320, 196, 20, '#ffd032', 'center', 5); cx.globalAlpha = 1; }
  if (boss && !boss.fini) { cx.fillStyle = ENCRE; cx.fillRect(168, 336, 304, 12); cx.fillStyle = '#5a2030'; cx.fillRect(170, 338, 300, 8); cx.fillStyle = '#ff5a4a'; cx.fillRect(170, 338, 300 * Math.max(0, boss.v / boss.vm), 8); txt(boss.k.n, 320, 330, 11, '#ffd032');
    if (boss.g === 'grincheux' && boss.v > boss.vm * .5 && titre <= 0) txt(boss.e === 'sonne' ? 'Vas-y, tire sur lui !' : 'Tire sur une cloche pour l\'étourdir !', 320, 312, 15, '#fff6d6', 'center', 4); }
  if (titre > 0) { const k = Math.min(1, titre, (3 - titre) * 3); cx.globalAlpha = lim(k, 0, 1); txt(C.titre, 320, 92, 28, '#ffd032', 'center', 6); txt(C.sous, 320, 116, 14); cx.globalAlpha = 1; }
}
// ---- fin de niveau : tout depend du temps ecoule (etat.t), donc l'invite en ligne voit la meme chose
const SEUILS = [.01, .5, .8], pop = t => t <= 0 ? 0 : t < .25 ? 1.6 - 2.4 * t : 1; let tic = [0, 0, 0];
function tempsBilan(b) { const e = .7, d = lim(b.ne * .02, .5, 2.2), l = e + d + .5, v = l + 6 * .14 + .15; return { e, d, l, v, fin: v + .5 }; }
function renduBilan() {
  const b = bravo, t = etat.t, q = tempsBilan(b), n = Math.floor(b.ne * lim((t - q.e) / q.d, 0, 1)), p = b.nt ? n / b.nt : 0, g = SEUILS.map(s => b.nt && b.ne / b.nt >= s ? t - q.e - q.d * s * b.nt / b.ne : 0), l = k => b.mot >> k & 1 ? t - q.l - k * .14 : 0, plein = b.mot === 63, dans = lim(t / .35, 0, 1), y0 = (1 - dans) * (1 - dans) * -340;
  if (t < .3) tic = [0, 0, 0]; const ng = g.filter(x => x > 0).length, nl = [0, 1, 2, 3, 4, 5].filter(k => l(k) > 0).length + (plein && t > q.v ? 1 : 0);
  if (n > tic[0] + 2 || n === b.ne && n > tic[0]) { tic[0] = n; Son.joue('etoile', .25, .8 + p * .8); } if (ng > tic[1]) { tic[1] = ng; Son.joue('coeur', .8, .8 + ng * .2); } if (nl > tic[2]) { tic[2] = nl; if (nl === 7) Son.joue('bravo', .8); else Son.joue('pas', 1, 1 + nl * .1); }
  cx.fillStyle = '#0a0612'; cx.globalAlpha = .72 * dans; cx.fillRect(0, 0, L, H); cx.globalAlpha = 1;
  if (t > q.l && (plein || ng === 3)) for (let i = 0; i < 46; i++) { const y = (t - q.l) * (55 + i % 5 * 16) - i * 53 % 390; if (y < 0) continue; cx.fillStyle = ['#ff5a5a', '#ffd032', '#5ad0ff', '#7ee07a', '#d08aff'][i % 5]; cx.fillRect((i * 97 + Math.sin(t * 2 + i) * 14 + 640) % 640, y % 390 - 10, 4, 3 + 3 * Math.abs(Math.sin(t * 5 + i))); }
  cx.save(); cx.translate(0, y0); const f = im['bilan.png']; cx.imageSmoothingEnabled = true; if (f && f.ok) cx.drawImage(f.i, 100, 64, 440, 250); cx.imageSmoothingEnabled = false;
  const a = D.anims.repos, c = P.duo && C ? (C.duo === 'boulon' ? 'boulon_marche' : 'val_repos') : ''; dessine('repos', Math.floor(t * a.ips), 56, 330); if (c) dessine(c, c === 'val_repos' ? Math.floor(t * D.anims[c].ips) : 0, 584, 330, -1);
  txt(b.t, 320, 44, 34, '#ffd032', 'center', 7); txt(b.s, 320, 92, 13, '#bfe6ff', 'center', 2);
  for (let k = 0; k < 3; k++) { const x = 256 + k * 64, y = k === 1 ? 122 : 126; dessine('gde_vide', 0, x, y, 1, { centre: 1 }); const e = pop(g[k]); if (e) dessine('gde_etoile', 0, x, y, 1, { centre: 1, ech: e }); }
  dessine('etoile', Math.floor(t * 8), 138, 178, 1, { centre: 1 }); cx.fillStyle = '#ffd032'; cx.fillRect(227, 174, 184 * p, 8); cx.fillStyle = '#fff2a8'; cx.fillRect(227, 174, 184 * p, 2); for (const s of SEUILS.slice(1)) { cx.fillStyle = ENCRE; cx.fillRect(227 + 184 * s, 173, 2, 10); }
  txt(n, 460, 183, 15, '#ffec96', 'right'); txt(b.nt, 474, 183, 15, '#ffec96', 'left');
  for (let k = 0; k < 6; k++) { dessine('lettre_vide', k, 240 + k * 32, 220, 1, { centre: 1 }); const e = pop(l(k)); if (e) dessine('lettre', k, 240 + k * 32, 220 - (plein && t > q.v ? Math.abs(Math.sin(t * 4 - k * .5)) * 4 : 0), 1, { centre: 1, ech: e }); }
  if (plein && t > q.v) { dessine('coeur', 0, 442, 219, 1, { centre: 1, ech: pop(t - q.v) }); txt('+1 vie', 456, 225, 14, '#ff9a9a', 'left'); }
  const s = Math.floor(b.tps * lim((t - .5) / 1, 0, 1)); txt(String(s / 60 | 0).padStart(2, '0'), 259, 268, 14, '#ffec96', 'right'); txt(String(s % 60).padStart(2, '0'), 267, 268, 14, '#ffec96', 'left'); dessine('coeur', 0, 402, 263, 1, { centre: 1 }); txt(b.v, 416, 268, 14, '#ffec96', 'left');
  if (t > q.fin) { cx.globalAlpha = .65 + .35 * Math.sin(t * 5); txt(R.client ? 'L\'hôte lance la suite' : 'Appuie pour continuer', 320, 291, 11, '#fff6d6', 'center', 2); cx.globalAlpha = 1; } cx.restore();
}
function lignes(s, l) { const r = []; let c = ''; for (const m of s.split(' ')) { if (cx.measureText(c + ' ' + m).width > l && c) { r.push(c); c = m; } else c = c ? c + ' ' + m : m; } r.push(c); return r; }
const COUL = { narrator: '#fff6d6', papa: '#96d2ff', emilie: '#ffd650', valentin: '#9fe0a8', moustache: '#ff9a86', boulon: '#7fe6d8', perle: '#f3d6ff', maman: '#ffb59a', baptiste: '#a8c4ff', doc: '#c8f0c0', doc_jeune: '#c8f0c0', papa_ado: '#96d2ff', papa_ado_bal: '#96d2ff', lou: '#ffc27a', lou_nuit: '#ffc27a', grincheux: '#ffa050', vieux: '#d8e4c8', garcon: '#b8e0ff' };
function renduCine() {
  const p = cine.l[cine.i]; if (!p) return; const i = im[`cine/${p.id}.jpg`]; cx.imageSmoothingEnabled = false; if (i && i.ok) { const z = 1 + Math.min(cine.t, 12) * .004; cx.drawImage(i.i, 320 - 320 * z, 162 - 180 * z, 640 * z, 360 * z); } cx.imageSmoothingEnabled = true;
  cx.fillStyle = '#000'; cx.fillRect(0, 0, L, 16); cx.fillRect(0, 312, L, 48); cx.font = '700 13px Fredoka, "Trebuchet MS", Verdana, sans-serif'; const l = lignes(p.texte, 560); l.forEach((s, k) => txt(s, 320, (l.length > 1 ? 330 : 340) + k * 17, 13, COUL[p.qui] || '#fff', 'center', 2));
  if (cine.t < .3) { cx.globalAlpha = 1 - cine.t / .3; cx.fillStyle = '#000'; cx.fillRect(0, 0, L, H); cx.globalAlpha = 1; } if (cine.tenu > .25) { cx.fillStyle = '#ffd032'; cx.fillRect(560, 8, 70 * Math.min(1, cine.tenu / 1.1), 4); } else txt('maintenir pour passer', 632, 12, 8, '#ffffff80', 'right', 1);
}
const LUC = Array.from({ length: 26 }, () => [Math.random() * 660, Math.random() * 330, .4 + Math.random() * .9, Math.random() * 6.3]);
function renduTitre() {
  const t = etat.t; cx.imageSmoothingEnabled = true; // le fond et le logo sont deux calques a part (index.html), places par accueil()
  for (const [x, y, v, d] of LUC) { cx.globalAlpha = .35 + .3 * Math.sin(t * 2 + d); cx.fillStyle = '#ffdc80'; cx.fillRect((x + t * 14 * v) % 660 - 10, y + Math.sin(t * .8 + d) * 12, 2, 2); } cx.globalAlpha = 1;
  cx.imageSmoothingEnabled = false;
  { const m = menuTitre(), p = Math.min(23.5, 165 / m.length); renduMenu(m, 160, 157, p, p < 22 ? 14 : 15); }
  txt(P.dif ? 'Normal : 3 coeurs, et retour au début du niveau si tu les perds tous' : 'Facile : 5 coeurs, tu reprends là où tu étais', 320, 332, 11, '#bfe6ff', 'center', 2); txt(P.duo ? (TACT ? 'Joueur 1 : écran tactile        Joueur 2 : manette' : 'Joueur 1 : manette 1 ou ZQSD, Espace, F        Joueur 2 : manette 2 ou flèches, Maj droite, Entrée        R ou L : viser sans bouger') : TACT ? 'Joystick à gauche, saut et lancer à droite    Joystick en biais : tir en diagonale    Cible : viser sans bouger' : 'Flèches : bouger    Espace : sauter    X : lancer    Haut + côté : tir en diagonale    R ou L : viser sans bouger    Échap : pause', 320, 350, 10, '#ffffffd0', 'center', 2);
}
function renduMenu(m, x, y, p, t) { if (TACT) { etat.zones = null; return; } // sur telephone : vrais boutons, voir mobile.js
  etat.zones = { x, y, p, n: m.length }; const s = lim(etat.sel || 0, 0, m.length - 1);
  m.forEach((c, i) => { const a = i === s, yy = y + p * (i + .72); if (a) { cx.fillStyle = '#180e1ec0'; cx.fillRect(x - 150, y + p * i + 1, 300, p - 3); dessine('etoile', Math.floor(etat.temps * 10), x - 136, y + p * (i + .5), 1, { centre: 1, ech: .8 }); } txt(c[2] && a ? `<  ${c[0]}  >` : c[0], x, yy, a ? t + 1 : t, a ? '#ffd032' : '#fff6d6', 'center', 3); });
}
// apres le dernier niveau : l'annonce de la suite, puis les credits (ecart avec la ligne du dessus, texte, taille, couleur)
const TFIN = 12, MOI = 'Sylvain', CREDITS = [[0, 'LE MONDE D\'ÉMILIE', 30, '#ffd032'], [30, 'le jeu', 14, '#bfe6ff'], [72, 'Un jeu de', 14, '#bfe6ff'], [30, MOI, 26, '#fff6d6'], [26, 'Projet solo', 14, '#ffd032'],
  [76, 'Histoire et personnages', 13, '#bfe6ff'], [22, MOI, 17], [44, 'Niveaux et boss', 13, '#bfe6ff'], [22, MOI, 17], [44, 'Direction artistique', 13, '#bfe6ff'], [22, MOI, 17], [44, 'Réalisation', 13, '#bfe6ff'], [22, MOI, 17],
  [84, 'D\'après la série Le Monde d\'Émilie', 15], [22, 'à voir sur YouTube', 13, '#bfe6ff'], [230, 'Merci d\'avoir joué !', 30, '#ffd032'], [36, 'À bientôt pour de nouveaux niveaux', 15]], HCRED = CREDITS.reduce((s, c) => s + c[0], 0);
function renduFin() {
  const i = im['cine/titre.jpg'], t = etat.t - TFIN; if (i && i.ok) { cx.globalAlpha = t > 0 ? .16 : .35; cx.drawImage(i.i, 0, 0, L, H); cx.globalAlpha = 1; }
  if (t > 0) { const fin = HCRED - 195, y0 = Math.min(t * 38, fin + 385); let y = 385 - y0; for (const [d, s, k, c] of CREDITS) { y += d; if (y > -10 && y < 395) txt(s, 320, y, k, c, 'center', k > 20 ? 5 : 3); } if (t * 38 > fin + 385) txt('Appuie pour revenir au début', 320, 330, 12); return; }
  txt('FIN', 320, 104, 54, '#ffd032', 'center', 9); txt(`Tu as ramassé ${P.etoiles} étoiles`, 320, 142, 18); txt('Et dans la boule à neige, tout au fond, quelqu\'un chante un peu faux.', 320, 170, 13); txt('À SUIVRE...', 320, 226, 26, '#ffd032', 'center', 6); txt('De nouveaux niveaux arrivent bientôt !', 320, 254, 17); if (etat.t > 2) txt('Appuie pour voir les crédits', 320, 318, 12);
}
function taille() { const w = innerWidth, h = innerHeight, k = Math.min(w / L, h / H), d = devicePixelRatio || 1; S = lim(Math.round(k * d), 1, 4); cv.width = L * S; cv.height = H * S; cv.style.width = `${Math.floor(L * k)}px`; cv.style.height = `${Math.floor(H * k)}px`; }
addEventListener('resize', taille);

// ------------------------------------------------------------------ boucle
let der = 0, reste = 0; const PAS = 1 / 60;
function boucle(t) {
  requestAnimationFrame(boucle); reste += Math.min(.1, (t - der) / 1000 || 0) * VITE; der = t; let n = 0; while (reste >= PAS && n < 8 * VITE) { reste -= PAS; n++; pas(PAS); } R.envoie(t); rendu(); R.avis(); if (TACT) { tourneMobile(); menuMobile(); } accueil(); if (TACT) document.body.dataset.ecran = etat.pause ? 'pause' : etat.ecran;
}
(async () => {
  taille(); tactile(); D = window.DONNEES || await (await fetch('donnees/jeu.json')).json(); rendu(); await Promise.all(['etoile', 'coeur', 'bulle', 'note', 'boule', 'cube', 'train', 'tambour'].map(n => image(`sprites/${n}.png`)).concat(image('cine/titre.jpg'), image('titre.webp'), image('logo.webp')));
  etat.t = 0; etat.ecran = 'titre'; try { P.dif = +(Q.get('dif') || localStorage.getItem('emilie_dif') || 0); P.duo = +(Q.get('duo') || localStorage.getItem('emilie_duo') || 0); } catch (e) { /* prive */ } requestAnimationFrame(boucle);
})();
// acces pour les essais automatiques
window.EMILIE = { P, JOURNAL, etat, pas, rendu, va, get J() { return J; }, get K() { return K; }, get C() { return C; }, get boss() { return boss; }, get cam() { return cam; }, get ens() { return ens; }, get cine() { return cine; }, R };
// planche d'essai : joue une carte avec le robot et colle des images de l'ecran les unes a cote des autres
window.EMILIE.planche = async (id, debut, pasS, nb = 12, col = 3) => {
  const E = window.EMILIE, p = document.createElement('canvas'), W = 420, Hh = 236; p.width = W * col; p.height = Hh * Math.ceil(nb / col); const g = p.getContext('2d'); etat.fige = true; etat.pause = false;
  va(id); for (let i = 0; i < 400 && (etat.ecran === 'charge' || C.id !== id); i++) await new Promise(r => setTimeout(r, 20)); let n = 0, k = 0;
  while (k < nb && n < 24000 && C.id === id) { if (etat.ecran === 'charge') break; if (etat.ecran === 'cine') { pas(1 / 60); continue; } pas(1 / 60); if (etat.ecran !== 'jeu') continue; n++; if (n >= (debut + k * pasS) * 60) { await new Promise(r => setTimeout(r, 0)); rendu(); g.drawImage(cv, k % col * W, Math.floor(k / col) * Hh, W - 2, Hh - 2); k++; } }
  etat.pause = true; document.querySelectorAll('.planche').forEach(x => x.remove()); p.className = 'planche'; p.style.cssText = 'position:fixed;inset:0;margin:auto;max-width:100%;max-height:100%;z-index:9;background:#000'; document.body.append(p); return [k, n, J.x | 0, J.z | 0];
};
