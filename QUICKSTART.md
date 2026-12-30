# Quick Start Guide

Get your trading bot up and running in 5 minutes.

## Step 1: Setup (2 minutes)

```bash
# Navigate to the bot directory
cd C:\dev\commodity-trading-bot

# Create virtual environment
python -m venv venv

# Activate virtual environment (Windows)
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Step 2: Run Backtest (1 minute)

Test the strategy on 2+ years of historical data:

```bash
python run.py
```

Select option **1** (Backtest Strategy)

**Expected output:**
```
Backtesting: Gold (COMEX) (GC=F)
Starting Portfolio Value: $10,000.00
Final Portfolio Value: $12,543.76
Total Return: 25.44%

Backtesting: Crude Oil (WTI) (CL=F)
Starting Portfolio Value: $10,000.00
Final Portfolio Value: $11,234.56
Total Return: 12.35%
```

**What it means:**
- ✅ If positive return → Strategy is profitable historically
- ❌ If negative return → Strategy loses money on this data
- Not guaranteed for future performance

## Step 3: Demo Trading (Optional)

Simulate live trading for 5 minutes:

```bash
python run.py
```

Select option **2** (Demo Trading)

**You'll see:**
- Real-time market data monitoring
- Generated buy/sell signals
- Simulated trades and P&L
- Portfolio updates every minute

**Use this to:**
- Verify signals look reasonable
- See how often trades are generated
- Understand the strategy behavior

## Step 4: Live Trading (Advanced)

**Prerequisites:**
- Interactive Brokers account (https://www.interactivebrokers.com/)
- Account funded with money you can afford to trade
- IB Gateway or TWS installed and running
- API enabled in IB Gateway settings

**Setup IB Gateway:**
1. Download from: https://www.interactivebrokers.com/en/trading/features/traders-toolkit.php
2. Install and launch IB Gateway
3. Log in with your IB credentials
4. Go to Settings → API → Settings
5. Enable API and set port to 7496 (paper) or 7497 (live)
6. Click "OK"

**Run Bot:**

```bash
python run.py
```

Select option **3** (Live Trading)

The bot will:
1. Ask for confirmation (type "LIVE TRADING")
2. Ask which port (7496 for paper, 7497 for live)
3. Connect to your IB account
4. Show your account balance
5. Monitor for trading signals every minute
6. Generate alerts when signals appear

**Manual vs Automatic:**

Currently the bot alerts you to signals but requires manual order placement. To auto-execute:

1. Edit `live_trader.py` → find `place_order()` function
2. Uncomment the order execution code
3. Add position size limits
4. Test thoroughly on paper trading first

## Customization

### Change Strategy Parameters

Edit `config.py`:

```python
# Faster moving averages = more frequent trades
STRATEGY = {
    'short_ma_period': 10,   # was 20
    'long_ma_period': 30,    # was 50
    'rsi_period': 14,
}

# Tighter stops = less risk per trade
RISK_MANAGEMENT = {
    'position_size': 50,      # was 100
    'stop_loss_pct': 1.0,     # was 2.0
    'take_profit_pct': 3.0,   # was 5.0
}
```

Then re-run backtest to validate changes.

### Add More Commodities

Edit `config.py`:

```python
COMMODITIES = {
    'GC=F': 'Gold (COMEX)',
    'CL=F': 'Crude Oil (WTI)',
    'NG=F': 'Natural Gas',      # Add more
    'SI=F': 'Silver',
}
```

## Troubleshooting

### "No module named 'backtrader'"
```bash
pip install -r requirements.txt
```

### "Connection failed" (Live Trading)
1. Make sure IB Gateway/TWS is running
2. Check that API is enabled in settings
3. Verify port number (7496 or 7497)
4. Try restarting IB Gateway

### Historical data not available
- Some commodities may not have data on Yahoo Finance
- For live trading, IB provides real data
- Try different date ranges in `config.py`

## Next Steps

1. ✅ Run backtest
2. ✅ Run demo trading
3. ✅ Read README.md for details
4. ✅ Test live with paper trading (port 7496)
5. ✅ Review strategy in `strategy.py`
6. ✅ Consider modifications to strategy
7. ✅ Test modifications with backtest
8. ✅ Switch to live trading (port 7497) only after confidence

## Important Reminders

- **Commodity trading is risky** - You can lose money fast
- **Start small** - Use minimum position sizes
- **Paper trade first** - Run for 1-2 weeks before going live
- **Monitor actively** - Don't set and forget
- **Keep records** - For taxes and analysis
- **Understand the strategy** - Don't trade what you don't understand

## Getting Help

- **Strategy questions**: Check `strategy.py` and comments
- **Configuration**: Edit `config.py` for parameters
- **IB help**: https://interactivebrokers.com/support
- **Backtrader docs**: https://www.backtrader.com/

---

**Ready? Run `python run.py` to start!**
