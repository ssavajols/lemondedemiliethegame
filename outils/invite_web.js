// Partie en ligne complete entre deux navigateurs sans fenetre. Usage : node essai_ligne.js http://ip:8095 carte secondes [port]
const { spawn } = require('child_process'), fs = require('fs'), O = './Outils/sonde';
const [url, carte = 'nuit', sec = '60', port = '9700'] = process.argv.slice(2), dodo = ms => new Promise(r => setTimeout(r, ms));
const edge = ['C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', 'C:/Program Files/Microsoft/Edge/Application/msedge.exe'].find(f => fs.existsSync(f)), procs = [];
async function page(nom, po, req) {
  const p = spawn(edge, ['--headless=new', '--mute-audio', `--remote-debugging-port=${po}`, `--user-data-dir=${O}/edge_${nom}_${po}`, '--window-size=1280,720', 'about:blank'], { stdio: 'ignore' }); procs.push(p);
  let t; for (let k = 0; k < 80 && !t; k++) { await dodo(250); try { t = (await (await fetch(`http://127.0.0.1:${po}/json`)).json()).find(x => x.type === 'page'); } catch { } }
  const ws = new WebSocket(t.webSocketDebuggerUrl); await new Promise(r => { ws.onopen = r; }); let id = 0; const att = {}, err = new Set();
  ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id) return att[m.id](m.result || m.error); if (m.method === 'Runtime.exceptionThrown') err.add((m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text).slice(0, 300)); if (m.method === 'Log.entryAdded' && m.params.entry.level === 'error') err.add(`${m.params.entry.text} ${m.params.entry.url || ''}`.slice(0, 200)); };
  const cmd = (method, params = {}) => new Promise(r => { att[++id] = r; ws.send(JSON.stringify({ id, method, params })); }); for (const d of ['Runtime', 'Log', 'Page']) await cmd(d + '.enable');
  await cmd('Page.navigate', { url: `${url}/index.html?${req}` }); await dodo(2500);
  const js = async x => { const r = await cmd('Runtime.evaluate', { expression: x, returnByValue: true, awaitPromise: true }); return r.exceptionDetails ? 'ERR ' + r.exceptionDetails.exception?.description : r.result?.value; };
  return { err, js, touche: (code, bas) => cmd('Input.dispatchKeyEvent', { type: bas ? 'rawKeyDown' : 'keyUp', code, key: code }), photo: async n => { const q = await cmd('Page.captureScreenshot', { format: 'png' }); fs.writeFileSync(`${O}/ligne_${n}.png`, Buffer.from(q.data, 'base64')); } };
}
(async () => { // un invite web qui joue tout seul. node invite_web.js <url> <code> <secondes> <port>
  const g = await page('invite', +port, 'muet=1&robot=1'); try { await g.js(`EMILIE.R.ouvre();document.getElementById('lcle').value='${carte}';EMILIE.R.appelle()`);
    for (let k = 0; k < +sec; k += 4) { await dodo(4000); console.log(await g.js("JSON.stringify({pair:EMILIE.R.pair,ecran:EMILIE.etat.ecran,carte:EMILIE.C&&EMILIE.C.id,mot:document.getElementById('lmot').textContent,J:EMILIE.J&&[EMILIE.J.x|0,EMILIE.J.z|0],K:EMILIE.K&&[EMILIE.K.J.x|0,EMILIE.K.J.z|0],ens:EMILIE.ens&&EMILIE.ens.length})")); if (k === 20) await g.photo('invite_web'); } console.log('erreurs', JSON.stringify([...g.err])); } finally { procs.forEach(p => p.kill()); process.exit(0); } })();