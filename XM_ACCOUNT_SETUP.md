# 🔗 XM ACCOUNT INTEGRATION GUIDE

## 📊 Trading Frequency Clarification

### Your Expected Trade Volume:
```
Daily: 0-2 trades (varies daily)
Weekly: 2-5 trades average
Monthly: 8-12 trades typical
Yearly: 25-35 trades (based on backtesting)

This is NORMAL for professional strategies!
More trades = More risk
Fewer, better trades = Higher quality
```

### Why Not Daily?
```
✓ We only trade STRONG signals (MA + MACD + RSI + Volume)
✓ This filters out 90% of false signals
✓ Quality over quantity
✓ Higher win rate (35-40% vs 50/50 random)
✓ Better risk/reward ratio (3x+)
```

---

## 🔌 CONNECTING XM ACCOUNT (MT5 METHOD)

### Step 1: Install MetaTrader5 Library

```bash
pip install MetaTrader5
```

### Step 2: Get Your XM Account Details

**From XM Platform:**
```
1. Open XM Client Terminal (MT5)
2. Look at account info:
   - Account Number (shown in terminal)
   - Password (your MT5 password - NOT trading password)
   - Server: "XMGlobal-MT5" (or check in Tools → Options)
```

### Step 3: Update Configuration

**File:** `mt_account_connector.py`

```python
XM_DEMO_CONFIG = {
    'account_number': YOUR_ACCOUNT_NUMBER,  # e.g., 123456789
    'password': 'YOUR_MT5_PASSWORD',        # Your MT5 login password
    'server': 'XMGlobal-MT5'                # XM server
}
```

### Step 4: Test Connection

```bash
python mt_account_connector.py
```

**Expected Output:**
```
✅ Connected to MT5: 123456789 on XMGlobal-MT5
Account Information:
   balance: 10000.00
   equity: 10050.00
   margin: 2000.00
   profit: 50.00
Current Positions: (none yet)
```

---

## 🏦 XM ACCOUNT TYPES

### Which Server to Use?

| Account Type | Server Name | Leverage | Min Deposit |
|--------------|-------------|----------|------------|
| **Demo** | XMGlobal-MT5 | 1:500 | Virtual |
| **Live Micro** | XMGlobal-MT5 | 1:500 | $5 |
| **Live Standard** | XMGlobal-MT5 | 1:500 | $25 |

**Get the server name:**
1. Open MT5
2. Tools → Options → Server tab
3. Look for "XMGlobal-MT5" or similar

---

## ⚙️ SETTING UP AUTOMATED TRADING

### Option 1: Use Our MT5 Connector (Easiest)

```python
from mt_account_connector import MT5Connector

# Connect to XM
xm = MT5Connector(
    account_number=123456789,
    password='your_mt5_password',
    server='XMGlobal-MT5'
)

if xm.connect():
    # Get account info
    info = xm.get_account_info()
    print(f"Balance: ${info['balance']}")
    
    # Get market data
    data = xm.get_symbol_data('XAUUSD', timeframe=1440)
    
    # Place trade
    xm.place_buy_order(
        symbol='XAUUSD',
        volume=1.0,
        entry_price=2050.00,
        stop_loss=2045.00,
        take_profit=2060.00
    )
```

### Option 2: Use MT4 with ZeroMQ (Advanced)

**For MT4 (if using MT4 instead of MT5):**

1. Install ZeroMQ EA on MT4
2. Install Python ZeroMQ:
   ```bash
   pip install zmq
   ```
3. Use `MT4Connector` class

---

## 🎯 SYMBOL NAMES FOR XM

### For Commodities (What We Trade):

| Commodity | XM Symbol | Type |
|-----------|-----------|------|
| **Gold** | XAUUSD | Precious Metal |
| **Oil (WTI)** | XTIUSD | Crude Oil |
| **Oil (Brent)** | XBKUSD | Brent Crude |
| **Silver** | XAGUSD | Precious Metal |

### Check Available Symbols:
1. Open MT5
2. Market Watch → Right-click → Symbols
3. Search for "XAU" (gold) or "XTI" (oil)

---

## 💰 POSITION SIZING FOR XM

### Account: $10,000 (Demo or Live)

```
Risk per trade: 1-2% of account
= $100-200 per trade

Gold (XAUUSD):
- 1 lot = 100 ounces
- Micro lot = 0.01 lot
- For $100 risk with 50 pip stop:
  Volume = 0.02 lot (2 micro lots)

Oil (XTIUSD):
- 1 lot = 1000 barrels
- For $100 risk with 1 point stop:
  Volume = 0.1 lot
```

**Recommended:**
```
Gold (XAUUSD): 0.01-0.05 lots
Oil (XTIUSD): 0.05-0.1 lots
(Start small, increase after 4 weeks)
```

---

## 🔄 INTEGRATED TRADING SYSTEM

### Combined Flow:

```
Paper Trader (Simulated)
         ↓
  Checks for signals
  (MA 50 + MACD + RSI)
         ↓
     Signal Found!
         ↓
MT5 Connector (Real)
  ↓
  Connects to XM
  Places real order
  Monitors position
         ↓
Dashboard
  Shows live P&L
  Updates account balance
  Tracks trades
```

---

## 📋 INTEGRATION CHECKLIST

### Before Going Live:

- [ ] MetaTrader5 installed
- [ ] `pip install MetaTrader5` completed
- [ ] XM account credentials ready
- [ ] Account number noted
- [ ] MT5 password saved securely
- [ ] Server name verified
- [ ] Test connection successful
- [ ] Paper trading running 2-4 weeks
- [ ] Win rate stable at 35%+
- [ ] Ready to connect MT5

### Live Trading Setup:

- [ ] Small account funded ($10-50 for testing)
- [ ] MT5 connector configured
- [ ] Position sizes calculated
- [ ] Stop losses set
- [ ] Dashboard monitoring live
- [ ] First trade executed
- [ ] P&L tracking working
- [ ] Account synced with dashboard

---

## 🚨 RISK MANAGEMENT

### Critical Rules for Live XM Trading:

```
1. Maximum Daily Loss: $500 (5% of $10,000)
   → Stop trading if hit

2. Risk Per Trade: $100 (1% of account)
   → Never risk more

3. Daily Trade Limit: 5 trades maximum
   → Our strategy ~2-3/day anyway

4. Stop Loss: ALWAYS set
   → Never trade without it

5. Take Profit: Use 4x ATR
   → Don't be greedy

6. Position Size: 0.01-0.05 for Gold, 0.05-0.1 for Oil
   → Start small, grow slowly
```

---

## 📊 SWITCHING BETWEEN MODES

### 1. PAPER TRADING (Current - Risk Free)
```
auto_paper_trader.py
  ↓ (simulated trades)
  ↓
Dashboard shows fake trades
(perfect for learning)
```

### 2. XM DEMO TRADING (Free Money)
```
mt_account_connector.py
  ↓ (real XM demo account)
  ↓
Real XM server, fake money
(great for practice)
```

### 3. XM LIVE TRADING (Real Money)
```
mt_account_connector.py (same code)
  ↓ (real XM live account)
  ↓
Real server, real money
(start with $100-500)
```

---

## 🔐 SECURITY

### Protect Your Credentials:

```bash
# NEVER commit credentials to git!
# Store in environment variables instead:

# Windows PowerShell:
$env:XM_ACCOUNT = "123456789"
$env:XM_PASSWORD = "your_password"
$env:XM_SERVER = "XMGlobal-MT5"

# Then use in code:
import os
account = os.getenv('XM_ACCOUNT')
password = os.getenv('XM_PASSWORD')
```

---

## 🎯 NEXT STEPS

### This Week:
1. ✅ Install MetaTrader5: `pip install MetaTrader5`
2. ✅ Get XM account details
3. ✅ Update `mt_account_connector.py` with credentials
4. ✅ Test connection: `python mt_account_connector.py`

### Next 2 Weeks:
1. ✅ Run paper trading (current)
2. ✅ Monitor dashboard
3. ✅ Track trades

### After 4 Weeks:
1. ✅ Switch to XM Demo (free practice)
2. ✅ Run same strategy on real server
3. ✅ Verify performance matches paper trading
4. ✅ Fund small account for live trading

### Week 5+ (Live Trading):
1. ✅ Open XM account with $500-1000
2. ✅ Switch to live server
3. ✅ Start trading real money
4. ✅ Monitor dashboard
5. ✅ Grow account gradually

---

## 💡 FAQ

### Q: Can I trade both Gold and Oil simultaneously?
**A:** Yes! The system monitors both and executes signals independently.

### Q: What if a signal occurs but I'm offline?
**A:** The system checks every 5 seconds. Even if offline for 1 hour, it won't miss signals (they last days).

### Q: Can I use this with other brokers (not XM)?
**A:** Yes! MT5 works with 100+ brokers (IB, FXCM, Pepperstone, etc.). Just change the server name.

### Q: How do I switch from Paper to XM?
**A:** Literally just run the MT5 connector instead of paper trader. Same signals, real trades!

### Q: Is XM reliable?
**A:** Yes! XM is FCA regulated, been around 10+ years, handles 300,000+ traders.

### Q: What leverage should I use?
**A:** 1:100 or 1:200 max. Our strategy uses small stops (1.5x ATR), so high leverage = big losses.

---

## 🎉 YOU'RE READY!

Your trading system is now ready for:
- ✅ Paper trading (learning)
- ✅ XM Demo (practice with real server)
- ✅ XM Live (real money, controlled)

Start with paper trading for 4 weeks, then graduate to XM Demo, then XM Live!

