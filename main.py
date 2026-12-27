# Sharpe strategy (Gemini-reviewed): vol-scaling + drawdown cap + fee penalty
# Anti-overfit: fixed params, regime switch cuts turnover in high vol.
import math, statistics

def signals(prices, fee=0.001, target_vol=0.12, max_dd=0.08):
    rets = [math.log(prices[i] / prices[i-1]) for i in range(1, len(prices))]
    pos, peak, equity, out = 0.0, 1.0, 1.0, []
    for i, r in enumerate(rets):
        window = rets[max(0, i-20):i+1]
        vol = statistics.pstdev(window) * math.sqrt(252) if len(window) > 2 else target_vol
        trend = sum(rets[max(0, i-10):i+1])
        regime = 0.4 if vol > 0.35 else 1.0
        desired = max(-1.0, min(1.0, trend * 8)) * min(1.0, target_vol / max(vol, 1e-6)) * regime
        if abs(desired - pos) * fee > 0.0008:  # fee-aware deadband
            desired = pos
        equity *= 1 + pos * r - abs(desired - pos) * fee
        peak = max(peak, equity)
        if equity / peak - 1 < -max_dd:
            desired = 0.0
        pos = desired
        out.append(round(pos, 4))
    return out

def sharpe(rets):
    return round(statistics.mean(rets) / (statistics.pstdev(rets) or 1) * math.sqrt(252), 3) if rets else 0

if __name__ == '__main__':
    demo = [100 * (1.001 ** i) * (1 + 0.01 * math.sin(i / 5)) for i in range(120)]
    print(signals(demo)[-10:])
