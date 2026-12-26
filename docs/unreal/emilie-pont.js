'use strict';
// Le panneau du jeu en ligne, dans un cadre pose sur le jeu Unreal. Le jeu l'appelle par le module PontWeb (C++), le cadre repond par console.log.
(() => {
  const file = [], code = new TextEncoder(); let cadre = null, voulu = false;
  const PETIT = 'position:fixed;left:0;top:0;width:8px;height:8px;border:0;opacity:0;pointer-events:none;z-index:50', GRAND = 'position:fixed;inset:0;width:100%;height:100%;border:0;z-index:2147483000';
  const jeu = () => document.getElementById('canvas');
  // une fenetre du navigateur ne doit pas envoyer au jeu les touches tapees dans le panneau, et inversement : le focus suit le panneau
  globalThis.emiliePont = {
    recu(m) { m = String(m).replace(/\n/g, ' '); if (m.startsWith('#2,')) { const k = file.length - 1; if (k >= 0 && file[k].startsWith('#2,')) { file[k] = m; return; } } if (file.length < 400) file.push(m); },
    async charge() {
      if (cadre) return; cadre = document.createElement('iframe'); cadre.title = 'Jouer en ligne'; cadre.allow = 'gamepad; clipboard-write'; cadre.style.cssText = PETIT;
      try { const h = await (await fetch('pont.html')).text(); cadre.srcdoc = h.replace('<head>', '<head><script>console.log=(...a)=>parent.emiliePont.recu(a.join(" "));<\/script>'); document.body.append(cadre); if (voulu) this.montre(true); }
      catch (e) { cadre = null; file.push('@erreur page de liaison : ' + e.message); }
    },
    appelle(js) { try { cadre && cadre.contentWindow && cadre.contentWindow.eval(js); } catch (e) { file.push('@erreur ' + e.message); } },
    montre(g) { voulu = g; if (!cadre) return; cadre.style.cssText = g ? GRAND : PETIT; if (g) { if (document.pointerLockElement) document.exitPointerLock(); cadre.contentWindow && cadre.contentWindow.focus(); } else if (jeu()) jeu().focus(); },
    vide(max) { if (!file.length) return new Uint8Array(0); let t = ''; while (file.length && (t.length + file[0].length) * 3 < max) t += file.shift() + '\n'; if (!t) { file.shift(); return new Uint8Array(0); } return code.encode(t); },
  };
})();