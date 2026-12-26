'use strict';
// Installation sur l'ecran d'accueil et telechargement du jeu pour jouer sans connexion.
const PWA = {
  app: matchMedia('(display-mode: standalone)').matches || matchMedia('(display-mode: fullscreen)').matches || navigator.standalone === true, ios: 'standalone' in navigator, demande: null, reg: null, etat: '', fait: 0, total: 0,
  b: document.getElementById('pwa'), texte: document.querySelector('#pwa span'),
  peint() {
    const pc = this.total ? Math.min(99, Math.floor(this.fait / this.total * 100)) : 0, manuel = this.ios || /Android/.test(navigator.userAgent) && !('onbeforeinstallprompt' in window);
    const t = this.etat === 'charge' ? `Téléchargement : ${pc} %` : this.etat === 'pause' ? `En pause à ${pc} % : reprendre` : this.etat === 'plein' ? 'Mémoire pleine : réessayer' : this.etat === 'pret' ? 'Prêt sans connexion' : !this.app && this.reg && (this.demande || manuel) ? 'Installer le jeu' : '';
    this.b.hidden = !t; this.texte.textContent = t; this.b.style.setProperty('--p', this.etat === 'charge' || this.etat === 'pause' ? `${pc}%` : '0%'); this.b.classList.toggle('info', !!this.etat);
  },
  async clic() {
    if (this.etat === 'pause' || this.etat === 'plein') { this.telecharge(); return; } if (this.etat) return;
    if (!this.demande) { this.aide(true); return; } const d = this.demande; this.demande = null; d.prompt(); const r = await d.userChoice; if (r.outcome === 'accepted') this.telecharge(); this.peint();
  },
  aide(oui) { document.getElementById('aide').hidden = !oui; document.getElementById(this.ios ? 'aandroid' : 'aios').hidden = true; },
  demandeEtat() { return new Promise((r, non) => { const c = new MessageChannel(), t = setTimeout(() => non(new Error('muet')), 20000); c.port1.onmessage = e => { clearTimeout(t); r(e.data); }; this.reg.active.postMessage('etat', [c.port2]); }); },
  async telecharge() {
    if (!this.reg || this.actif) return; this.actif = true; const avant = this.etat;
    try {
      let s = await this.demandeEtat(); if (!s.total) return; if (!s.manque.length) { if (avant) this.fini(); return; }
      if (!navigator.serviceWorker.controller) await new Promise(r => navigator.serviceWorker.addEventListener('controllerchange', r, { once: true })); if (navigator.storage && navigator.storage.persist) navigator.storage.persist().catch(() => {});
      this.etat = 'charge'; this.total = s.total;
      for (let essai = 0; s.manque.length && essai < 3; essai++) {
        const f = s.manque.slice(); this.fait = s.total - f.reduce((n, x) => n + x[1], 0); this.peint(); let faute = null;
        await Promise.all(Array.from({ length: 4 }, async () => { while (f.length && !faute) { const [p, n] = f.shift(); try { const r = await fetch(p); if (!r.ok) throw new Error(p); await r.arrayBuffer(); this.fait += n; this.peint(); } catch (e) { faute = e; } } }));
        if (faute) throw faute; s = await this.demandeEtat();
      }
      if (s.manque.length) throw new Error('incomplet'); this.fini();
    } catch (e) {
      let plein = false; try { const q = await navigator.storage.estimate(); plein = q.quota - q.usage < 5e6; } catch (x) { /* inconnu */ } this.etat = plein ? 'plein' : 'pause'; this.peint();
    } finally { this.actif = false; }
  },
  fini() { this.etat = 'pret'; this.peint(); setTimeout(() => { if (this.etat === 'pret') { this.etat = ''; this.peint(); } }, 6000); },
  async debut() {
    this.b.onclick = () => this.clic(); document.getElementById('afermer').onclick = () => this.aide(false);
    addEventListener('beforeinstallprompt', e => { e.preventDefault(); this.demande = e; this.peint(); }); addEventListener('appinstalled', () => { this.demande = null; this.telecharge(); this.peint(); }); addEventListener('online', () => { if (this.etat === 'pause') this.telecharge(); });
    if (!('serviceWorker' in navigator) || !location.protocol.startsWith('http')) return; // zip ouvert depuis le disque, ou adresse sans https
    try { await navigator.serviceWorker.register('sw.js'); this.reg = await navigator.serviceWorker.ready; if (!(await this.demandeEtat()).total) { this.reg = null; return; } } catch (e) { return; }
    this.peint(); if (this.app) this.telecharge(); // installe : le jeu entier se telecharge tout seul
  },
};
PWA.debut();
