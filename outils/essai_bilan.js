// Photographie les lettres dans l'affichage, le mot complet et l'ecran de fin de niveau. Usage : node essai_bilan.js port [duo] [LxH] -> sonde/bilan_<k>.jpg
const { spawn } = require('child_process'), fs = require('fs'), O = './Outils/sonde';
const [port = '9510', duo = '', taille = '1280x720'] = process.argv.slice(2), [L, H] = taille.split('x').map(Number), tact = L < 1000;
const edge = ['C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', 'C:/Program Files/Microsoft/Edge/Application/msedge.exe'].find(f => fs.existsSync(f)), dodo = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  const p = spawn(edge, ['--headless=new', '--mute-audio', '--autoplay-policy=no-user-gesture-required', `--remote-debugging-port=${port}`, `--user-data-dir=${O}/edge_pose_${port}`, `--window-size=${L},${H}`, 'about:blank'], { stdio: 'ignore' });
  try {
    let t; for (let k = 0; k < 60 && !t; k++) { await dodo(250); try { t = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(x => x.type === 'page'); } catch { } }
    const ws = new WebSocket(t.webSocketDebuggerUrl); await new Promise(r => { ws.onopen = r; }); let id = 0; const att = {}, err = new Set();
    ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id) return att[m.id](m.result || m.error); if (m.method === 'Runtime.exceptionThrown') err.add((m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text).slice(0, 300)); };
    const cmd = (method, params = {}) => new Promise(r => { att[++id] = r; ws.send(JSON.stringify({ id, method, params })); }), js = async x => { const r = await cmd('Runtime.evaluate', { expression: x, returnByValue: true }); if (r.exceptionDetails) err.add(x.slice(0, 60) + ' -> ' + r.exceptionDetails.exception?.description); return r.result?.value; };
    for (const d of ['Runtime', 'Page']) await cmd(d + '.enable'); await cmd('Emulation.setDeviceMetricsOverride', { width: L, height: H, deviceScaleFactor: tact ? 2 : 1, mobile: tact }); if (tact) await cmd('Emulation.setTouchEmulationEnabled', { enabled: true, maxTouchPoints: 5 });
    let n = 0; const photo = async () => { const f = await cmd('Page.captureScreenshot', { format: 'jpeg', quality: 88 }); fs.writeFileSync(`${O}/bilan_${port}_${n++}.jpg`, Buffer.from(f.data, 'base64')); };
    await cmd('Page.navigate', { url: `file:///./Web/index.html${duo ? '?duo=1' : ''}` }); await dodo(1800);
    await js(`P.duo = ${duo ? 1 : 0}; D.cartes.forEach(c => { c.intro = null; c.cines = []; }); demarre('boutique')`); await dodo(3000);
    await js('titre = 0; J.x = C.lettres[0][0] - 60; J.z = C.lettres[0][1] - 74; if (K) { K.J.x = J.x - 40; K.J.z = J.z; } ens = []; P.mot = 5; cam.x = lim(J.x, 320, C.largeur - 320); cam.z = camZ()'); await dodo(350); await photo();
    await js('P.mot = 62; prendLettre(0)'); await dodo(1100); await photo();
    await js("P.etoiles = 190; P.nt = 215; P.tps = 247; finNiveau('NIVEAU 1 TERMINÉ', 'port')"); await dodo(1500); await photo(); await dodo(3500); await photo();
    await js("P.mot = 11; P.etoiles = 70; etat.ecran = 'jeu'; finNiveau('NIVEAU 1 TERMINÉ', 'port')"); await dodo(300); await js('etat.t = 9'); await dodo(200); await photo();
    console.log('max', await js('P.max'), 'sauvegarde', await js("localStorage.getItem('emilie_mot')"), 'erreurs', [...err]); ws.close();
  } catch (e) { console.log('ECHEC', e.message); } finally { p.kill(); }
  await dodo(400); process.exit(0);
})();
