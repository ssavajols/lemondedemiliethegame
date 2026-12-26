// ---- Ajout du jeu : demarrage sans reseau et fichiers compresses. Place avant le service worker d'Epic, qui garde deja les donnees du jeu ;
// ici on garde en plus la page elle-meme (liste ecrite par Outils/paquet_web_unreal.py), et chaque version garde sa propre copie.
const EM_VERSION = '@VERSION@', EM_PAGE = new Set(@LISTE@), EM_BASE = new URL('./', self.location.href), EM_CACHE = 'emilie-unreal:' + EM_VERSION, emReseau = self.fetch.bind(self);
self.addEventListener('install', (e) => e.waitUntil((async () => { const c = await caches.open(EM_CACHE); await Promise.all([...EM_PAGE].map(async (p) => { const r = await emReseau(new URL(p, EM_BASE).href, { cache: 'reload' }); if (!r.ok) throw new Error(p + ' : ' + r.status); await c.put(new URL(p, EM_BASE).href, r); })); })()));
self.addEventListener('activate', (e) => e.waitUntil((async () => { for (const n of await caches.keys()) if (n.startsWith('emilie-unreal:') && n !== EM_CACHE) await caches.delete(n); })()));
self.fetch = async (q, o) => {
  const u = new URL(q instanceof Request ? q.url : String(q), EM_BASE); let p = u.origin === EM_BASE.origin && u.pathname.startsWith(EM_BASE.pathname) ? u.pathname.slice(EM_BASE.pathname.length) : null; if (p === '') p = 'index.html';
  if (p === null || !EM_PAGE.has(p)) return emReseau(q, o);
  try { const r = await emReseau(q, o); if (r.status < 500) return r; throw new Error(String(r.status)); }
  catch (e) { const r = await (await caches.open(EM_CACHE)).match(new URL(p, EM_BASE).href); if (r) return r; throw e; }
};
// ---- service worker d'Epic Games, un seul changement : un morceau marque "gz" est decompresse a l'arrivee