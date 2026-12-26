'use strict';
// QR code, version 4 et correction M : 33 x 33 cases, 62 caracteres au plus. Renvoie un SVG avec sa marge blanche.
function qrSvg(texte) {
  const N = 33, o = [...new TextEncoder().encode(texte)]; if (o.length > 62) return ''; const b = [], met = (v, n) => { for (let i = n - 1; i >= 0; i--) b.push(v >> i & 1); };
  met(4, 4); met(o.length, 8); o.forEach(x => met(x, 8)); met(0, Math.min(4, 512 - b.length)); while (b.length % 8) b.push(0); const d = []; for (let i = 0; i < b.length; i += 8) d.push(parseInt(b.slice(i, i + 8).join(''), 2)); for (let i = 0; d.length < 64; i++) d.push(i % 2 ? 0x11 : 0xec);
  const E = [], G = []; for (let i = 0, x = 1; i < 255; i++) { E[i] = x; G[x] = i; x = x << 1 ^ (x & 128 ? 0x11d : 0); } const mul = (x, y) => x && y ? E[(G[x] + G[y]) % 255] : 0;
  let g = [1]; for (let i = 0; i < 18; i++) { const n = new Array(g.length + 1).fill(0); g.forEach((c, k) => { n[k] ^= c; n[k + 1] ^= mul(c, E[i]); }); g = n; }
  const reste = m => { const r = m.concat(new Array(18).fill(0)); for (let i = 0; i < m.length; i++) { const c = r[i]; if (c) g.forEach((x, k) => { r[i + k] ^= mul(x, c); }); } return r.slice(m.length); };
  const A = [d.slice(0, 32), d.slice(32)], C2 = A.map(reste), flux = []; for (const [t, n] of [[A, 32], [C2, 18]]) for (let i = 0; i < n; i++) for (const x of t) for (let k = 7; k >= 0; k--) flux.push(x[i] >> k & 1);
  const m = Array.from({ length: N }, () => new Array(N).fill(null)), pose = (y, x, v) => { if (y >= 0 && x >= 0 && y < N && x < N) m[y][x] = v; };
  for (const [y, x] of [[0, 0], [0, N - 7], [N - 7, 0]]) for (let j = -1; j < 8; j++) for (let i = -1; i < 8; i++) { const r = Math.max(Math.abs(i - 3), Math.abs(j - 3)); pose(y + j, x + i, r === 4 || r === 2 ? 0 : 1); }
  for (let j = -2; j < 3; j++) for (let i = -2; i < 3; i++) pose(26 + j, 26 + i, Math.max(Math.abs(i), Math.abs(j)) === 1 ? 0 : 1); for (let i = 8; i < N - 8; i++) m[6][i] = m[i][6] = i % 2 ? 0 : 1;
  const forme = (q, k) => { let r = k << 10; for (let i = 14; i >= 10; i--) if (r >> i & 1) r ^= 0x537 << i - 10; const f = (k << 10 | r) ^ 0x5412, v = i => f >> i & 1; for (let i = 0; i < 6; i++) q[i][8] = v(i); q[7][8] = v(6); q[8][8] = v(7); q[8][7] = v(8); for (let i = 9; i < 15; i++) q[8][14 - i] = v(i); for (let i = 0; i < 8; i++) q[8][N - 1 - i] = v(i); for (let i = 8; i < 15; i++) q[N - 15 + i][8] = v(i); q[N - 8][8] = 1; };
  forme(m, 0); const libre = []; for (let x = N - 1, haut = true; x > 0; x -= 2, haut = !haut) { if (x === 6) x--; for (let i = 0; i < N; i++) for (const c of [x, x - 1]) { const y = haut ? N - 1 - i : i; if (m[y][c] === null) libre.push([y, c]); } }
  const M = [(y, x) => (y + x) % 2, y => y % 2, (y, x) => x % 3, (y, x) => (y + x) % 3, (y, x) => ((y >> 1) + (x / 3 | 0)) % 2, (y, x) => y * x % 2 + y * x % 3, (y, x) => (y * x % 2 + y * x % 3) % 2, (y, x) => ((y + x) % 2 + y * x % 3) % 2]; let bon = null, mini = Infinity;
  M.forEach((f, k) => { // garde le masque le plus regulier
    const q = m.map(l => l.slice()); libre.forEach(([y, x], i) => { q[y][x] = (flux[i] || 0) ^ (f(y, x) ? 0 : 1); }); forme(q, k); let s = 0; for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { if (x > 3 && [1, 2, 3, 4].every(i => q[y][x - i] === q[y][x])) s += 2; if (y > 3 && [1, 2, 3, 4].every(i => q[y - i][x] === q[y][x])) s += 2; if (x && y && q[y][x] === q[y - 1][x] && q[y][x] === q[y][x - 1] && q[y][x] === q[y - 1][x - 1]) s += 3; }
    if (s < mini) { mini = s; bon = q; }
  });
  let c = ''; bon.forEach((l, y) => l.forEach((v, x) => { if (v) c += `M${x + 4} ${y + 4}h1v1h-1z`; })); return `<svg viewBox="0 0 41 41" shape-rendering="crispEdges" role="img" aria-label="QR code pour rejoindre la partie"><path fill="#fff" d="M0 0h41v41H0z"/><path fill="#180e1e" d="${c}"/></svg>`;
}
