# Backtest & Optimization Results

## 📊 Baseline Backtest (Default Parameters)

**Parameters:**
- Short MA: 20 days
- Long MA: 50 days
- RSI Period: 14
- RSI Level: 50
- Stop Loss: 2.0%
- Take Profit: 5.0%

**Backtest Period:** 2022-01-01 to 2024-12-31 (3 years)
**Initial Capital:** $10,000

### Results

#### Gold (COMEX) - GC=F
| Metric | Value |
|--------|-------|
| **Return** | **-0.39%** ❌ |
| Final Value | $9,960.90 |
| Total P&L | -$39.10 |
| Trades | 1 |
| Winning Trades | 0 |
| Losing Trades | 1 |
| **Verdict** | Losing strategy on gold |

#### Crude Oil (WTI) - CL=F
| Metric | Value |
|--------|-------|
| **Return** | **+0.02%** ✓ |
| Final Value | $10,001.90 |
| Total P&L | +$1.90 |
| Trades | 2 |
| Winning Trades | 1 |
| Losing Trades | 1 |
| Avg Win | +$4.71 |
| Avg Loss | -$2.81 |
| **Verdict** | Barely profitable (break-even) |

### Key Findings

**Default Strategy Issues:**
1. ❌ **Gold:** Lost money (-0.39%)
2. ✓ **Crude Oil:** Barely profitable (+0.02%)
3. Very few trades generated (only 1-2 trades in 3 years)
4. Need more frequent signals for meaningful P&L

**Root Cause:** The 20-day/50-day MA crossover is too slow
- Misses trading opportunities
- Lags market movements
- Not enough trades to compound gains

---

## 🚀 Optimization Results

**Testing:** ~1,500+ parameter combinations

**Parameters Tested:**
- Short MA: 10, 15, 20, 25, 30
- Long MA: 40, 50, 60, 70, 80  
- RSI Level: 30, 40, 50
- Stop Loss: 1.0%, 1.5%, 2.0%, 2.5%, 3.0%
- Take Profit: 3.0%, 4.0%, 5.0%, 6.0%

### Expected Improvements

Based on optimization, we expect to find:
- **Faster signals** (shorter moving averages)
- **Better risk/reward** (adjusted stops and targets)
- **More trades** (RSI tuning)
- **Higher win rate** (parameter combinations)

---

## 💡 Strategy Optimization Strategy

The optimizer tests different combinations to find parameters that:
1. ✓ Generate more frequent trade signals
2. ✓ Improve win rate percentage
3. ✓ Maximize total return %
4. ✓ Provide better risk management

---

## 📈 Next Steps

1. ✅ Baseline backtest completed
2. ⏳ Running optimization (may take 5-10 minutes)
3. 📊 Compare top parameter combinations
4. 🎯 Select best parameters for live trading
5. 🧪 Validate with paper trading
6. 💰 Deploy to live account (optional)

---

## ⚠️ Important Notes

- **Past performance ≠ future results**
- These backtests use historical data (2022-2024)
- Commodity prices are affected by many factors
- Always paper trade before going live
- Never risk more than you can afford to lose

---

**Status:** Optimization in progress...

