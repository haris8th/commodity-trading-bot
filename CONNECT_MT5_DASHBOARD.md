# 🔗 CONNECT MT5 ACCOUNT VIA DASHBOARD

## 🎯 QUICK START (3 Steps)

### Step 1: Prepare Your XM Account Details

**Get from XM MT5 Terminal:**
```
1. Open MetaTrader5
2. Look at the window title or terminal → Your account number
3. Tools → Options → Server
4. Write down:
   - Account Number: e.g., 123456789
   - MT5 Password: (NOT your email password - trading password)
   - Server: XMGlobal-MT5 (or check in Tools)
```

### Step 2: Open Dashboard and Click "Connect MT5"

```
1. Go to: http://localhost:5000
2. Click the BLUE button: "🔗 Connect MT5"
3. A modal dialog appears
```

### Step 3: Enter Credentials and Connect

```
Modal Form:
├─ Account Number: [Enter your account]
├─ MT5 Password: [Enter your password]
├─ Server: [Select XMGlobal-MT5]
└─ Click "Connect"
```

**Result:**
```
✅ Connected to MT5: 123456789 on XMGlobal-MT5
   Dashboard now shows your REAL account balance!
```

---

## 📊 WHAT YOU SEE AFTER CONNECTING

### Dashboard Updates:

| Before | After Connection |
|--------|-----------------|
| Account Balance: $10,000.00 | Account Balance: $[Your Real Balance] |
| Paper Trading (badge) | MT5 Connected (123456789) |
| Fake trades | Real trades from your MT5 |
| Simulated P&L | Real P&L from your account |

---

## 🔄 CONNECT TO DIFFERENT BROKERS

### XM (Most Common)

```
Account: Your XM account number
Password: Your MT5 password
Server: XMGlobal-MT5  ← Select from dropdown
```

### Other Brokers

```
Server options in dropdown:
├─ XMGlobal-MT5 (XM)
├─ XMGlobal-Demo (XM Demo)
├─ FXCM
├─ PepperStone
├─ IC Markets
└─ [Custom - enter broker's server]
```

---

## 📱 STEP-BY-STEP WITH SCREENSHOTS

### 1. Open Dashboard

```
Browser: http://localhost:5000
```

### 2. Click "Connect MT5" Button

```
You see this in the top right:
┌─────────────────────────────┐
│ 🔗 Connect MT5  Connect IB   │
└─────────────────────────────┘
      ↑ Click this button
```

### 3. Modal Appears

```
╔═══════════════════════════════════╗
║ 🔗 Connect MT5 Account            ║
║                                   ║
║ Account Number:                   ║
║ [123456789________________]        ║
║ (Enter your MT5 account)           ║
║                                   ║
║ MT5 Password:                     ║
║ [••••••••••••••••________]         ║
║ (Trading password, not email)     ║
║                                   ║
║ Server:                           ║
║ [XMGlobal-MT5 ▼]                  ║
║ (Select your broker)              ║
║                                   ║
║          [Cancel] [Connect]       ║
╚═══════════════════════════════════╝
```

### 4. Enter Your Details

```
1. Account Number: Type your account
2. Password: Type your MT5 password
3. Server: Select XMGlobal-MT5 (or your broker)
4. Click "Connect"
```

### 5. Wait for Confirmation

```
Status Message:
⏳ Connecting...
   ↓ (Wait 2-3 seconds)
✅ Connected to MT5: 123456789 on XMGlobal-MT5
   ↓ Modal auto-closes
   ↓ Dashboard refreshes
```

### 6. See Your Real Account!

```
Dashboard Updates:
├─ Account Balance: $[YOUR REAL BALANCE]
├─ Portfolio Value: $[YOUR REAL VALUE]
├─ P&L: $[YOUR REAL TRADES]
└─ Connection Status: MT5 Connected (123456789)
```

---

## 🔐 SECURITY BEST PRACTICES

### ✅ DO:
```
✓ Use your MT5 trading password (NOT email password)
✓ Dashboard runs locally (not on cloud)
✓ Credentials never leave your computer
✓ Connection is temporary (until you close)
```

### ❌ DON'T:
```
✗ Share your MT5 password with anyone
✗ Store credentials in code/files
✗ Use on untrusted computers
✗ Leave dashboard open on shared computers
```

---

## 🎯 USE CASES

### Case 1: Paper Trading → Validate Strategy

```
Week 1-4: Paper Trading (simulated)
   ↓ See if strategy works
   ↓
Week 5: Connect MT5 Demo
   ↓ Run same strategy on real server
   ↓ Verify results match paper trading
   ↓
Week 6+: Fund live account & go live
```

### Case 2: Live Trading - Real Account

```
1. Connect MT5 to live account
2. Dashboard shows real balance
3. System executes real trades
4. See real P&L live!
```

### Case 3: Multiple Accounts

```
✓ Paper Trading (simulated)
✓ XM Demo (practice)
✓ XM Live (real money)
← Switch between via dashboard button
```

---

## 🚨 TROUBLESHOOTING

### Problem: "MT5 initialization failed"

**Solution:**
```
1. Make sure MetaTrader5 is OPEN
2. Run: pip install MetaTrader5
3. Restart dashboard
4. Try connecting again
```

### Problem: "MT5 login failed"

**Solution:**
```
1. Check account number is correct
2. Verify password is TRADING password (not email)
3. Confirm server name matches (Tools → Options)
4. Make sure account is ACTIVE on broker
```

### Problem: "MetaTrader5 not installed"

**Solution:**
```bash
pip install MetaTrader5
```

Then restart the dashboard.

### Problem: "Cannot connect to localhost:5000"

**Solution:**
```
1. Check dashboard server is running
2. Try: http://127.0.0.1:5000 (instead of localhost)
3. Check port 5000 is not blocked
4. Restart dashboard server
```

### Problem: "Connection successful but balance shows $0"

**Solution:**
```
1. Try disconnecting and reconnecting
2. Restart MT5 terminal
3. Close and reopen dashboard
4. Check account is funded
```

---

## 📋 WHAT HAPPENS AFTER CONNECTING

### Dashboard Automatically:
```
✓ Fetches your real account balance
✓ Gets your open positions (if any)
✓ Shows real market data
✓ Updates P&L in real-time
✓ Displays actual trades
✓ Tracks all statistics
```

### System Behavior:
```
Paper Trader checks for signals
   ↓
Signal found!
   ↓
IF MT5 connected:
   → Send real order to broker
   → Trade executed on your account
   
IF MT5 NOT connected:
   → Log to paper trades file
   → Dashboard shows simulated trade
```

---

## 🎓 CONNECTION LIFECYCLE

### During Connection:

```
Connected to MT5
   ↓
Dashboard receives live data
   ↓
Your account displayed
   ↓
Real trades possible
   ↓
(while connected)
```

### Disconnection:

```
Close dashboard OR
   ↓
System reverts to paper trading
   ↓
No more real orders sent
   ↓
Back to simulated trading
```

---

## 🚀 INTEGRATION WITH TRADING SYSTEM

### Full Trading Flow:

```
1. Paper Trader checks signals
   (every 5 seconds)

2. Signal generated
   (Buy/Sell condition met)

3. IF MT5 Connected:
   ✓ Send order to broker
   ✓ Execute on real account
   ✓ See real P&L
   
   ELSE (Paper Trading):
   ✓ Log to file
   ✓ Show simulated P&L
   ✓ Dashboard displays

4. Dashboard updates
   (every 5 seconds)
   
5. You see results
   (live charts & stats)
```

---

## 📊 SWITCHING ACCOUNTS

### To Switch from Demo to Live:

```
1. Disconnect current (if connected)
2. Click "Connect MT5" button
3. Enter LIVE account details
4. Select same server
5. Click Connect
```

### To Switch Back to Paper:

```
1. Close modal (without connecting)
2. System reverts to paper trading
3. Dashboard still shows data
```

---

## 🎯 NEXT STEPS

### After Connecting:

1. ✅ **Verify Connection Works**
   - Check account balance displays correctly
   - Confirm server name shows in status

2. ✅ **Monitor Dashboard**
   - Watch for live updates
   - See real P&L if trades execute

3. ✅ **Execute Test Trade** (Optional)
   - Let system trade normally
   - Watch trade appear in dashboard
   - See real P&L update

4. ✅ **Check MT5 Terminal**
   - Open MetaTrader5
   - Verify trades match dashboard
   - Confirm P&L matches

---

## 💡 QUICK REFERENCE

```
Button Location: Top right of dashboard
Button Label: "🔗 Connect MT5"
Modal Opens: Instant
Input Required: Account, Password, Server
Time to Connect: 2-3 seconds
Result: Real account data displayed
Disconnect: Close dashboard or reload
```

---

## 🎉 YOU'RE READY!

**To Connect MT5 Account:**

1. ✅ Dashboard open: http://localhost:5000
2. ✅ Click "🔗 Connect MT5"
3. ✅ Enter credentials
4. ✅ Click "Connect"
5. ✅ See your REAL account live!

**That's it!** Dashboard now tracks your REAL trading account! 🎊

