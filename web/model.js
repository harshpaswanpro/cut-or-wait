// The same rules as in src/sheet/model.py. A test checks that both give equal results.
export class Luck {
  constructor(s) { this.s = Math.imul(s, 2654435761) >>> 0 }
  u() { this.s = (this.s + 0x6D2B79F5) >>> 0; let t = this.s; t = Math.imul(t ^ t >>> 15, t | 1) >>> 0; t = (t ^ t + (Math.imul(t ^ t >>> 7, t | 61) >>> 0)) >>> 0; return ((t ^ t >>> 14) >>> 0) / 4294967296 }
  between(a, b) { return a + Math.floor(this.u() * (b - a + 1)) }
}
export function newOrders(c, r, day, number) {
  let k = 0, p = r.u(); const end = Math.exp(-c.orders), out = []; while (p > end) { k++; p *= r.u() }
  for (let i = 0; i < k; i++) { const n = r.between(...c.pieces), a = 10 * r.between(c.long[0] / 10, c.long[1] / 10), b = 10 * r.between(c.short[0] / 10, c.short[1] / 10); out.push({ id: number + i, n, a: Math.max(a, b), b: Math.min(a, b), due: day + r.between(...c.due) }) } return out
}
export function place(c, orders, lengths) {
  const parts = orders.flatMap(o => Array.from({ length: o.n }, () => [o.a, o.b, o.id])).sort((p, q) => q[0] - p[0] || q[1] - p[1] || p[2] - q[2]), sheets = [...lengths].sort((a, b) => a - b).map(length => ({ length, fresh: false, cols: [], parts: [] }))
  for (const [a, b, id] of parts) {
    let s = null, col = null; for (const q of sheets) { col = q.cols.find(k => a <= k[1] && k[2] + b <= c.height); if (!col) { const x = q.cols.reduce((t, k) => t + k[1] + c.gap, 0); if (x + a <= q.length) { col = [x, a, 0]; q.cols.push(col) } } if (col) { s = q; break } }
    if (!s) { col = [0, a, 0]; s = { length: c.length, fresh: true, cols: [col], parts: [] }; sheets.push(s) } s.parts.push({ x: col[0], y: col[2], a, b, id }); col[2] += b + c.gap
  } return sheets.filter(s => s.parts.length)
}
export const area = parts => parts.reduce((t, p) => t + p.a * p.b, 0) / 1e6
export function cut(c, keep, queue, shelf) {
  const sheets = place(c, queue, keep ? shelf : []), left = [...shelf], h = c.height / 1000; let bought = 0, waste = 0
  for (const s of sheets) { if (s.fresh) bought += s.length / 1000 * h; else left.splice(left.indexOf(s.length), 1); let rest = s.length - Math.max(...s.parts.map(p => p.x + p.a)) - c.gap; if (!(keep && rest >= c.smallest)) rest = 0; else left.push(rest); s.rest = rest; waste += (s.length - rest) / 1000 * h - area(s.parts) }
  left.sort((a, b) => b - a); waste += left.slice(c.shelf).reduce((t, x) => t + x, 0) / 1000 * h; return { sheets, shelf: left.slice(0, c.shelf), bought, waste }
}
// one week for the game: go[i] says if you cut on day i. Everything left is cut on the last day.
export function week(c, keep, days, go) {
  let queue = [], shelf = [], waste = 0, late = 0, sheets = 0; days.forEach((d, i) => { queue.push(...d); if (queue.length && (go[i] || i === days.length - 1)) { const r = cut(c, keep, queue, shelf); shelf = r.shelf; waste += r.waste; sheets += r.sheets.length; for (const o of queue) late += Math.max(0, i - o.due); queue = [] } })
  return { waste, late, sheets, cost: waste * c.steel * (1 - c.scrap) + late * c.late + sheets * c.setup }
}
export function bestWeek(c, keep, days) { let b = null; for (let m = 0; m < 1 << (days.length - 1); m++) { const w = week(c, keep, days, days.map((_, i) => m >> i & 1)); if (!b || w.cost < b.cost) b = w } return b }
export const weekOf = (c, seed, n = 6) => { const r = new Luck(seed), out = []; let k = 0; for (let d = 0; d < n; d++) { const o = newOrders(c, r, d, k); k += o.length; out.push(o) } return out }
