// Page de liaison de la version PC : reseau.js (inchange) croit parler au jeu web ; ici, chaque variable du jeu vient d'Unreal ou y repart, en listes de nombres.
// Unreal -> page : ETAT([...]) quand il est l'hote, MOI(...) quand il est l'invite. Page -> Unreal : console.log('#nature,nombres...').
const L = 640, H = 360, lim = (v, a, b) => v < a ? a : v > b ? b : v, mel = (a, b, k) => a + (b - a) * k, alea = (a, b) => a + Math.random() * (b - a);
const CLES = { gauche: 1, droite: 1, haut: 1, bas: 1, saut: 1, tir: 1, ok: 1, pause: 1, bloc: 1 }, touches = new Set(), breves = new Set();
const etat = { ecran: 'titre', temps: 0, t: 0, sel: 0, pause: false }, P = { etoiles: 0, coeurs: 5, max: 5, dif: 0, mot: 0, motT: 0, duo: 0 }, D = { cartes: TAB.cartes, suites: TAB.suites }, JOURNAL = [];
let C = null, J = null, K = null, cam = { x: 320, z: 180 }, ens = [], tirs = [], balles = [], fx = [], amb = [], prises = [], boss = null, gel = 0, secousse = 0, titre = 0, fondu = 0, cine = null, bravo = null, moi = 0;
const G = Object.fromEntries(TAB.en.map((n, i) => [n, { i }])), BO = Object.fromEntries(TAB.boss.map((n, i) => [n, { i }])), ECR = ['titre', 'cine', 'jeu', 'bravo', 'fin'], BG = ['boule', 'note', 'cube', 'anneau', 'feuille', 'onde'], PG = ['etoile', 'coeur', 'cube', 'lettre'];
const ETB = ['attend', 'annonce', 'mord', 'queue', 'coince', 'aspire', 'souffle', 'tir', 'coeur', 'charge', 'freine', 'sonne', 'pied'], OR3 = ['#fff6c8', '#ffd032', '#ff9a28'], INFOS = ['L\'autre joueur est là !', 'L\'autre joueur est parti', 'L\'hôte a quitté la partie.', 'La connexion a été coupée.'];
const dire = (...a) => console.log('#' + a.map(v => { v = +v; return Number.isFinite(v) && Math.abs(v) < 1e7 ? Math.round(v * 100) / 100 : 0; }).join(',')), dit = m => console.log('@' + m);
window.onerror = m => dit('erreur ' + m); addEventListener('unhandledrejection', e => dit('erreur ' + (e.reason && e.reason.message)));
const image = () => Promise.resolve(), fichiersCarte = () => [], poseCarte = c => { C = c; places.clear(); };
const Son = { joue(n, v = 1) { const i = TAB.sons.indexOf(n); if (i >= 0) dire(5, 4, i, v, 0); }, musique(n) { dire(5, 5, TAB.mus.indexOf(n), 0, 0); }, dit() { }, tais() { } };
const eclat = (x, z, n) => dire(5, 1, x, z, lim(+n || 0, 0, 30)), poussiere = (x, z, n) => dire(5, 2, x, z, lim(+n || 0, 0, 30)), dodo = (x, z) => dire(5, 3, x, z, 0);
R.toast = s => { const i = INFOS.indexOf(s); if (i >= 0) dire(6, i); }; R.deux = () => { };

// ---- Unreal est l'hote : ses nombres deviennent les objets du jeu web, puis reseau.js envoie la photo
const slots = {}, echos = []; let nid = 0, seq = 0;
const ident = (k, i, x, g, t) => { const s = slots[k + i], n = Date.now(); if (s && s.g === g && n - s.n < 300 && Math.abs(x - s.x) < 150 && t >= s.t - .01) { s.x = x; s.t = t; s.n = n; return s.id; } slots[k + i] = { id: ++nid, x, g, t, n }; return nid; };
function ETAT(v) {
  if (!R.hote) return; let p = 0; const f = () => v[p++] / 100, b = () => v[p++] !== 0, e = () => Math.round(v[p++] / 100);
  etat.ecran = ECR[e()] || 'titre'; const c = TAB.cartes[e()]; if (c !== C) { C = c; } etat.temps = f(); etat.t = f(); etat.pause = b(); P.etoiles = e(); P.coeurs = e(); P.max = e(); P.dif = e(); P.mot = e(); P.motT = f();
  const plan = e(), tp = f(), tenu = f(), ne = e(), nt = e(), tps = f(); fondu = f(); titre = f(); secousse = f(); gel = f(); cam.x = f(); cam.z = f(); R.echo = echos[e() % 256] || 0;
  const jou = () => ({ x: f(), z: f(), vx: f(), vz: f(), sens: f(), sol: b(), invul: f(), lance: f(), choc: f(), t: f(), inv: b(), dort: f(), triple: f(), vise: f(), appel: f() }); J = jou();
  const deux = b(), kc = e(), k = jou(); K = deux ? { J: k, coeurs: kc } : null; let n;
  ens = []; for (n = e(); n > 0; n--) { const i = e(), g = TAB.en[e()], o = { g, x: f(), z: f(), sens: f(), t: f(), eclair: f(), dodo: f(), vx: f(), anim: f(), part: f(), a: f() / 57.2958 }; o.nn = ident('e', i, o.x, g, 0); ens.push(o); }
  tirs = []; for (n = e(); n > 0; n--) { const i = e(), o = { x: f(), z: f(), t: f(), b: C.perso === 'grillon' }; o.nn = ident('t', i, o.x, 0, o.t); tirs.push(o); }
  const bz = []; balles = []; for (n = e(); n > 0; n--) { const i = e(), g = BG[e()], s = TAB.sprites[e()], o = { g, x: f(), z: f(), vx: f(), t: f() }; if (s && s !== g) o.s = s; if (s === 'chaussebal' || s === 'glacon') bz.push(o); o.nn = ident('b', i, o.x, g, o.t); balles.push(o); }
  prises = []; for (n = e(); n > 0; n--) { const i = e(), g = e(), o = { g: PG[Math.min(g, 3)], x: f(), z: f(), t: etat.temps + i }; if (g > 2) o.k = g - 3; o.nn = 100000 + i; prises.push(o); }
  boss = null; if (b()) { const q = { g: TAB.boss[e()], x: f(), z: f(), sens: f(), e: ETB[e()], t: f(), te: f(), fini: f(), eclair: f(), feuilles: e(), v: f(), vm: f(), cloches: [] }; for (n = e(); n > 0; n--) q.cloches.push({ x: f(), z: q.z + 212, t: f(), repos: f() }); boss = q; for (const o of bz) o.omb = q.z; }
  for (n = e(); n > 0; n--) { const t = e(), a = f(), z = f(), w = f(), m = e(); if (t === 1) R.evts.push(['e', a | 0, z | 0, w, OR3, m]); else if (t === 2) R.evts.push(['p', a | 0, z | 0, w, m]); else if (t === 3) R.evts.push(['d', a, z, m]); else if (t === 4) R.evts.push(['s', TAB.sons[a], z, 1, m]); else if (t === 5) R.evts.push(['m', TAB.mus[a] || '', m]); }
  if (R.evts.length > 160) R.evts.splice(0, R.evts.length - 160);
  cine = null; if (etat.ecran === 'cine') for (const s in TAB.suites) { const q = TAB.suites[s]; if (plan >= q.p0 && plan < q.p0 + q.length) cine = { nom: s, i: plan - q.p0, t: tp, tenu }; }
  bravo = etat.ecran === 'bravo' ? { t: C.bravo, s: C.niveau, ne, nt, mot: P.mot, tps: Math.round(tps), v: P.max, vers: '' } : null;
  if (R.pair && R.dc && R.dc.bufferedAmount < 65536) R.dis([0, R.photo()]);
}

// ---- Unreal est l'invite : reseau.js lisse les photos ; la position devinee vit dans Unreal, seules les corrections lui sont envoyees
let gen = 0, sx = 0, sz = 0, tete = null; const places = new Map(), jeuWeb = R.jeu.bind(R);
R.jeu = m => {
  if (R.hote) { if (m[0] === 1) { seq = (seq + 1) % 256; echos[seq] = +m[2] || 0; dire(3, m[1] & 1023, seq); } else if (m[0] === 2) { R.pret = String(m[1]); dire(4, TAB.cartes.findIndex(c => c.id === R.pret)); } return; }
  const p = R.p, x = p && p.x, z = p && p.z; jeuWeb(m); if (p && R.p === p) { sx += p.x - x; sz += p.z - z; }
};
function MOI(m, g, x, z, sol, ax, az) {
  if (!R.client || !R.pair) return; const n = Math.round(performance.now()); R.dis([1, Math.round(m / 100) & 511, n]); const s = R.tampon[R.tampon.length - 1];
  const libre = etat.ecran === 'jeu' && !etat.pause && C && K && s && s.K && C.mode === 'pied' && s.c === C.id, q = libre && lisJ(s.K.slice(1));
  if (!libre || q.dort || q.choc > 0 || s.f[3] > 0 || s.bo) { R.p = null; return; }
  if (!R.p) { R.p = { ...q }; R.hist = []; gen = gen % 9000 + 1; sx = sz = 0; tete = q; return; }
  if (g / 100 !== gen) return; R.p.x = x / 100 + sx - ax / 100; R.p.z = z / 100 + sz - az / 100; R.p.sol = !!sol; R.hist.push([n, R.p.x, R.p.z]); if (R.hist.length > 90) R.hist.shift();
}
const place = p => { const k = `${p.g}${p.x},${p.z}`; if (!places.has(k)) places.set(k, places.size); return places.get(k); };
function montre() {
  R.peint(performance.now()); const e = R.charge || !C && etat.ecran !== 'titre' ? 5 : etat.ecran === 'charge' ? 5 : ECR.indexOf(etat.ecran), c = C ? TAB.cartes.indexOf(C) : 0, su = cine && TAB.suites[cine.nom], b = bravo || {};
  const jou = o => o ? JO.map(k => o[k]) : JO.map(() => 0), r = [2, e, c, performance.now() - R.vu > 1500, etat.temps % 90000, etat.t, etat.pause, P.etoiles, P.coeurs, lim(+P.max || 5, 1, 12), P.dif ? 1 : 0, P.mot & 63, P.motT, su ? su.p0 + lim(cine.i | 0, 0, su.length - 1) : -1, cine ? cine.t : 0, cine ? cine.tenu : 0, b.ne, b.nt, b.tps, fondu, titre, secousse, cam.x, cam.z, !!J, ...jou(J)];
  const g = R.p ? gen : 0; r.push(!!K, K ? K.coeurs : 0, g, sx, sz, ...jou(g && tete ? tete : K && K.J)); if (g && K) { const q = lisJ((R.tampon[R.tampon.length - 1].K || [0]).slice(1)); r.push(q.invul, q.lance, q.triple, q.appel); } else r.push(0, 0, 0, 0);
  const l = (t, n, f) => { t = (t || []).slice(0, n); r.push(t.length); for (const o of t) r.push(...f(o)); };
  l(ens, 40, o => [G[o.g].i, o.x, o.z, o.sens, o.t % 1000, o.eclair, o.dodo, o.vx, o.anim, o.part, (o.a || 0) * 57.2958 % 36000]); l(tirs, 36, o => [o.x, o.z, o.t]);
  l(balles.filter(o => BG.includes(o.g)), 20, o => [BG.indexOf(o.g), Math.max(0, TAB.numeros[o.s || o.g] || 0), o.x, o.z, o.vx, o.t]); l(prises.filter(o => PG.includes(o.g)), 110, o => [place(o) % 110, o.g === 'lettre' ? 3 + lim(o.k | 0, 0, 5) : PG.indexOf(o.g), o.x, o.z]);
  r.push(!!boss); if (boss) { r.push(BO[boss.g].i, boss.x, boss.z, boss.sens, Math.max(0, ETB.indexOf(boss.e)), boss.t, boss.te, boss.fini, boss.eclair, lim(boss.feuilles | 0, 0, 6), boss.v, Math.max(1, +boss.vm || 1)); const q = (boss.cloches || []).slice(0, 3); r.push(q.length); for (const o of q) r.push(o.x, o.t, o.repos); }
  dire(...r);
}
let avantS = ''; const statut = () => { const s = [1, R.role === 'hote' ? 1 : R.role === 'invite' ? 2 : 0, R.pair, R.saisie], k = s.join(); if (k !== avantS) { avantS = k; dire(...s); } };
setInterval(() => { statut(); if (R.client && R.pair) montre(); }, 16);

// ---- appels d'Unreal
function ouvrir() { R.ouvre(); statut(); const f = document.getElementById('lcreer'); if (f.offsetParent) f.focus(); }
function valider() { const f = document.activeElement; if (f && f.tagName === 'BUTTON') f.click(); }
function essai(c) { R.ouvre(); const q = i => document.getElementById(i); if (c === 'HOTE') { q('lcreer').click(); const t = setInterval(() => { if (R.court && R.rv && R.rv.ws.readyState === 1) { clearInterval(t); setTimeout(() => dit('code ' + R.court), 400); } }, 200); } else { q('lcle').value = c; R.appelle(); } } // essais automatiques seulement
dit('page');
