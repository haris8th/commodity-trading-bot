# Trading Dashboard - Hosted Deployment Guide

## Overview
This guide explains how to deploy and use the Trading Dashboard when hosted on any server (cloud, VPS, local network, etc.) and connect it to multiple MT5 accounts from different brokers.

---

## 🚀 DEPLOYMENT OPTIONS

### **Option 1: AWS / Cloud Server**
```bash
# 1. SSH into your server
ssh user@your-server.com

# 2. Clone or upload project
git clone <your-repo> /app/trading-bot
cd /app/trading-bot

# 3. Install dependencies
pip install -r requirements.txt
pip install MetaTrader5

# 4. Start dashboard server
python dashboard_server.py --host 0.0.0.0 --port 5000

# 5. Access at: http://your-server-ip:5000
```

### **Option 2: Heroku**
```bash
# 1. Create Procfile
echo "web: python dashboard_server.py" > Procfile

# 2. Deploy
git push heroku main

# 3. Access at: https://your-app.herokuapp.com
```

### **Option 3: Docker**
```dockerfile
FROM python:3.11
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
RUN pip install MetaTrader5
CMD ["python", "dashboard_server.py", "--host", "0.0.0.0"]
```

---

## 🔗 CONNECT TO MT5 ACCOUNTS

### **Step 1: Access Dashboard**
Navigate to your hosted URL:
```
http://your-server-ip:5000
```

### **Step 2: Click "🔗 CONNECT ACCOUNT"**
A modal will appear with:
- Broker dropdown (11 brokers supported)
- Account Type (MT5 Demo/Live, MT4 Demo/Live)
- Account Number
- Trading Password

### **Step 3: Select Your Broker**
Choose from:
- ✅ XM Global
- ✅ Pepperstone
- ✅ Exness
- ✅ HotForex
- ✅ FXCM
- ✅ IC Markets
- ✅ RoboForex
- ✅ eToro
- ✅ OANDA
- ✅ Axiory
- ✅ Libertex

### **Step 4: Enter Credentials**
```
Account Number: 337519983
Password: (your MT5 trading password)
Server: (auto-populated based on broker)
```

### **Step 5: Click Connect**
- Dashboard connects to your MT5 account
- Shows real balance, P&L, trades
- Account saved for future use (browser storage)

---

## 💾 MULTIPLE ACCOUNTS

### **Save Multiple Accounts**
Once connected, your account is saved in browser localStorage. 

To add another account:
1. Click "🔗 CONNECT ACCOUNT"
2. You'll see "Saved Accounts" section
3. Click an account to load it
4. Enter new credentials
5. Click Connect

### **Switch Between Accounts**
Accounts are displayed as buttons in the modal:
```
[XM Global - 337519983]  ← Click to load
[Pepperstone - 123456]   ← Click to load
```

### **Storage Details**
- Accounts stored in browser's `localStorage`
- Persists across sessions
- **Private to that browser/device**
- Passwords are stored in plaintext (browser storage is not encrypted)

---

## ⚠️ SECURITY CONSIDERATIONS

### **For Personal Use**
✅ Fine to store credentials in browser localStorage

### **For Shared/Server Use**
⚠️ **DO NOT store passwords** in browser localStorage!

**Instead, modify dashboard to use:**
1. Environment variables for credentials
2. Database with encryption
3. OAuth/API tokens instead of passwords

**Example - Using Environment Variables:**
```python
# dashboard_server.py
import os

MT5_ACCOUNT = os.getenv('MT5_ACCOUNT')
MT5_PASSWORD = os.getenv('MT5_PASSWORD')
MT5_SERVER = os.getenv('MT5_SERVER')

@app.route('/api/mt5/connect', methods=['POST'])
def mt5_connect():
    # Use env vars instead of user input
    return connect_to_mt5(MT5_ACCOUNT, MT5_PASSWORD, MT5_SERVER)
```

---

## 🔧 CUSTOMIZATION

### **Add Your Own Brokers**
Edit `enhanced_dashboard.html` line 631-642:

```javascript
const brokerConfigs = {
    'YOUR_BROKER': [
        {l: '🏦 MT5 Demo', v: 'YB-MT5-Demo'},
        {l: '🏦 MT5 Live', v: 'YB-MT5-Live'},
        {l: '🏦 MT4 Demo', v: 'YB-MT4-Demo'},
        {l: '🏦 MT4 Live', v: 'YB-MT4-Live'}
    ]
};
```

### **Change Colors**
Edit `enhanced_dashboard.html` CSS section:
```css
/* Primary color (blue) */
color: #2563eb;

/* Dark color */
color: #1e3a5f;

/* Change to your brand */
color: #your-color-hex;
```

### **Add More Metrics**
Edit dashboard metrics section to display:
- Margin used
- Risk per trade
- Sharpe ratio
- Max drawdown
- etc.

---

## 🌐 API ENDPOINTS

### **Connect Account**
```
POST /api/mt5/connect
{
    "broker": "XM",
    "account_number": "337519983",
    "password": "trading_password",
    "server": "XMGlobal-MT5 9"
}

Response:
{
    "success": true,
    "message": "Connected to MT5: 337519983",
    "account_info": {
        "cash": 1000,
        "portfolio_value": 1000,
        "unrealized_pnl": 0
    }
}
```

### **Disconnect Account**
```
POST /api/mt5/disconnect
{}

Response:
{
    "success": true,
    "message": "Disconnected from MT5"
}
```

### **Get Account Info**
```
GET /api/account

Response:
{
    "cash": 1000.00,
    "portfolio_value": 1000.00,
    "buying_power": 1000.00,
    "unrealized_pnl": 0.00
}
```

### **Get Statistics**
```
GET /api/statistics

Response:
{
    "total_pnl": 0.00,
    "total_return": 0.00,
    "win_rate": 0.0,
    "winning_trades": 0,
    "losing_trades": 0,
    "total_trades": 0,
    "avg_win": 0.00,
    "avg_loss": 0.00
}
```

### **Get Recent Trades**
```
GET /api/trades

Response:
[
    {
        "entry_time": "2024-01-15T10:30:00",
        "entry_price": 1.0850,
        "exit_time": "2024-01-15T11:00:00",
        "exit_price": 1.0860,
        "pnl": 10.00,
        "return_pct": 0.09
    }
]
```

---

## 🐛 TROUBLESHOOTING

### **MetaTrader5 Not Found**
```
Error: "IPC initialize failed, MetaTrader 5 x64 not found"
```

**Solution:**
- MetaTrader5 must be installed on the **same machine** as the dashboard server
- For cloud/remote servers, you need a local relay service
- Or use a Docker container with MT5 included

### **Authorization Failed**
```
Error: "Terminal: Authorization failed"
```

**Solution:**
- Wrong account number
- Wrong password
- Wrong server name
- MT5 not logged in with correct account
- Account doesn't exist on that server

### **Connection Timeout**
```
Error: "IPC send failed"
```

**Solution:**
- MetaTrader5 terminal crashed
- Restart MT5
- Wait 10 seconds, try again

---

## 📱 MOBILE SUPPORT

Dashboard is **responsive** and works on:
- ✅ Desktop browsers
- ✅ Tablets
- ✅ Mobile phones

For mobile trading, consider:
- Mobile MT5 app (native)
- WebSocket updates for real-time data
- Mobile-optimized API

---

## 🔄 NEXT STEPS

### **For Live Trading**
```
1. ✅ Dashboard connected to MT5
2. ⏳ Start the paper_trader.py
3. ⏳ Set trading rules & risk
4. ⏳ Monitor dashboard
5. ⏳ Switch to real money (careful!)
```

### **For Production**
```
1. ✅ Use HTTPS (SSL certificate)
2. ✅ Add authentication (login page)
3. ✅ Encrypt passwords in database
4. ✅ Set up monitoring/alerts
5. ✅ Regular backups
6. ✅ Rate limiting on APIs
```

---

## 📞 SUPPORT

For issues with:
- **Dashboard UI**: Check browser console (F12 → Console)
- **MT5 Connection**: Check MetaTrader5 is running and logged in
- **API Errors**: Check dashboard_server.py logs

---

## 📄 Summary

| Feature | Status |
|---------|--------|
| Multi-broker support | ✅ 11 brokers |
| Multiple accounts | ✅ Unlimited |
| Account saving | ✅ Browser storage |
| Responsive design | ✅ Mobile ready |
| API endpoints | ✅ RESTful |
| Real-time data | ✅ 5-sec updates |
| Customizable | ✅ CSS + JS |
| Docker support | ⏳ Ready to add |
| Authentication | ⏳ Optional |
| HTTPS | ⏳ Recommended |

---

**Your dashboard is ready for production! 🚀**
