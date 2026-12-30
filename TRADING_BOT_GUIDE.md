# Multi-Strategy Trading Bot Guide

Complete guide to running the trading bot with all 4 strategies.

---

## 🚀 Quick Start

### 1. **Start the Trading Bot**

```bash
python start_trading.py
```

### 2. **Configure Settings**

When prompted, enter:
- **Account Number**: Your MT5 account number (default: 337519983)
- **Password**: Your MT5 trading password (default: Harisahmad123@)
- **Server**: MT5 server name (default: XMGlobal-MT5 9)
- **Symbol**: Currency pair to trade (default: EURUSD)
- **Update Interval**: Seconds between checks (default: 60)
- **Max Trades**: Maximum trades per session (default: 10)

### 3. **Confirm & Trade**

Review your settings and type `yes` to start trading!

---

## 📊 How It Works

### **Trading Loop**

```
1. Connect to MT5 Account
2. Loop (every update interval):
   ├─ Get latest OHLC data
   ├─ Run all 4 strategies
   ├─ Get signals from each
   ├─ Calculate consensus (need 2+ same signal)
   ├─ Place order if consensus
   ├─ Track performance
   └─ Update strategy rankings
3. Display real-time stats
4. Disconnect & close positions
```

### **Consensus Logic**

- **Need 2+ strategies agreeing** to place a trade
- **BUY**: 2+ strategies signal BUY
- **SELL**: 2+ strategies signal SELL
- **HOLD**: No consensus

Example:
```
RSI: BUY ✓
MA: BUY ✓
MACD: SELL ✗
Bollinger: HOLD ✗
→ CONSENSUS: BUY (2 votes for BUY)
```

---

## 🎯 Strategy Details

### **1. RSI Strategy** 🏦
- **Signal**: RSI < 30 = BUY, RSI > 70 = SELL
- **Take Profit**: 50 pips
- **Stop Loss**: 20 pips
- **Best For**: Mean reversion

### **2. Moving Average** 📈
- **Signal**: Golden Cross = BUY, Death Cross = SELL
- **Take Profit**: 60 pips
- **Stop Loss**: 25 pips
- **Best For**: Trend following

### **3. MACD Strategy** 🎯
- **Signal**: MACD > Signal = BUY, MACD < Signal = SELL
- **Take Profit**: 55 pips
- **Stop Loss**: 22 pips
- **Best For**: Momentum

### **4. Bollinger Bands** 📉
- **Signal**: Touch Lower = BUY, Touch Upper = SELL
- **Take Profit**: 70 pips
- **Stop Loss**: 30 pips
- **Best For**: Range trading

---

## 📋 Output Explanation

### **Iteration Report**

```
[2024-12-29 10:30:45] Iteration #1
----------------------------------------------------------------------

Current Price (EURUSD): $1.08750

📊 STRATEGY SIGNALS:
  RSI Strategy: 🟢 BUY
  Moving Average Strategy: 🟢 BUY
  MACD Strategy: ⚪ HOLD
  Bollinger Bands Strategy: 🔴 SELL

🎯 CONSENSUS: 🟢 BUY CONSENSUS

💹 PLACING BUY ORDER...
✅ Order placed: Ticket #123456

📍 OPEN POSITIONS: 1
  🟢 Ticket #123456: EURUSD P&L: $15.50

📈 SESSION STATS:
  Total Trades: 1
  Winning: 1
  Losing: 0
  Session P&L: $15.50

🏆 STRATEGY RANKINGS:
  🥇 Moving Average Strategy: 100% win rate, Score: 100.0
  🥈 RSI Strategy: 100% win rate, Score: 100.0
  🥉 MACD Strategy: 0% win rate, Score: 0

⏳ Waiting 60 seconds for next update...
```

### **Statistics Tracked**

| Metric | Description |
|--------|-------------|
| **Total Trades** | Number of trades executed |
| **Winning** | Number of profitable trades |
| **Losing** | Number of losing trades |
| **Win Rate** | % of profitable trades |
| **Session P&L** | Total profit/loss |
| **Score** | Win Rate × Profit Factor |

---

## 🎓 Usage Examples

### **Conservative Trading** (Few Trades)
```
Symbol: EURUSD
Update Interval: 120 seconds (slower updates)
Max Trades: 5 (stop after 5 trades)
```

### **Active Trading** (Many Trades)
```
Symbol: GBPUSD
Update Interval: 30 seconds (fast updates)
Max Trades: 25 (lots of trades)
```

### **Testing Multiple Pairs**
```
Session 1: EURUSD with 10 trades
Session 2: GBPUSD with 10 trades
Session 3: AUDUSD with 10 trades
→ Compare which pair works best
```

---

## 🔧 Configuration Files

### **Multi-Strategy Trader**
File: `multi_strategy_trader.py`

Key settings:
```python
# Default parameters
symbol = 'EURUSD'
timeframe = mt5.TIMEFRAME_M15  # 15-minute candles
bars = 100  # Use last 100 candles
lot_size = 0.1  # Trade 0.1 lot per order
```

### **Strategy Parameters**

Each strategy has its own settings:

**RSI** (in `strategies/rsi_strategy.py`):
```python
self.rsi_period = 14
self.oversold = 30
self.overbought = 70
self.take_profit = 50
self.stop_loss = 20
```

**Moving Average** (in `strategies/moving_average_strategy.py`):
```python
self.fast_period = 20
self.slow_period = 50
self.take_profit = 60
self.stop_loss = 25
```

**MACD** (in `strategies/macd_strategy.py`):
```python
self.fast_period = 12
self.slow_period = 26
self.signal_period = 9
self.take_profit = 55
self.stop_loss = 22
```

**Bollinger Bands** (in `strategies/bollinger_bands_strategy.py`):
```python
self.period = 20
self.std_dev = 2
self.take_profit = 70
self.stop_loss = 30
```

---

## 📊 Viewing Results

### **Dashboard Display**
While trading is running, you'll see:
1. ✅ Signals from all 4 strategies
2. 🎯 Consensus signal
3. 💹 Orders placed
4. 📍 Open positions & P&L
5. 📈 Session statistics
6. 🏆 Strategy rankings

### **Strategy Comparison Dashboard**
After trading, view results at:
```
http://localhost:5000/strategies
```

The dashboard shows:
- Rankings table with medals (🥇🥈🥉)
- Performance metrics for each strategy
- Charts comparing:
  - Win Rate
  - Total P&L
  - Profit Factor
  - Overall Score

---

## ⚙️ Troubleshooting

### **MetaTrader5 Not Connecting**
```
❌ Login failed
```
**Solution:**
1. Open MetaTrader5 on your computer
2. Log in with your account manually first
3. Make sure MT5 is running before starting the bot
4. Check the server name is correct

### **No OHLC Data**
```
⚠️  Could not get OHLC data
```
**Solution:**
1. The symbol may not be available
2. Market may be closed
3. Try a different symbol (e.g., GBPUSD)

### **Order Placement Failed**
```
❌ Order failed
```
**Solution:**
1. Check account has enough margin
2. Check symbol is tradeable
3. Check you're within trading hours
4. Check broker allows automated trading

---

## 🏆 Best Practices

### **1. Test Before Live Trading**
- Use Demo account first
- Track results for 24+ hours
- Compare strategy performance

### **2. Monitor Risk**
- Start with small lot size (0.1)
- Set appropriate stop loss
- Don't exceed max drawdown

### **3. Track Performance**
- Record results each session
- Compare strategy rankings
- Identify best performing strategies
- Adjust parameters if needed

### **4. Market Hours**
- Trade during major market hours (8am-5pm GMT)
- Avoid low liquidity times
- Avoid high volatility events

---

## 🔄 Advanced Usage

### **Running Multiple Strategies in Parallel**

Create separate sessions for different pairs:

```bash
# Terminal 1
python start_trading.py
# → Select EURUSD, 10 trades

# Terminal 2
python start_trading.py
# → Select GBPUSD, 10 trades

# Terminal 3
python start_trading.py
# → Select AUDUSD, 10 trades
```

Then compare results at http://localhost:5000/strategies

### **Customizing Strategies**

Edit individual strategy files to change parameters:

```python
# In strategies/rsi_strategy.py
self.oversold = 25  # More sensitive
self.overbought = 75
self.take_profit = 100  # Larger TP
self.stop_loss = 10  # Tighter SL
```

### **Creating a New Strategy**

1. Create file: `strategies/my_strategy.py`
2. Implement class with `generate_signal()` and `get_exit_levels()`
3. Add to `strategy_manager.py`:
```python
from strategies.my_strategy import MyStrategy
self.strategies['my_strategy'] = MyStrategy()
```

---

## 📈 Performance Metrics Explained

### **Win Rate**
```
Winning Trades / Total Trades × 100
Example: 7 wins / 10 trades = 70% win rate
```

### **Profit Factor**
```
Average Win / Average Loss
Example: Avg Win $50 / Avg Loss $25 = 2.0 profit factor
Interpretation: Wins are 2x larger than losses
```

### **Strategy Score**
```
Win Rate × Profit Factor
Example: 70% × 2.0 = 140 score
Higher score = Better strategy
```

---

## ✅ Checklist Before Trading

- [ ] MetaTrader5 is open and logged in
- [ ] Account has sufficient balance/margin
- [ ] Trading hours are within market hours
- [ ] Symbol is available for trading
- [ ] Internet connection is stable
- [ ] Update interval is appropriate
- [ ] Max trades is set reasonable
- [ ] Read all strategies info
- [ ] Dashboard is configured

---

## 📞 Support

If you encounter issues:

1. **Check the console output** - error messages are detailed
2. **Verify MT5 connection** - make sure MetaTrader5 is running
3. **Review strategy documentation** - `STRATEGIES_GUIDE.md`
4. **Check dashboard** - `http://localhost:5000/strategies`

---

## 🎯 Next Steps

1. ✅ Start trading with all 4 strategies
2. ✅ Monitor performance in real-time
3. ✅ View dashboard: http://localhost:5000/strategies
4. ✅ Identify best performing strategy
5. ✅ Adjust parameters based on results
6. ✅ Scale winning strategies

**Happy Trading! 🚀📈**
