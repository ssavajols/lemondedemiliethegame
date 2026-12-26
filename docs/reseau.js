'use strict';
// Coop en ligne. L'hote fait tourner la partie et envoie 30 photos par seconde ; l'invite envoie ses commandes et dessine.
// Liaison directe entre les deux navigateurs (WebRTC, chiffree) : celui qui cree la partie est l'hote. Rien ne passe par un serveur de jeu ;
// l'autre joueur tape un code de 5 lettres, un service public de rendez-vous (PeerJS) transmet la demande de connexion, puis il est quitte.
// Si ce service est en panne, deux codes longs s'echangent par message. Un service STUN public dit seulement a chaque appareil quelle est son adresse Internet.
const R = {
  hote: false, client: false, saisie: false, predit: false, possible: typeof RTCPeerConnection !== 'undefined', stun: ['stun:stun.l.google.com:19302', 'stun:stun.cloudflare.com:3478'], rendezvous: 'wss://0.peerjs.com/peerjs', court: '', rv: null, tr: 0, site: 'https://sylvainlabs.github.io/lemondedemiliethegame/', panne: false, auto: false, depuis: 0, role: '', pc: null, dc: null, essais: 0, pair: false, code: '', evts: [], file: [], masque: 0, echo: 0, pret: '', attendu: 0, der: 0,
  tampon: [], ecart: null, carte: '', charge: false, p: null, hist: [], garde: 0, dernier: 0, vu: 0,

  // ---- commun
  touches: () => Object.keys(CLES),
  libelle() { return !this.hote && !this.client ? 'Jouer en ligne' : this.pair ? 'En ligne : à deux' : `En ligne : code ${this.court || '...'}`; },
  dis(m) { const d = this.dc; if (d && d.readyState === 'open') try { d.send(typeof m === 'string' ? m : JSON.stringify(m)); } catch (e) { /* ferme entre-temps */ } },
  q: id => document.getElementById(id),
  mot(s) { const e = this.q('lmot'); if (e) e.textContent = s; },
  ouvre() { this.saisie = true; this.q('ligne').hidden = false; touches.clear(); if (!this.role) { this.q('lcle').value = ''; this.mot(navigator.onLine ? '' : 'Tu es hors connexion. Il faut Internet pour jouer en ligne.'); } this.panneau(); },
  ferme() { this.q('ligne').hidden = true; this.saisie = false; touches.clear(); breves.clear(); },
  panneau() {
    const q = this.q, h = this.role === 'hote', i = this.role === 'invite'; q('lform').hidden = !!this.role; q('lsalon').hidden = !this.role; q('lsecours').hidden = !this.panne; q('lcourt').hidden = !h || this.pair || this.panne; q('lgrand').textContent = this.court || '.....'; if (this.court !== q('lqr').dataset.code) { q('lqr').dataset.code = this.court; q('lqr').innerHTML = this.court ? qrSvg(this.site + '#' + this.court) : ''; }
    q('lechange').hidden = !this.role || this.pair || (h ? !this.panne : this.auto); q('lhote').hidden = !h; q('lrefait').hidden = !(i && this.refuse); q('lquitter').textContent = h ? 'Arrêter la partie en ligne' : 'Annuler';
    q('lconsigne').textContent = h ? '1. Envoie ce long code à l\'autre joueur' : 'Envoie cette réponse à l\'hôte. La partie se lance dès qu\'il l\'a collée.'; q('lcode').value = this.code || 'Préparation...'; q('lcopier').disabled = q('lpartager').disabled = !this.code; q('lpartager').hidden = !navigator.share;
  },
  async copie() { const c = this.q('lcode'); let ok = false; try { await navigator.clipboard.writeText(c.value); ok = true; } catch (e) { c.focus(); c.select(); c.setSelectionRange(0, 9999); try { ok = document.execCommand('copy'); } catch (x) { /* refuse */ } } this.mot(ok ? 'Copié. Colle-le dans un message à l\'autre joueur.' : 'Sélectionne le texte et copie-le.'); },
  branche() {
    const q = this.q, entree = (e, f) => q(e).addEventListener('keydown', x => { if (x.key === 'Enter') f(); }); if (!q('ligne')) { this.possible = false; return; }
    q('lcreer').onclick = () => this.cree(); q('lrejoindre').onclick = () => this.appelle(); entree('lcle', () => this.appelle()); q('lcle').addEventListener('input', () => { const e = q('lcle'); e.value = e.value.toUpperCase().replace(/[^A-Z]/g, '').slice(0, 5); if (e.value.length === 5) this.appelle(); });
    q('lmdph').addEventListener('input', () => { if (this.role === 'hote') this.v = cle(q('lmdph').value, this.sel); }); q('lreessaie').onclick = () => this.prouve(q('lmdp2').value); entree('lmdp2', () => this.prouve(q('lmdp2').value)); q('lfermer').onclick = () => this.ferme(); q('lquitter').onclick = () => { this.quitte(); this.panneau(); };
    q('lrejoindre2').onclick = () => this.rejoint(); q('lcopier').onclick = () => this.copie(); q('lpartager').onclick = () => navigator.share({ text: this.code }).catch(() => {}); q('lcode').onclick = () => q('lcode').select(); q('lreponse').addEventListener('input', () => this.recoit()); q('lrelier').onclick = () => this.recoit(true);
    const scanne = () => { const m = /^#([A-Z]{5})$/i.exec(location.hash); if (!m) return; history.replaceState(null, '', location.pathname + location.search); if (this.role) return; this.ouvre(); q('lcle').value = m[1].toUpperCase(); this.appelle(); }; addEventListener('hashchange', scanne); addEventListener('DOMContentLoaded', scanne); // arrivee par le QR code
    q('ligne').addEventListener('keydown', e => { e.stopPropagation(); if (e.key === 'Escape') this.ferme(); }); addEventListener('pagehide', () => this.coupe());
  },

  // ---- rendez-vous par code court : transmet la demande de connexion et la reponse, rien d'autre
  raccroche() { const r = this.rv; this.rv = null; clearTimeout(this.tr); if (r) { clearInterval(r.bat); clearTimeout(r.fin); clearTimeout(r.vide); try { r.ws.close(); } catch (e) { /* deja ferme */ } } },
  compose(id, recu, perdu) {
    this.raccroche(); const r = { dis: (type, dst, sdp) => { if (r.ws.readyState === 1) r.ws.send(JSON.stringify({ type, dst, payload: { type: 'data', connectionId: 'dc_' + hasard(), label: 'jeu', reliable: true, serialization: 'json', sdp: { type: sdp.type, sdp: sdp.sdp } } })); } }; this.rv = r;
    r.ws = new WebSocket(`${this.rendezvous}?key=peerjs&id=${id}&token=${hasard()}&version=1.5.4`); r.bat = setInterval(() => { if (r.ws.readyState === 1) r.ws.send('{"type":"HEARTBEAT"}'); }, 5000);
    r.ws.onmessage = e => { if (this.rv !== r) return; let m; try { m = JSON.parse(e.data); } catch (x) { return; } if (m && m.type) recu(m.type, String(m.src || ''), m.payload && m.payload.sdp ? String(m.payload.sdp.sdp || '') : ''); }; r.ws.onclose = () => { if (this.rv === r) { this.raccroche(); perdu(); } }; return r;
  },
  attends() { // l'hote se tient joignable sous son code jusqu'a l'arrivee de l'autre joueur
    if (this.role !== 'hote' || this.pair) return; if (!this.court) this.court = Array.from(crypto.getRandomValues(new Uint8Array(5)), x => 'ABCDEFGHJKLMNPQRSTUVWXYZ'[x % 24]).join('');
    const r = this.compose('emilie-' + this.court, async (t, de, sdp) => {
      if (t === 'OPEN') { this.panne = false; this.mot('En attente de ton ami...'); this.panneau(); return; } if (t === 'ID-TAKEN') { this.court = ''; this.attends(); this.panneau(); return; }
      if (t !== 'OFFER' || !de || !sdp || this.dc || Date.now() - this.depuis < 12000) return; this.depuis = Date.now(); this.mot('Un joueur se connecte...');
      const pc = this.liaison(); pc.ondatachannel = e => { if (this.pc === pc && !this.dc) this.canal(e.channel); };
      try { await pc.setRemoteDescription({ type: 'offer', sdp }); await pc.setLocalDescription(await pc.createAnswer()); await this.adresses(pc); if (this.pc === pc && this.rv === r) r.dis('ANSWER', de, pc.localDescription); } catch (e) { if (this.pc === pc) { this.coupe(); this.depuis = 0; } }
    }, () => { if (this.role !== 'hote' || this.pair) return; const neuf = !this.panne; this.panne = true; this.mot('Le code ne marche pas pour le moment, nouvel essai...'); if (neuf) this.invite(true); this.tr = setTimeout(() => this.attends(), 4000); });
  },
  async appelle() { // l'autre joueur tape le code
    const c = this.q('lcle').value.toUpperCase(); if (this.role) return; if (!/^[A-Z]{5}$/.test(c)) { this.mot('Le code a 5 lettres.'); return; }
    const fini = s => { this.quitte(); this.mot(s); }, a = 'emilie-' + c; this.role = 'invite'; this.auto = true; this.secret = ''; const pc = this.liaison(); this.mot('Recherche de la partie...'); this.panneau(); this.canal(pc.createDataChannel('jeu'));
    try { await pc.setLocalDescription(await pc.createOffer()); await this.adresses(pc); } catch (e) { if (this.pc === pc) fini('La liaison directe ne marche pas dans ce navigateur.'); return; } if (this.pc !== pc) return;
    const r = this.compose('emilie-' + hasard(), async (t, de, sdp) => {
      if (t === 'OPEN') r.dis('OFFER', a, pc.localDescription); else if (t === 'EXPIRE') fini('Aucune partie avec ce code. Vérifie les lettres avec ton ami.');
      else if (t === 'ANSWER' && de === a && pc.signalingState === 'have-local-offer') { this.mot('Connexion...'); try { await pc.setRemoteDescription({ type: 'answer', sdp }); } catch (e) { if (this.pc === pc) fini('Connexion impossible. Réessaie.'); } }
    }, () => { if (this.dc && this.dc.readyState === 'open') return; this.panne = true; fini('Le code ne marche pas pour le moment. Réessaie, ou passe par un message.'); });
    r.fin = setTimeout(() => { if (this.rv === r) fini(pc.signalingState === 'stable' ? 'Liaison directe impossible : un des deux réseaux la bloque. Essayez sur le même Wi-Fi ou en changeant de réseau.' : 'Pas de réponse. Le jeu de ton ami doit rester ouvert à l\'écran.'); }, 25000); r.vide = setTimeout(() => { if (this.rv === r && pc.signalingState === 'have-local-offer') fini('Pas de réponse. Vérifie le code ; le jeu de ton ami doit rester ouvert à l\'écran.'); }, 9000);
  },

  // ---- secours, deux codes longs a coller : adresses, cles de liaison et empreinte, sans le mot de passe
  emballe(sdp, sorte) {
    const v = r => (r.exec(sdp) || ['', ''])[1], fp = v(/a=fingerprint:sha-256 ([\dA-F:]+)/i).split(':').map(x => String.fromCharCode(parseInt(x, 16))).join(''), ad = [];
    for (const m of sdp.matchAll(/a=candidate:\S+ 1 udp \d+ (\S+) (\d+) typ (host|srflx)/gi)) { const x = `${m[3][0]},${m[1]},${m[2]}`; if (!ad.includes(x) && ad.length < 12) ad.push(x); }
    const c = btoa([v(/a=ice-ufrag:(\S+)/), v(/a=ice-pwd:(\S+)/), btoa(fp), ad.join(';')].join('|')).replace(/\+/g, '-').replace(/\//g, '_').replace(/=/g, ''); return `E1${sorte}${sha256(c).slice(0, 6)}${c}`;
  },
  deballe(texte, sorte) { // rend la description de l'autre joueur, ou rien si le code est incomplet ou modifie
    for (const s of [texte, texte.replace(/\s+/g, '')]) for (const m of s.matchAll(new RegExp(`E1${sorte}([0-9a-f]{6})([\\w-]{60,3000})`, 'g'))) {
      if (sha256(m[2]).slice(0, 6) !== m[1]) continue; let p; try { p = atob(m[2].replace(/-/g, '+').replace(/_/g, '/')).split('|'); p[2] = Array.from(atob(p[2]), x => x.charCodeAt(0).toString(16).padStart(2, '0').toUpperCase()).join(':'); } catch (e) { continue; }
      if (p.length !== 4 || !/^[\w+/]{4,256}$/.test(p[0]) || !/^[\w+/]{22,256}$/.test(p[1]) || p[2].length !== 95) continue;
      const ad = p[3].split(';').slice(0, 12).map((x, i) => { const a = /^([hs]),([\w.:-]{2,80}),(\d{1,5})$/.exec(x); return a && `a=candidate:${i + 1} 1 udp ${(a[1] === 'h' ? 2122260223 : 1686052607) - i} ${a[2]} ${a[3]} typ ${a[1] === 'h' ? 'host' : 'srflx raddr 0.0.0.0 rport 0'}`; }).filter(Boolean);
      return ['v=0', 'o=- 1 2 IN IP4 127.0.0.1', 's=-', 't=0 0', 'a=group:BUNDLE 0', 'm=application 9 UDP/DTLS/SCTP webrtc-datachannel', 'c=IN IP4 0.0.0.0', `a=ice-ufrag:${p[0]}`, `a=ice-pwd:${p[1]}`, `a=fingerprint:sha-256 ${p[2]}`, `a=setup:${sorte === 'H' ? 'actpass' : 'active'}`, 'a=mid:0', 'a=sctp-port:5000', 'a=max-message-size:262144', ...ad, ''].join('\r\n');
    } return '';
  },
  liaison() {
    this.coupe(); const pc = new RTCPeerConnection({ iceServers: this.stun.length ? [{ urls: this.stun }] : [] }); this.pc = pc; this.refuse = false;
    pc.onconnectionstatechange = () => { if (this.pc !== pc || pc.connectionState !== 'failed') return; if (this.pair) this.perdu(); else if (this.role === 'hote') { this.mot('Liaison directe impossible : un des deux réseaux la bloque. Essayez sur le même Wi-Fi ou en changeant de réseau.'); this.invite(true); } }; return pc;
  },
  async adresses(pc) { if (pc.iceGatheringState !== 'complete') await new Promise(r => { const f = () => { if (pc.iceGatheringState === 'complete') r(); }; pc.addEventListener('icegatheringstatechange', f); setTimeout(r, 4000); }); return pc.localDescription.sdp; },
  canal(dc) {
    this.dc = dc; dc.onmessage = e => { if (this.dc !== dc || typeof e.data !== 'string') return; let m; try { m = JSON.parse(e.data); } catch (x) { return; } if (Array.isArray(m)) { if (this.pair) this.jeu(m); } else if (m && m.t) this.service(m); }; dc.onclose = () => { if (this.dc === dc) this.perdu(); };
    const pret = () => { if (this.dc !== dc) return; if (this.role === 'hote') { this.essais = 0; this.defi(); setTimeout(() => { if (this.dc === dc && !this.pair) this.invite(true); }, 90000); } else this.raccroche(); }; if (dc.readyState === 'open') pret(); else dc.onopen = pret;
  },
  cree() { this.sel = hasard(); this.q('lmdph').value = ''; this.v = cle('', this.sel); this.role = 'hote'; this.hote = true; this.court = ''; this.mot(''); this.invite(); },
  async invite(garde) { // attend un joueur, par code court ou, en panne, par message
    this.depuis = 0; if (!this.panne) { this.coupe(); if (!this.rv) this.attends(); this.panneau(); return; }
    const pc = this.liaison(); this.code = ''; this.q('lreponse').value = ''; this.canal(pc.createDataChannel('jeu')); if (garde !== true) this.attends(); this.panneau();
    try { await pc.setLocalDescription(await pc.createOffer()); const s = await this.adresses(pc); if (this.pc !== pc) return; this.code = this.emballe(s, 'H'); } catch (e) { if (this.pc === pc) this.mot('La liaison directe ne marche pas dans ce navigateur.'); } this.panneau();
  },
  async rejoint() { // secours : long code colle
    const s = this.deballe(this.q('lsaisie').value, 'H'); if (!s) { this.mot('Code incomplet. Recopie le message entier.'); return; }
    this.secret = ''; this.auto = false; this.role = 'invite'; this.code = ''; const pc = this.liaison(); pc.ondatachannel = e => { if (this.pc === pc && !this.dc) this.canal(e.channel); }; this.mot(''); this.panneau();
    try { await pc.setRemoteDescription({ type: 'offer', sdp: s }); await pc.setLocalDescription(await pc.createAnswer()); const r = await this.adresses(pc); if (this.pc !== pc) return; this.code = this.emballe(r, 'R'); } catch (e) { if (this.pc === pc) { this.quitte(); this.mot('Ce code ne marche pas. Demande-en un nouveau.'); } } this.panneau();
  },
  async recoit(dit) { // l'hote colle la reponse
    const pc = this.pc; if (this.role !== 'hote' || !pc || pc.signalingState !== 'have-local-offer') return; const s = this.deballe(this.q('lreponse').value, 'R'); if (!s) { if (dit) this.mot('Réponse incomplète. Recopie le message entier.'); return; }
    this.mot('Connexion...'); try { await pc.setRemoteDescription({ type: 'answer', sdp: s }); } catch (e) { if (this.pc === pc) this.mot('Cette réponse ne correspond pas à ton code.'); }
  },

  // ---- mot de passe, verifie en direct entre les deux joueurs
  defi() { this.nonce = hasard(); this.dis({ t: 'defi', sel: this.sel, n: this.nonce, mdp: !!this.q('lmdph').value }); },
  prouve(m) { if (!this.question) return; const d = this.question; this.question = null; this.refuse = false; this.panneau(); this.dis({ t: 'preuve', p: sha256(cle(m, d.sel) + d.n) }); },
  service(m) {
    if (m.t === 'parti') { this.perdu(true); return; }
    if (this.role === 'hote') {
      if (m.t !== 'preuve' || this.pair || !this.nonce) return; const bon = m.p === sha256(this.v + this.nonce); this.nonce = '';
      if (bon) { this.dis({ t: 'la' }); this.debut(); this.mot('L\'autre joueur est là. Tu peux lancer la partie.'); this.toast('L\'autre joueur est là !'); this.ferme(); Son.joue('bravo', .5); this.panneau(); }
      else if (++this.essais >= 5) { this.dis({ t: 'non', r: 'fin' }); this.raccroche(); this.court = ''; this.mot('Trop de mauvais mots de passe. Voici un nouveau code.'); this.invite(true); } else { this.dis({ t: 'non' }); this.defi(); this.mot('L\'autre joueur s\'est trompé de mot de passe.'); }
    } else if (this.role === 'invite') {
      if (m.t === 'defi' && !this.pair) { this.question = { sel: String(m.sel), n: String(m.n) }; if (!m.mdp) this.prouve(''); else { if (!this.refuse) this.mot('Cette partie a un mot de passe.'); this.refuse = true; this.panneau(); this.q('lmdp2').value = ''; this.q('lmdp2').focus(); } }
      else if (m.t === 'non') { if (m.r === 'fin') { this.quitte(); this.mot('Trop d\'essais. Demande un nouveau code.'); } else { this.refuse = true; this.mot('Mot de passe incorrect.'); } }
      else if (m.t === 'la' && !this.pair) { this.debut(); this.client = true; this.tampon = []; this.ecart = null; this.carte = ''; this.vu = performance.now(); C = J = K = boss = null; etat.pause = false; etat.ecran = 'titre'; etat.sel = 0; this.ferme(); this.panneau(); }
    }
  },
  debut() { this.raccroche(); this.pair = true; this.masque = 0; this.file = []; this.pret = ''; this.attendu = 0; if (this.hote) P.duo = 1; },
  perdu(voulu) {
    const p = this.pair; if (this.role === 'hote') { if (p) { this.pair = false; this.seul(); this.toast('L\'autre joueur est parti'); this.mot('L\'autre joueur est parti. Il peut revenir avec le même code.'); } this.invite(); }
    else if (this.role) this.quitte(voulu ? 'L\'hôte a quitté la partie.' : 'La connexion a été coupée.');
  },
  coupe() { const pc = this.pc, dc = this.dc; if (dc && dc.readyState === 'open') this.dis({ t: 'parti' }); this.pc = this.dc = null; if (pc) setTimeout(() => pc.close(), 200); },
  quitte(mot) {
    const cl = this.client; this.raccroche(); this.coupe(); if (this.hote && this.pair) this.seul(); this.hote = this.client = this.pair = this.refuse = this.auto = false; this.role = this.code = this.court = this.secret = this.v = ''; this.question = null; this.evts = []; this.p = null; if (mot) { this.mot(mot); this.toast(mot); } else this.mot('');
    if (cl) { etat.pause = false; Son.tais(); C = J = K = boss = cine = null; etat.ecran = 'titre'; etat.t = etat.sel = 0; fondu = 1; Son.musique('boutique'); } this.panneau();
  },
  toast(s) { this.info = { s, t: performance.now() }; },
  avis() { // petits messages par-dessus le jeu
    const n = performance.now(); if (this.info && n - this.info.t < 4000) txt(this.info.s, 320, 74, 13, '#ffd032');
    if (this.client && this.pair && n - this.vu > 1500) txt('En attente de l\'hôte...', 320, 180, 18, '#ffd032'); if (this.hote && this.attendu > .4) txt('L\'autre joueur charge le niveau...', 320, 180, 16, '#ffd032');
  },

  // ---- hote
  evt(...a) { if (this.pair && this.evts.length < 80) this.evts.push([...a, moi]); },
  loin(k) { return !!(this.masque >> this.touches().indexOf(k) & 1); },
  lit() { const f = this.file; while (f.length > 3) { const a = f.shift(); f[0][0] |= a[0]; } if (f.length) [this.masque, this.echo] = f.shift(); },
  patiente(dt) { // les deux joueurs commencent la carte ensemble
    if (!this.hote || !this.pair || !C || !['jeu', 'cine', 'bravo'].includes(etat.ecran) || this.pret === C.id) { this.attendu = 0; return false; } this.attendu += dt; if (this.attendu > 25) { this.pret = C.id; return false; } return true;
  },
  deux() { const c = C; Promise.all(fichiersCarte(c).map(image)).then(() => { if (C === c && !K && J && this.pair) { K = { J: { ...J, sur: null, dort: 0, inv: J.inv, invul: 2 }, T: {}, V: {}, avant: {}, coeurs: P.max, RB: { t: 0, x: 0, bloc: 0 } }; } }); },
  seul() { K = null; P.duo = 0; this.masque = 0; },
  photo() {
    const a = v => typeof v === 'number' ? Math.round(v * 100) / 100 : v, id = o => o.nn || (o.nn = ++this.garde), pres = o => Math.abs(o.x - cam.x) < 460 && Math.abs(o.z - cam.z) < 320;
    const j = o => JO.map(k => a(o[k]) || 0), l = (t, ch) => t.filter(pres).slice(0, 60).map(o => [id(o), ...ch.map(k => a(o[k]))]);
    const s = { h: Math.round(performance.now()), a: this.echo, e: etat.ecran, c: C ? C.id : '', et: a(etat.temps), t: a(etat.t || 0), pa: !!etat.pause, P: [P.etoiles, P.coeurs, P.max, P.dif, P.mot, a(P.motT)], ev: this.evts }; this.evts = [];
    if (etat.ecran === 'cine' && cine) s.ci = [cine.nom, cine.i, a(cine.t), a(cine.tenu || 0)]; if (etat.ecran === 'bravo') s.br = bravo;
    if (J && C && etat.ecran !== 'titre') Object.assign(s, { J: j(J), K: K ? [K.coeurs, ...j(K.J)] : 0, cam: [a(cam.x), a(cam.z)], f: [a(fondu), a(titre), a(secousse), a(gel)], en: l(ens, EN), ti: l(tirs, TI), ba: l(balles, BA), pr: l(prises, PR), bo: boss ? { ...boss, k: 0, eclair: a(boss.eclair) } : 0 }); return s;
  },

  // ---- appele a chaque image
  envoie(t) { if (this.client) this.peint(performance.now()); else if (this.hote && this.pair && t - this.der > 31 && this.dc && this.dc.bufferedAmount < 65536) { this.der = t; if (etat.ecran === 'jeu' && C && J && !K) this.deux(); this.dis([0, this.photo()]); } },
  jeu(m) {
    if (this.hote) { if (m[0] === 1) this.file.push([m[1] & 1023, +m[2] || 0]); else if (m[0] === 2) this.pret = String(m[1]); return; }
    if (!this.client || m[0] !== 0) return; const s = m[1], n = performance.now(); this.vu = n; const e = n - s.h; this.ecart = this.ecart === null || e < this.ecart ? e : this.ecart + (e - this.ecart) * .002; this.tampon.push(s); if (this.tampon.length > 40) this.tampon.shift();
    if (s.K && this.p) { // la position devinee ici est ramenee doucement vers celle de l'hote
      const q = lisJ(s.K.slice(1)); let h = null; for (const x of this.hist) if (x[0] <= s.a) h = x; if (h) { const dx = q.x - h[1], dz = q.z - h[2]; if (Math.hypot(dx, dz) > 90) this.p = null; else { const k = .18; this.p.x += dx * k; if (!this.p.sol || Math.abs(dz) > 6) this.p.z += dz * k; for (const x of this.hist) { x[1] += dx * k; x[2] += dz * k; } } }
    }
    if (s.e === 'jeu' && C && s.c === C.id) for (const v of s.ev) { const f = v[0]; if (f === 'e') eclat(v[1], v[2], v[3], v[4]); else if (f === 'p') poussiere(v[1], v[2], v[3]); else if (f === 'd') dodo(v[1], v[2]); else if (f === 's' && !(v[1] === 'saut' && v[4] === 1 && this.p)) Son.joue(v[1], v[2], v[3]); }
    for (const v of s.ev) if (v[0] === 'm') Son.musique(v[1]);
  },

  // ---- invite
  pas(dt) {
    lit(); if (this.saisie) return; let m = 0; this.touches().forEach((k, i) => { if (T[k]) m |= 1 << i; }); this.cumul = (this.cumul || 0) | m; this.tic = !this.tic; if (this.tic) { this.dis([1, this.cumul, Math.round(performance.now())]); this.cumul = 0; }
    if (etat.ecran === 'titre') { etat.t = (etat.t || 0) + dt; etat.temps += dt; pasMenu(menuTitre()); fondu = 0; return; } if (etat.pause) { pasMenu(menuPause()); return; }
    fx = fx.filter(f => { f.t += dt; if (f.t > 0) { f.x += f.vx * dt; f.z += f.vz * dt; if (f.g === 'p') f.vz -= 330 * dt; } return f.t < f.d; }); if (fx.length > 260) fx.splice(0, fx.length - 260);
    const s = this.tampon[this.tampon.length - 1]; if (etat.ecran !== 'jeu' || !C || !K || !s || !s.K || C.mode !== 'pied' || s.c !== C.id) { this.p = null; return; }
    const q = lisJ(s.K.slice(1)); if (q.dort || q.choc > 0 || s.f[3] > 0 || s.bo) { this.p = null; return; } if (!this.p) { this.p = { ...q, froid: 0, appui: 0, tampon: 0, phase: 0, sur: [q.x, q.z] }; this.hist = []; }
    const gJ = J, gK = K; K = { ...gK, J: gJ }; J = this.p; moi = 1; this.predit = true; try { pasJoueur(dt); } finally { this.p = J; J = gJ; K = gK; moi = 0; this.predit = false; }
    this.hist.push([Math.round(performance.now()), this.p.x, this.p.z]); if (this.hist.length > 90) this.hist.shift();
  },
  async prepare(id) {
    const c = D.cartes.find(x => x.id === id); this.carte = id; if (!c) return; this.charge = true; P.duo = 1; const f = fichiersCarte(c); let n = 0; etat.ecran = 'charge'; etat.part = 0; Son.musique(c.musique);
    await Promise.all(f.map(x => image(x).then(() => { etat.part = ++n / f.length; }))); if (this.carte !== id || !this.client) return; poseCarte(c); fx = []; this.p = null; amb = Array.from({ length: 46 }, () => ({ x: alea(0, L), y: alea(0, H), v: alea(.4, 1), t: alea(0, 9) })); this.charge = false; this.dis([2, id]);
  },
  peint(n) { // pose dans le jeu l'etat recu, lisse entre deux photos
    const q = this.tampon; if (!q.length) return; const h = n - this.ecart - 70; while (q.length > 2 && q[1].h <= h) q.shift(); const a = q[0], b = q[1] && q[1].h > a.h ? q[1] : a, k = b === a ? 0 : lim((h - a.h) / (b.h - a.h), 0, 1), s = k > .5 ? b : a;
    if (s.e === 'titre' || s.e === 'charge' && !C) { if (s.e === 'titre' && C) { C = J = K = boss = null; this.carte = ''; Son.musique('boutique'); etat.sel = 0; } if (!this.charge) etat.ecran = 'titre'; etat.pause = false; return; }
    if (s.c && s.c !== this.carte) { this.prepare(s.c); return; } if (this.charge || !C) return;
    [P.etoiles, P.coeurs, P.max, P.dif, P.mot = 0, P.motT = 0] = s.P; etat.temps = mel(a.et, b.et, k); etat.t = s.t; if (s.pa && !etat.pause) etat.sel = 0; etat.pause = s.pa; etat.ecran = s.e; if (s.e === 'charge') { etat.part = 1; return; }
    if (s.ci) { const l = D.suites[s.ci[0]]; if (l && l[s.ci[1]]) { if (!cine || cine.nom !== s.ci[0] || cine.i !== s.ci[1]) { for (let i = 0; i < 3; i++) if (l[s.ci[1] + i]) image(`cine/${l[s.ci[1] + i].id}.jpg`); Son.dit(l[s.ci[1]].voix); } cine = { nom: s.ci[0], l, i: s.ci[1], t: s.ci[2], tenu: s.ci[3] }; } else return; } else if (cine) { cine = null; Son.tais(); }
    if (s.br) bravo = s.br; if (!s.J) return; const saute = !a.J || !b.J || a.c !== b.c, m = (u, v) => saute || Math.abs(u - v) > 120 ? (k > .5 ? v : u) : mel(u, v, k);
    const jj = (u, v) => { const x = lisJ(k > .5 ? v : u); x.x = m(u[0], v[0]); x.z = m(u[1], v[1]); return x; }; J = jj(a.J || s.J, b.J || s.J);
    if (s.K) { const u = (a.K || s.K).slice(1), v = (b.K || s.K).slice(1); K = { J: this.p || jj(u, v), T: {}, V: {}, avant: {}, coeurs: s.K[0], RB: {} }; } else K = null;
    if (a.cam && b.cam) { cam.x = m(a.cam[0], b.cam[0]); cam.z = m(a.cam[1], b.cam[1]); } [fondu, titre, secousse] = s.f; gel = 0;
    const l = (c, ch) => { const w = new Map((b[c] || []).map(o => [o[0], o])); return (a[c] || s[c]).map(o => { const r = {}, v = w.get(o[0]) || o; ch.forEach((x, i) => { r[x] = o[i + 1]; }); r.x = m(r.x, v[1 + ch.indexOf('x')]); r.z = m(r.z, v[1 + ch.indexOf('z')]); return r; }); };
    ens = l('en', EN).filter(e => G[e.g]).map(e => { e.k = G[e.g]; return e; }); tirs = l('ti', TI); balles = l('ba', BA).map(o => { if (o.omb === null) delete o.omb; return o; }); prises = l('pr', PR);
    boss = s.bo && BO[s.bo.g] ? { ...s.bo, k: BO[s.bo.g] } : null; if (boss && a.bo && b.bo) boss.x = m(a.bo.x, b.bo.x);
  },
};
const JO = ['x', 'z', 'vx', 'vz', 'sens', 'sol', 'invul', 'lance', 'choc', 't', 'inv', 'dort', 'triple', 'vise', 'appel'], EN = ['g', 'x', 'z', 'sens', 't', 'eclair', 'dodo', 'vx', 'anim', 'part', 'a'], TI = ['x', 'z', 't', 'b'], BA = ['g', 's', 'x', 'z', 'vx', 't', 'omb'], PR = ['g', 'x', 'z', 't', 'k'];
const lisJ = v => { const o = {}; JO.forEach((k, i) => { o[k] = v[i]; }); return o; };

// ---- mot de passe : jamais envoye, seulement une preuve (SHA-256 repete)
function sha256(s) {
  const b = new TextEncoder().encode(s), n = b.length, w = new Uint32Array(64), t = new Uint8Array((n + 72) >> 6 << 6), v = new DataView(t.buffer); t.set(b); t[n] = 128; v.setUint32(t.length - 4, n * 8); v.setUint32(t.length - 8, Math.floor(n / 536870912));
  const h = SHA.h.slice(), r = (x, k) => x >>> k | x << 32 - k;
  for (let p = 0; p < t.length; p += 64) {
    for (let i = 0; i < 16; i++) w[i] = v.getUint32(p + i * 4); for (let i = 16; i < 64; i++) { const x = w[i - 15], y = w[i - 2]; w[i] = w[i - 16] + (r(x, 7) ^ r(x, 18) ^ x >>> 3) + w[i - 7] + (r(y, 17) ^ r(y, 19) ^ y >>> 10) | 0; }
    let [A, B, Cc, Dd, E, Ff, Gg, Hh] = h; for (let i = 0; i < 64; i++) { const x = Hh + (r(E, 6) ^ r(E, 11) ^ r(E, 25)) + (E & Ff ^ ~E & Gg) + SHA.k[i] + w[i] | 0, y = (r(A, 2) ^ r(A, 13) ^ r(A, 22)) + (A & B ^ A & Cc ^ B & Cc) | 0; Hh = Gg; Gg = Ff; Ff = E; E = Dd + x | 0; Dd = Cc; Cc = B; B = A; A = x + y | 0; }
    [A, B, Cc, Dd, E, Ff, Gg, Hh].forEach((x, i) => { h[i] = h[i] + x | 0; });
  }
  return h.map(x => (x >>> 0).toString(16).padStart(8, '0')).join('');
}
const SHA = (() => { const h = [], k = [], f = x => (x - Math.floor(x)) * 4294967296 | 0; for (let n = 2; k.length < 64; n++) { let p = true; for (let i = 2; i * i <= n; i++) if (n % i === 0) p = false; if (p) { if (h.length < 8) h.push(f(Math.sqrt(n))); k.push(f(Math.cbrt(n))); } } return { h, k }; })();
const hasard = () => Array.from(crypto.getRandomValues(new Uint8Array(16)), x => x.toString(16).padStart(2, '0')).join('');
function cle(mdp, sel) { let x = sel + mdp; for (let i = 0; i < 3000; i++) x = sha256(x + sel); return x; }
R.branche();
