'use strict';
// Sur ecran tactile : menus en grands boutons avec fleches, et invitation a tourner le telephone.
const MOB = { cle: '', debout: false };
const FL = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M15.500 3.500 7 12l8.500 8.500"/></svg>';
function menuMobile() {
  const z = document.getElementById('menu'), titre = etat.ecran === 'titre', m = R.saisie ? null : titre ? menuTitre() : etat.ecran === 'jeu' && etat.pause && !etat.fige ? menuPause() : null;
  const cle = m ? (titre ? 't' : 'p') + m.map(c => c[0]).join('|') : ''; if (cle === MOB.cle) return; MOB.cle = cle; z.hidden = !m; if (!m) return;
  z.className = titre ? 'titre' : 'pause'; z.replaceChildren(); if (!titre) { const h = document.createElement('h2'); h.textContent = 'Pause'; z.append(h); }
  const fait = (nom, v) => () => { premier(); const c = (etat.ecran === 'titre' ? menuTitre() : menuPause()).find(x => x[0] === nom); if (c) { Son.joue('etoile', .7); c[1](v); } };
  const bouton = (cl, dedans, nom, v, dit) => { const b = document.createElement('button'); b.className = cl; if (dit) { b.innerHTML = dedans; b.setAttribute('aria-label', dit); } else b.textContent = dedans; b.onclick = fait(nom, v); return b; };
  m.forEach((c, i) => {
    const son = c[0].startsWith('Son'), petit = titre && (son || i >= m.length - 3 && !c[2]);
    if (!c[2] || son) { z.append(bouton(petit ? 'petit' : i === 0 ? 'fort' : 'plein', c[0], c[0], 0)); return; }
    const r = document.createElement('div'); r.className = 'choix'; r.append(bouton('fleche', FL, c[0], -1, 'Choix précédent'), bouton('milieu', c[0], c[0], 0), bouton('fleche droite', FL, c[0], 1, 'Choix suivant')); z.append(r);
  });
  if (titre && m.length > 4 && !m[1][2]) z.classList.add('reprise'); // Continuer et Nouvelle partie cote a cote
}
function tourneMobile() {
  const d = innerHeight > innerWidth; if (d === MOB.debout) return; MOB.debout = d; document.body.classList.toggle('debout', d); if (d && etat.ecran === 'jeu' && !etat.pause && !R.client) etat.pause = true;
}
if (document.getElementById('bascule')) {
  const e = document.documentElement, b = document.getElementById('bascule'); b.hidden = !(e.requestFullscreen && screen.orientation && screen.orientation.lock);
  b.onclick = async () => { try { await e.requestFullscreen(); await screen.orientation.lock('landscape'); } catch (x) { b.hidden = true; } };
}
if (document.getElementById('plein')) {
  const e = document.documentElement, b = document.getElementById('plein'), ici = () => document.fullscreenElement || document.webkitFullscreenElement, suit = () => { b.classList.toggle('oui', !!ici()); b.setAttribute('aria-label', ici() ? 'Quitter le plein écran' : 'Plein écran'); taille(); };
  if (matchMedia('(display-mode: standalone)').matches || matchMedia('(display-mode: fullscreen)').matches || navigator.standalone) b.style.display = 'none'; // deja lance comme une application
  b.onclick = async () => {
    const va = e.requestFullscreen || e.webkitRequestFullscreen; if (!va) { PWA.aide(true); return; }
    try { if (ici()) { MOB.refus = true; await (document.exitFullscreen || document.webkitExitFullscreen).call(document); } else { await va.call(e); await screen.orientation.lock('landscape'); } } catch (x) { /* verrouillage refuse : sans gravite */ }
  };
  addEventListener('fullscreenchange', suit); addEventListener('webkitfullscreenchange', suit);
}
// Accueil : le fond remplit l'ecran quelle que soit sa forme ; le logo se place seul dans l'espace libre, jamais sous le menu.
const ACC = { cle: '' };
function accueil() {
  const f = document.getElementById('fond'), l = document.getElementById('logo'); if (!f || !l) return; const on = etat.ecran === 'titre', m = document.getElementById('menu'), r = TACT && on && !m.hidden ? m.getBoundingClientRect() : null, c = cv.getBoundingClientRect(), k = [on, innerWidth, innerHeight, r && r.left, c.left, c.width, l.naturalWidth].map(v => Math.round(+v || 0)).join(); if (k === ACC.cle) return; ACC.cle = k;
  f.hidden = l.hidden = !on; if (!on || !l.naturalWidth) return; const p = l.naturalHeight / l.naturalWidth; let g, d, h, y;
  if (TACT) { const s = getComputedStyle(document.getElementById('plein')), b = parseFloat(s.left) + (s.display === 'none' ? 0 : 58); g = Math.max(12, b || 12); d = (r ? r.left : innerWidth * .5) - 18; h = innerHeight * .62; y = innerHeight * .06; } else { g = c.left + c.width * .0375; d = c.left + c.width * .4625; h = c.height * .4; y = c.top + c.height * .03; }
  const w = Math.max(60, Math.min(d - g, h / p)); l.style.width = `${Math.round(w)}px`; l.style.left = `${Math.round((g + d - w) / 2)}px`; l.style.top = `${Math.round(y)}px`;
}
