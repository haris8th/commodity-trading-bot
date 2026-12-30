# 📊 LIVE TRADING DASHBOARD - Complete Guide

## 🎯 What is the Dashboard?

A **real-time web dashboard** that shows:
- ✅ All your trades (live updates)
- ✅ Account balance & P&L
- ✅ Open positions
- ✅ Win rate & statistics
- ✅ Market data (Gold, Oil, etc.)
- ✅ Connected to your actual IB account (optional)

---

## 🚀 START THE DASHBOARD (2 Steps)

### Step 1: Install Flask
```bash
pip install flask ib-insync
```

### Step 2: Run the Server
```bash
cd C:\dev\commodity-trading-bot
python dashboard_server.py
```

### Step 3: Open in Browser
```
http://localhost:5000
```

**That's it! Dashboard is live!** 🎉

---

## 📺 Dashboard Features

### 1. Account Overview (Top Cards)
```
✓ Account Balance - Your current cash
✓ Portfolio Value - Total account value
✓ Unrealized P&L - Open position profit/loss
✓ Total Trades - Number of trades executed
✓ Win Rate - Winning % of all trades
✓ Total P&L - Total profit/loss from closed trades
```

### 2. Live Market Data
```
Shows real-time prices for:
- Gold (GC)
- Crude Oil (CL)
- Bid/Ask/Last prices
- Daily High/Low
- Trading volume
```

### 3. Open Positions
```
Live table showing:
- Current position size
- Market price
- Current market value
- Unrealized P&L (updates live!)
```

### 4. Recent Trades
```
Last 50 trades showing:
- Entry time & price
- Exit time & price
- P&L amount
- P&L percentage
- Exit reason (MA Cross, Stop Loss, etc.)
```

### 5. Trading Statistics
```
Complete statistics including:
- Win/loss breakdown
- Average win & loss
- Profit factor
- Win rate percentage
```

---

## 🔌 Connect Your Trading Account (Optional)

### To Use Live Account Data:

**Step 1: Start IB Gateway**
- Download from Interactive Brokers
- Launch IB Gateway
- Log in with your credentials
- Go to: Settings → API → Settings
- Enable API
- Set port to 7497 (live) or 7496 (paper)
- Click OK

**Step 2: Click "Connect IB" Button**
- In dashboard, click blue "Connect IB" button
- If successful: Green indicator appears at top
- If fails: Check IB Gateway is running

**Step 3: Dashboard Updates Automatically**
- Account balance updates live
- Positions show in real-time
- Trades execute with live P&L

---

## 📱 Dashboard Updates

### Auto-Refresh: Every 5 Seconds
- Account data refreshes
- Positions update live
- Trades appear immediately
- Statistics recalculate
- Market data streams

### Manual Refresh
- Just reload the page
- Or wait 5 seconds (auto-refresh)

---

## 🎯 Using Paper Trading + Dashboard

### Setup:
```bash
# Terminal 1: Run Paper Trader
python paper_trader.py

# Terminal 2: Run Dashboard
python dashboard_server.py

# Browser: Open Dashboard
http://localhost:5000
```

### Process:
1. Paper trader checks for signals daily
2. Automatically logs trades to file
3. Dashboard reads those trades
4. Shows live updates every 5 seconds

### Result:
- ✅ See all trades automatically
- ✅ No manual logging needed
- ✅ Real-time statistics
- ✅ Track performance easily

---

## 📊 Dashboard Sections Explained

### Green Numbers = Good 🟢
- Positive P&L
- Positive return %
- Good account balance
- Winning trades

### Red Numbers = Bad 🔴
- Negative P&L
- Losing trades
- Account drawdown

### Blue Badges
- Entry/exit reasons
- Trade status
- Signal types

---

## 💡 What to Monitor Daily

### 1. Account Health
```
✓ Is balance increasing?
✓ Is P&L positive?
✓ Are positions healthy?
```

### 2. Trade Quality
```
✓ Win rate staying above 25%?
✓ Average wins > average losses?
✓ Following all rules?
```

### 3. Statistics Trends
```
✓ Total trades increasing?
✓ Win rate stable?
✓ Profit factor improving?
```

---

## 🔧 Configuration Options

### Change Refresh Rate:
Edit `dashboard.html`, find this line:
```javascript
setInterval(refreshData, 5000);  // 5000 = 5 seconds
```

Change to:
```javascript
setInterval(refreshData, 2000);  // 2000 = 2 seconds (faster)
```

### Add More Symbols:
In `dashboard_server.py`, update `get_market_data()`:
```python
self.get_market_data('GC')  # Gold
self.get_market_data('CL')  # Oil
self.get_market_data('NG')  # Natural Gas (add this)
self.get_market_data('SI')  # Silver (add this)
```

---

## 🚨 Troubleshooting

### "Cannot connect to IB"
- Make sure IB Gateway is running
- Check port is correct (7497 for live)
- Try clicking "Connect IB" again

### "Dashboard won't load"
- Make sure server is running: `python dashboard_server.py`
- Check URL: `http://localhost:5000`
- Try refreshing page (Ctrl+F5)

### "Trades not showing"
- Wait 5 seconds for auto-refresh
- Run paper trader: `python paper_trader.py`
- Check if trades are being logged

### "Market data missing"
- IB account may be disconnected
- Check market data section shows "Loading..."
- Reconnect IB account

### "Numbers not updating"
- Check auto-refresh is working (green pulse at top)
- Try manual refresh (reload page)
- Restart dashboard server

---

## 📈 Dashboard for Different Traders

### Paper Trading Setup
```
✓ No IB account needed
✓ Uses paper_trader.py logs
✓ Shows simulated trades
✓ Perfect for learning
```

### Live Trading Setup
```
✓ Connect IB account
✓ See real trades live
✓ Real account balance
✓ Real P&L tracking
```

### Demo Trading Setup
```
✓ Mix of both above
✓ Paper trades + IB connection
✓ Learn with paper
✓ Switch to live anytime
```

---

## 🎓 Interpreting the Dashboard

### Good Signs ✅
- Win rate 25%+ and stable
- Average win > 1.5x average loss
- Portfolio value increasing
- Positive total P&L
- Consistent trading (20+ trades)

### Warning Signs ⚠️
- Win rate below 20%
- Average loss > average win
- Portfolio value decreasing
- Large unrealized losses
- Very few trades (< 5)

### Bad Signs ❌
- Win rate dropping below 15%
- Portfolio value in freefall
- Large unrealized losses
- Many consecutive losses
- Rules not being followed

---

## 📋 Daily Routine with Dashboard

### Morning (Before Market)
1. Open dashboard: `http://localhost:5000`
2. Check overnight results
3. Review any new trades
4. Note account balance

### During Market Hours
1. Keep dashboard open
2. Monitor for entry signals
3. Watch position P&L
4. Track live prices

### End of Day (Market Close)
1. Review day's trades
2. Check final P&L
3. Log statistics
4. Plan for next day

### Weekly Review
1. Click statistics section
2. Review entire week
3. Calculate win rate
4. Compare to expectations
5. Adjust if needed

---

## 🔐 Security Notes

### Important:
- Dashboard runs locally (not exposed to internet)
- Keep IB Gateway on local machine only
- Don't share your dashboard URL
- Never put credentials in code
- Use strong IB account password

### Best Practices:
```
✓ Run dashboard on 127.0.0.1 only
✓ Disable API when not trading
✓ Use IB's 2FA
✓ Regular password changes
✓ Monitor account activity
```

---

## 🚀 Next Steps

### This Week:
1. ✅ Start paper trader: `python paper_trader.py`
2. ✅ Start dashboard: `python dashboard_server.py`
3. ✅ Open browser: `http://localhost:5000`
4. ✅ Watch trades appear live!

### After 1 Week:
- ✅ 5+ trades visible in dashboard
- ✅ Win rate showing
- ✅ P&L tracking
- ✅ Comfortable with interface

### After 4 Weeks:
- ✅ 20+ trades total
- ✅ Dashboard data validated
- ✅ Ready to connect IB (optional)
- ✅ Ready for live trading!

---

## 💪 You're All Set!

**Everything is ready:**
- ✅ Paper trader set up
- ✅ Dashboard built
- ✅ Real-time updates
- ✅ IB integration ready

**Start now:**
```bash
# Terminal 1
python paper_trader.py

# Terminal 2
python dashboard_server.py

# Browser
http://localhost:5000
```

**Then watch your trades come in live!** 🎉

