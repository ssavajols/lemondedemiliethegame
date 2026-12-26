// Joue la version a partager dans Edge sans fenetre, en temps reel, ouverte par file:// comme un double-clic.
// Usage : node essai_web.js "robot=1&carte=ciel" 20 nom   -> sonde/web_<nom>_k.png + bilan
const { spawn } = require('child_process'), fs = require('fs'), path = require('path');
const [req = 'robot=1', sec = '20', nom = 'essai', port = '9333', touches = ''] = process.argv.slice(2), O = './Outils/sonde';
const edge = ['C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', 'C:/Program Files/Microsoft/Edge/Application/msedge.exe'].find(f => fs.existsSync(f));
const dodo = ms => new Promise(r => setTimeout(r, ms));
(async () => {
  const p = spawn(edge, ['--headless=new', '--mute-audio', '--autoplay-policy=no-user-gesture-required', `--remote-debugging-port=${port}`, `--user-data-dir=${O}/edge_pose_${port}`, '--window-size=1280,720', 'about:blank'], { stdio: 'ignore' });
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
    for (const d of ['Runtime', 'Log', 'Page']) await cmd(d + '.enable');
    await cmd('Page.navigate', { url: `file:///./Web/index.html?${req}` }); await dodo(1500);
    await js('window.__n=0;(function f(){__n++;requestAnimationFrame(f)})();window.__d=performance.now()');
    const presse = async (code, ms) => { await cmd('Input.dispatchKeyEvent', { type: 'rawKeyDown', code, key: code }); await dodo(ms); await cmd('Input.dispatchKeyEvent', { type: 'keyUp', code, key: code }); };
    // pose Emilie a l'arret au milieu de chaque plateforme et de chaque sol, et photographie ses pieds
    await presse('Enter', 80); await dodo(2500); await js("D.cartes.forEach(c=>{c.cines=[];c.intro=null})"); const bilan = [];
    for (const c of nom.split('+')) {
      await js(`cine=null;ouvreCarte('${c}')`); await dodo(2500);
      const n = await js(`ens=[];prises=[];C.boss=null;C.fin=null;titre=0;window.Q0=[...C.plats.map(p=>[(p[0]+p[1])/2,hP(p,(p[0]+p[1])/2)]),...C.sols.filter(s=>s[2]-s[0]<1700).map(s=>[(s[0]+s[2])/2,(s[1]+s[3])/2])].filter(q=>q[1]>20);Q0.length`);
      for (let k = 0; k < n; k++) {
        await js(`J.x=Q0[${k}][0];J.z=Q0[${k}][1]+2;J.vx=J.vz=0;J.sol=false;J.dort=0;J.choc=0;J.invul=0;cam.x=lim(J.x,320,C.largeur-320);cam.z=camZ()`); await dodo(330);
        const v = await js(`(()=>{const r=cv.getBoundingClientRect(),e=r.width/640;return [r.left+X(J.x)*e,r.top+Y(J.z)*e,e,J.z-Q0[${k}][1],J.sol]})()`);
        const f = await cmd('Page.captureScreenshot', { format: 'png', clip: { x: Math.max(0, v[0] - 60 * v[2]), y: Math.max(0, v[1] - 50 * v[2]), width: 120 * v[2], height: 80 * v[2], scale: 1 } });
        fs.writeFileSync(path.join(O, 'pose', `${c}_${String(k).padStart(2, '0')}.png`), Buffer.from(f.data, 'base64')); if (Math.abs(v[3]) > 1 || !v[4]) bilan.push([c, k, +v[3].toFixed(1), v[4]]);
      }
    }
    console.log(nom, 'ecarts :', JSON.stringify(bilan), [...err].slice(0, 5)); ws.close();
  } catch (e) { console.log('ECHEC', e.message); } finally { p.kill(); }
  await dodo(500); process.exit(0);
})();


