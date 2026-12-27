// Sharpe strategy (Gemini-reviewed): vol-scaling + drawdown cap + fee penalty
export function signals(prices: number[], fee = 0.001, targetVol = 0.12, maxDd = 0.08): number[] {
  const rets = prices.slice(1).map((p, i) => Math.log(p / prices[i]));
  let pos = 0, peak = 1, equity = 1; const out: number[] = [];
  rets.forEach((r, i) => {
    const w = rets.slice(Math.max(0, i - 20), i + 1);
    const mean = w.reduce((a, b) => a + b, 0) / w.length;
    const vol = Math.sqrt(w.reduce((a, b) => a + (b - mean) ** 2, 0) / w.length) * Math.sqrt(252) || targetVol;
    const trend = rets.slice(Math.max(0, i - 10), i + 1).reduce((a, b) => a + b, 0);
    const regime = vol > 0.35 ? 0.4 : 1;
    let desired = Math.max(-1, Math.min(1, trend * 8)) * Math.min(1, targetVol / vol) * regime;
    if (Math.abs(desired - pos) * fee > 0.0008) desired = pos;
    equity *= 1 + pos * r - Math.abs(desired - pos) * fee; peak = Math.max(peak, equity);
    if (equity / peak - 1 < -maxDd) desired = 0;
    pos = desired; out.push(Math.round(pos * 1e4) / 1e4);
  });
  return out;
}
console.log(signals(Array.from({ length: 120 }, (_, i) => 100 * 1.001 ** i * (1 + 0.01 * Math.sin(i / 5)))).slice(-10));
