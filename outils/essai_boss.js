// Photographie chaque boss dans chacun de ses etats, avec la zone qui se touche (contour bleu). Usage : node essai_boss.js [port] [carte,...] [sanszone]
const { spawn } = require('child_process'), fs = require('fs'), O = './Outils/sonde';
const port = process.argv[2] || '9500', cartes = (process.argv[3] || 'nuit,ville,ecole,bal,caverne').split(','), zone = !process.argv[4], dodo = ms => new Promise(r => setTimeout(r, ms));
const edge = ['C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', 'C:/Program Files/Microsoft/Edge/Application/msedge.exe'].find(f => fs.existsSync(f));
(async () => {
  const p = spawn(edge, ['--headless=new', '--mute-audio', `--remote-debugging-port=${port}`, `--user-data-dir=${O}/edge_boss_${port}`, '--window-size=1280,720', 'about:blank'], { stdio: 'ignore' });
  try {
    let t; for (let k = 0; k < 40 && !t; k++) { await dodo(250); try { t = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(x => x.type === 'page'); } catch { } }
    const ws = new WebSocket(t.webSocketDebuggerUrl); await new Promise(r => { ws.onopen = r; }); let id = 0; const att = {}; ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id) att[m.id](m.result || m.error); };
    const cmd = (method, params = {}) => new Promise(r => { att[++id] = r; ws.send(JSON.stringify({ id, method, params })); }), js = async x => { const r = await cmd('Runtime.evaluate', { expression: x, returnByValue: true }); return r.exceptionDetails ? 'ERR ' + (r.exceptionDetails.exception?.description || '') : r.result?.value; };
    await cmd('Page.enable'); await cmd('Page.navigate', { url: 'file:///./Web/index.html?robot=1' }); await dodo(2000);
    await js(`window.requestAnimationFrame=()=>0;muet=true;window.zoneB=()=>{const o=[];for(let x=-240;x<240;x+=4)for(let z=0;z<240;z+=4)if(toucheBoss({x:boss.x+x,z:boss.z+z,vx:460,vz:0}))o.push([x,z]);cx.fillStyle='#30c0ff50';for(const [x,z] of o)cx.fillRect(X(boss.x+x),Y(boss.z+z),4,4);return o.length}`);
    for (const c of cartes) {
      await js(`va('${c}')`); await dodo(2500); const vus = {}; let n = 0;
      await js(`cinesVues=new Set(['boss']);etat.ecran='jeu';cine=null;ens=[];J.x=C.boss.entree+30;J.z=solA(J.x)+2;entreeBoss();titre=0;cam.x=C.boss.arene+400;boss.v=boss.vm=999;P.coeurs=99`);
      for (let k = 0; k < 900 && n < 9; k++) {
        const e = await js(`(()=>{for(let i=0;i<4;i++){J.invul=9;pas(1/60);} return boss?boss.e+(fragile(boss)?'!':'')+(boss.t>.35?'.':''):''})()`); if (!e || e.startsWith('ERR')) { console.log(c, e); break; }
        if (!e.endsWith('.') || vus[e]) continue; vus[e] = 1; await js(`rendu();${zone && e.includes('!') ? 'zoneB()' : '0'}`); const q = await cmd('Page.captureScreenshot', { format: 'jpeg', quality: 85 }); fs.writeFileSync(`${O}/boss_${c}_${n++}.jpg`, Buffer.from(q.data, 'base64'));
      }
      console.log(c, Object.keys(vus).join(' '));
    }
  } catch (e) { console.log('ECHEC', e.stack); } finally { p.kill(); } await dodo(300); process.exit(0);
})();
