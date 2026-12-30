# Commodity Trading Bot

A Python-based trading bot for commodity futures (Gold, Crude Oil) with backtesting, paper trading, and live trading capabilities.

## ⚠️ DISCLAIMER

**THIS BOT TRADES WITH REAL MONEY IN LIVE MODE. USE RESPONSIBLY.**

- Always start with backtesting, then paper trading, before live trading
- Past performance does not guarantee future results
- Commodity trading involves substantial risk of loss
- Only risk capital you can afford to lose
- Test thoroughly on paper trading account first
- Review all orders before execution on live account

## Architecture

```
├── config.py              # Configuration for all parameters
├── strategy.py            # Trading strategy (MA Crossover + RSI)
├── backtester.py          # Historical backtest engine
├── demo_trader.py         # Paper trading simulator
├── live_trader.py         # Live trading with Interactive Brokers
└── run.py                 # Main entry point
```

## Setup

### 1. Installation

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configuration

Edit `config.py` to customize:

```python
# Commodities to trade
COMMODITIES = {
    'GC=F': 'Gold (COMEX)',      
    'CL=F': 'Crude Oil (WTI)',
}

# Strategy parameters
STRATEGY = {
    'short_ma_period': 20,        # Short moving average
    'long_ma_period': 50,         # Long moving average
    'rsi_period': 14,             # RSI period
}

# Risk management
RISK_MANAGEMENT = {
    'position_size': 100,         # Dollars per trade
    'stop_loss_pct': 2.0,        # 2% stop loss
    'take_profit_pct': 5.0,      # 5% take profit
    'max_positions': 2,           # Max concurrent positions
}
```

## Usage

### Mode 1: Backtesting (Recommended First)

Test the strategy on historical data:

```bash
python backtester.py
```

**Output:**
```
============================================================
Backtesting: Gold (COMEX) (GC=F)
============================================================
Fetching GC=F data from 2022-01-01 to 2024-12-31...
Starting Portfolio Value: $10,000.00
Final Portfolio Value: $12,543.76
Total Return: 25.44%
```

**What it does:**
- Runs strategy on 2+ years of historical data
- Shows total profit/loss and return percentage
- Identifies if strategy would be profitable
- Takes ~1-2 minutes to complete

### Mode 2: Demo Trading (Paper Simulation)

Simulate real-time trading without real money:

```bash
python demo_trader.py
```

**Output:**
```
[14:32:15] Checking signals...
[BUY] GC=F @ $2,050.50 | Size: 0.0487 | Cash: $9,900.00
[14:33:20] Checking signals...
[SELL] GC=F @ $2,055.20 | P&L: $2.28 | Cash: $9,902.28

--- Portfolio Status ---
Cash: $9,902.28
Portfolio Value: $9,902.28
Return: -0.98%
```

**What it does:**
- Monitors live market data every minute
- Generates buy/sell signals in real-time
- Simulates order execution without spending money
- Useful for validating strategy performance
- Runs for 5 minutes (configurable in code)

### Mode 3: Live Trading (Real Money)

**BEFORE STARTING:**
1. ✅ Complete backtesting with positive results
2. ✅ Run demo trading for 1-2 weeks
3. ✅ Understand Interactive Brokers account setup
4. ✅ Have Interactive Brokers account funded
5. ✅ Set up paper trading first (port 7496)

#### Step 1: Set up Interactive Brokers

1. Create account at https://www.interactivebrokers.com/
2. Fund your account
3. Download and install **IB Gateway** or **TWS** (Trader Workstation)
   - IB Gateway: Lightweight terminal for API connections
   - TWS: Full trading platform (or use Gateway)
4. Launch IB Gateway/TWS

#### Step 2: Configure IB Gateway for API

1. Open IB Gateway / TWS
2. Go to: **Settings** → **API** → **Settings**
3. Enable API
4. Set port to **7496** (paper trading) or **7497** (live trading)
5. Check "Allow connections from localhost only" for security

#### Step 3: Test Paper Trading Connection

```python
# In live_trader.py, uncomment and modify:
trader = LiveTrader(port=7496)  # 7496 = paper, 7497 = live
if trader.connect():
    info = trader.get_account_info()
    print(info)
    trader.disconnect()

# Run it:
python live_trader.py
```

**Expected output:**
```
Connecting to IB Gateway at 127.0.0.1:7496...
✓ Connected to Interactive Brokers

Account Info:
  Cash: $100,000.00
  Buying Power: $400,000.00
  Portfolio: $100,000.00
```

#### Step 4: Paper Trading (1-2 weeks minimum)

Modify `live_trader.py` to run with paper trading:

```python
if __name__ == '__main__':
    trader = LiveTrader(port=7496)  # Paper trading
    trader.run_live(check_interval=60)  # Check signals every 60 seconds
```

Then run:
```bash
python live_trader.py
```

**Monitor:**
- Check IB Gateway for simulated trades
- Verify P&L over 1-2 weeks
- Review all signals generated
- Adjust strategy if needed

#### Step 5: Switch to Live Trading (Optional)

**ONLY after successful paper trading period:**

1. In `live_trader.py`, change:
```python
trader = LiveTrader(port=7497)  # 7497 = LIVE TRADING
```

2. Add position size and quantity limits in `live_trader.py`

3. Run with MANUAL APPROVAL for each trade:
```python
# Modify place_order() to require manual confirmation
input(f'Confirm {signal} order for {contract.symbol}? (yes/no): ')
```

4. Start with minimal position sizes

5. Run:
```bash
python live_trader.py
```

## Strategy Explanation

### Moving Average Crossover + RSI Confirmation

**Buy Signal:**
- Short MA (20-day) crosses above Long MA (50-day)
- AND RSI < 50 (momentum confirmation)

**Sell Signal:**
- Short MA crosses below Long MA
- AND RSI > 50 (momentum confirmation)

**Risk Management:**
- Stop Loss: 2% below entry price
- Take Profit: 5% above entry price
- Max 2 concurrent positions
- Position size: $100 per trade

### Why This Strategy?

✅ Trend-following (profitable in trending markets)
✅ RSI filter (reduces false signals)
✅ Built-in risk controls (stop loss/take profit)
✅ Works on commodity futures
✅ Simple to understand and modify

### Optimization Ideas

- Adjust MA periods (short: 10-30, long: 40-100)
- Modify RSI thresholds (20/80 for stronger signals)
- Add volume confirmation
- Use different timeframes (hourly, 4-hour, daily)
- Add Bollinger Bands for volatility filtering

## Troubleshooting

### "Connection failed" to IB Gateway

```
✗ Connection failed: Connection refused
Make sure IB Gateway or TWS is running
```

**Solution:**
1. Launch IB Gateway / TWS
2. Verify API is enabled in settings
3. Check port: 7496 (paper) or 7497 (live)
4. Ensure "Allow connections from localhost" is checked

### "No data found for symbol"

**Solution:**
- Yahoo Finance may not have all futures data
- Use contract symbols: GC=F (Gold), CL=F (Crude Oil)
- For live trading, IB provides direct market data

### High losing trades

**Solution:**
- Backtest on longer period (3-5 years)
- Adjust stop loss percentage
- Increase RSI thresholds for fewer signals
- Test on different commodities

## File Structure

```
config.py           - All strategy and risk parameters
strategy.py         - MA Crossover + RSI logic
backtester.py       - Backtest engine using backtrader
demo_trader.py      - Real-time paper simulation
live_trader.py      - Interactive Brokers live trading
requirements.txt    - Python dependencies
README.md          - This file
```

## Running All Tests

```bash
# Backtest
python backtester.py

# Demo trading (5 minutes)
python demo_trader.py

# Check IB connection
python live_trader.py
```

## Important Notes

1. **Always backtest first** - Never trade live without historical validation
2. **Paper trade 1-2 weeks** - Validate strategy in real market conditions
3. **Start small** - Minimum position sizes on live account
4. **Monitor actively** - Don't set and forget automated trading
5. **Keep logs** - Track all trades for analysis and taxes
6. **Understand risks** - Commodity trading can result in significant losses

## Security

- Never hardcode API keys or credentials
- Use IB Gateway on local machine only
- Keep IB Gateway/TWS updated
- Use strong passwords for IB account
- Enable 2FA on IB account
- Review all orders before execution

## Support

- Interactive Brokers: https://www.interactivebrokers.com/
- API Documentation: https://interactivebrokers.github.io/tws-api/
- Backtrader Docs: https://www.backtrader.com/
- For bugs or improvements, create an issue

## License

Educational use only. Use at your own risk.
