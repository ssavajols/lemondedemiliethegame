// Combat du Grincheux joue sans affichage par trois joueurs simules. Usage : node essai_grincheux.js
// fonce = ne tire que sur lui ; dessous = va sous la cloche la plus proche de lui ; cloches = robot du jeu
const fs = require('fs'), src = fs.readFileSync('./Outils/simule.js', 'utf8');
const base = src.slice(src.indexOf('const rien'), src.indexOf('const tic')), vm = require('vm'), W = './Web/';
const ancien = process.argv[3], lit = (f, e) => fs.readFileSync(ancien && f === W + 'jeu.js' ? ancien : f, e);
const dif = process.argv[2] || '0', B = new Function('fs', 'vm', 'W', 'dif', 'setTimeout', 'clearTimeout', 'setImmediate', base + ';return g;')({ readFileSync: lit }, vm, W, dif, setTimeout, clearTimeout, setImmediate);
(async () => {
  await new Promise(r => setTimeout(r, 200)); const js = x => vm.runInContext(x, B);
  for (const mode of ['fonce', 'dessous', 'cloches']) {
    js(`va('caverne')`); while (js(`etat.ecran==='charge'||!C||C.id!=='caverne'`)) await new Promise(r => setImmediate(r));
    js(`cinesVues=new Set(['boss']);etat.ecran='jeu';cine=null;ens=[];J.x=C.boss.entree+30;J.z=solA(J.x)+2;entreeBoss();var robot0=typeof robot0==='undefined'?robot:robot0;`);
    if (mode !== 'cloches') js(`robot=function(){for(const k in T)T[k]=false;if(!boss)return;T.tir=true;const c=${mode === 'dessous'} && boss.e!=='sonne'&&boss.cloches.filter(q=>!q.repos&&q.x<boss.x).pop(),d=c?c.x:Math.max(C.boss.arene+60,boss.x-150);T.droite=J.x<d-12;T.gauche=J.x>d+12;if(!T.droite&&!T.gauche){if(c)T.haut=true;else if(J.sens<0)T.droite=true;}}`); else js(`robot=robot0`);
    let n = 0, coups = 0; while (n < 60 * 180 && js(`!!boss&&!boss.fini`)) { js(`P.coeurs=5;J.dort=0;pas(1/60)`); coups += 5 - js(`P.coeurs`); n++; }
    console.log(mode.padEnd(8), js(`boss&&!boss.fini`) ? 'PAS VAINCU en 180 s, vie ' + js(`boss.v+'/'+boss.vm+' boss a '+Math.round(boss.x-C.boss.arene)`) : 'vaincu en ' + Math.round(n / 60) + ' s', '| coups recus', coups);
  }
  process.exit(0);
})().catch(e => { console.log('ERREUR', e.stack); process.exit(1); });
