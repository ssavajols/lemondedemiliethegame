// Joue la version a partager dans Edge sans fenetre, en temps reel, ouverte par file:// comme un double-clic.
// Usage : node essai_web.js "robot=1&carte=ciel" 20 nom   -> sonde/web_<nom>_k.png + bilan
const { spawn } = require('child_process'), fs = require('fs'), path = require('path');
const [req = 'robot=1', sec = '20', nom = 'essai', port = '9333', touches = ''] = process.argv.slice(2), O = './Outils/sonde';
const edge = ['C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', 'C:/Program Files/Microsoft/Edge/Application/msedge.exe'].find(f => fs.existsSync(f));
const dodo = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  const p = spawn(edge, ['--headless=new', '--mute-audio', '--autoplay-policy=no-user-gesture-required', `--remote-debugging-port=${port}`, `--user-data-dir=${O}/edge_${nom}`, '--window-size=1280,720', 'about:blank'], { stdio: 'ignore' });
  try {
    let t; for (let k = 0; k < 40 && !t; k++) { await dodo(250); try { t = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(x => x.type === 'page'); } catch { } }
    const ws = new WebSocket(t.webSocketDebuggerUrl); await new Promise(r => { ws.onopen = r; }); let id = 0; const att = {}, err = new Set();
    ws.onmessage = e => {
      const m = JSON.parse(e.data); if (m.id) return att[m.id](m.result || m.error);
      if (m.method === 'Runtime.exceptionThrown') err.add('EXCEPTION ' + (m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text).slice(0, 200));
      if (m.method === 'Log.entryAdded' && m.params.entry.level === 'error') err.add(`${m.params.entry.text} ${m.params.entry.url || ''}`.slice(0, 200));
    };
    const cmd = (method, params = {}) => new Promise(r => { att[++id] = r; ws.send(JSON.stringify({ id, method, params })); });
    const js = async x => (await cmd('Runtime.evaluate', { expression: x, returnByValue: true })).result?.value;
    for (const d of ['Runtime', 'Log', 'Page']) await cmd(d + '.enable'); if (process.env.TACTILE) { await cmd('Emulation.setDeviceMetricsOverride', { width: +(process.env.TACTILE.split('x')[1] ? process.env.TACTILE.split('x')[0] : 844), height: +(process.env.TACTILE.split('x')[1] || 390), deviceScaleFactor: 2, mobile: true }); await cmd('Emulation.setTouchEmulationEnabled', { enabled: true, maxTouchPoints: 5 }); }
    await cmd('Page.navigate', { url: `file:///${process.env.RACINE || './Partage/LeMondeDEmilie_navigateur'}/index.html?${req}` }); await dodo(1500);
    await js('window.__n=0;(function f(){__n++;requestAnimationFrame(f)})();window.__d=performance.now()');
    const presse = async (code, ms) => { await cmd('Input.dispatchKeyEvent', { type: 'rawKeyDown', code, key: code }); await dodo(ms); await cmd('Input.dispatchKeyEvent', { type: 'keyUp', code, key: code }); };
    if (touches) for (const x of touches.split(',')) { const [c, ms] = x.split(':'); if (c === 'js') { await js(ms); await dodo(1500); continue; } if (c === 'photo') { const q = await cmd('Page.captureScreenshot', { format: 'png' }); fs.writeFileSync(path.join(O, `web_${nom}_p${ms}.png`), Buffer.from(q.data, 'base64')); continue; } if (c === 'doigts') { const l = ms ? ms.split('+').map((q, i) => { const [x, y] = q.split('/'); return { x: +x, y: +y, id: i }; }) : []; await cmd('Input.dispatchTouchEvent', { type: l.length ? (globalThis.__p ? 'touchMove' : 'touchStart') : 'touchEnd', touchPoints: l }); globalThis.__p = l.length; await dodo(350); continue; } if (c === 'tiens') { for (const y of ms.split('+')) await cmd('Input.dispatchKeyEvent', { type: 'rawKeyDown', code: y, key: y }); await dodo(420); continue; } if (c === 'lache') { for (const y of ms.split('+')) await cmd('Input.dispatchKeyEvent', { type: 'keyUp', code: y, key: y }); continue; } await presse(c, +ms); await dodo(120); }
    const n = 6; for (let k = 0; k < n; k++) { await dodo(sec * 1000 / n); const c = await cmd('Page.captureScreenshot', { format: 'png' }); fs.writeFileSync(path.join(O, `web_${nom}_${k}.png`), Buffer.from(c.data, 'base64')); }
    console.log(nom, await js(`JSON.stringify({ips:Math.round(__n*1000/(performance.now()-__d)),ecran:EMILIE.etat.ecran,x:EMILIE.J&&Math.round(EMILIE.J.x),journal:EMILIE.JOURNAL.slice(-6)})`)); console.log('erreurs :', [...err].slice(0, 12)); ws.close();
  } catch (e) { console.log('ECHEC', e.message); } finally { p.kill(); }
  await dodo(500); process.exit(0);
})();
