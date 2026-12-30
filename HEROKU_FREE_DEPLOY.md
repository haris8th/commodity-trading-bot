# Free Heroku Deployment Guide

Deploy your trading bot to Heroku **FOR FREE** (with free tier).

---

## ✅ **STEP 1: Create Heroku Account**

1. Go to: https://www.heroku.com
2. Click "Sign up"
3. Create account with your email
4. Verify email
5. Done! ✅

---

## ✅ **STEP 2: Install Heroku CLI**

### **Windows (PowerShell):**

```powershell
# Download and run installer
Invoke-WebRequest -Uri https://cli-assets.heroku.com/branches/main/windows/heroku-windows-x64.exe -OutFile heroku-installer.exe
.\heroku-installer.exe
```

Or download manually: https://cli-assets.heroku.com/branches/main/windows/heroku-windows-x64.exe

### **Mac:**

```bash
brew tap heroku/brew && brew install heroku
```

### **Linux:**

```bash
curl https://cli-assets.heroku.com/install.sh | sh
```

### **Verify Installation:**

```bash
heroku --version
```

---

## ✅ **STEP 3: Login to Heroku**

```bash
heroku login
```

This will open your browser. Click "Log in" and authorize.

---

## ✅ **STEP 4: Prepare Your Code**

### **Files Already Created:**

- ✅ `Procfile` - Tells Heroku how to run your app
- ✅ `requirements.txt` - Python dependencies

### **Create .gitignore:**

```bash
echo ".env
*.pyc
__pycache__/
venv/
.DS_Store" > .gitignore
```

---

## ✅ **STEP 5: Initialize Git**

```bash
cd C:\dev\commodity-trading-bot

# Initialize if not already done
git init

# Add all files
git add .

# Create initial commit
git commit -m "Initial commit: Trading bot with 4 strategies"
```

---

## ✅ **STEP 6: Create Heroku App**

Choose a unique app name (lowercase, no spaces):

```bash
heroku create your-app-name

# Example:
heroku create trading-bot-2024
```

This gives you:
- **App URL**: `https://your-app-name.herokuapp.com`
- **Git remote**: Heroku will add a git remote

---

## ✅ **STEP 7: Configure Environment Variables**

Your MT5 credentials should NOT be in code. Set them as Heroku config vars:

```bash
heroku config:set FLASK_ENV=production
heroku config:set MT5_ACCOUNT=337519983
heroku config:set MT5_PASSWORD=your_password
heroku config:set MT5_SERVER=XMGlobal-MT5\ 9
```

**Security Note**: Never commit credentials to Git!

---

## ✅ **STEP 8: Deploy to Heroku**

```bash
git push heroku main
```

or if your branch is named differently:

```bash
git push heroku master
```

Watch the deployment logs scroll by - it will:
1. ✅ Install Python
2. ✅ Install dependencies
3. ✅ Build your app
4. ✅ Start the web process

---

## ✅ **STEP 9: Access Your Bot**

After deployment completes, your bot is LIVE!

**Main Dashboard:**
```
https://your-app-name.herokuapp.com
```

**Strategy Comparison:**
```
https://your-app-name.herokuapp.com/strategies
```

---

## 🔧 **HEROKU COMMANDS**

### **View Logs**

```bash
heroku logs --tail
```

### **Restart App**

```bash
heroku restart
```

### **Check Status**

```bash
heroku ps
```

### **Open App in Browser**

```bash
heroku open
```

### **View Config**

```bash
heroku config
```

### **Update Code**

```bash
# Make changes locally
# Commit to git
git add .
git commit -m "Update: improved strategies"

# Deploy
git push heroku main
```

---

## ⚠️ **IMPORTANT: Heroku Free Tier Limits**

**What You Get FREE:**
- ✅ Automatic sleep after 30 minutes of inactivity
- ✅ Limited computing hours (550 hours/month per app, ~23 days)
- ✅ No credit card required for signup
- ✅ HTTPS included
- ✅ 1 web dyno (application server)

**How to Keep It Running:**

You have ~23 days of continuous uptime per month on free tier. If your bot trades 24/7, it will sleep and wake up:
- **Sleeps** after 30 minutes of no web traffic
- **Wakes up** when someone accesses the dashboard
- **Great for**: Testing and development

**For 24/7 Non-Stop Trading:**

Upgrade to paid dyno ($7/month):

```bash
heroku ps:scale web=1:standard
```

or via Heroku dashboard.

---

## 🌐 **CUSTOM DOMAIN (Optional)**

Connect your own domain:

```bash
heroku domains:add www.yourdomain.com
heroku certs:auto:enable
```

Then update your DNS records to point to Heroku (Heroku will tell you how).

---

## 🚀 **AFTER DEPLOYMENT**

### **Test Everything:**

1. ✅ Open main dashboard
2. ✅ Click "View Strategies" button
3. ✅ Click "Back to Main Dashboard" button
4. ✅ Check if navigation works
5. ✅ View strategy comparison

### **Monitor Performance:**

```bash
# Watch logs in real-time
heroku logs --tail

# Check resource usage
heroku ps

# View config
heroku config
```

### **Troubleshoot Issues:**

```bash
# If app won't start
heroku logs --tail

# Check if Procfile is correct
cat Procfile

# Check if requirements.txt has all dependencies
cat requirements.txt
```

---

## 📊 **EXAMPLE: AFTER SUCCESSFUL DEPLOYMENT**

```
✅ App deployed!
✅ Available at: https://trading-bot-2024.herokuapp.com
✅ Main dashboard: https://trading-bot-2024.herokuapp.com
✅ Strategies: https://trading-bot-2024.herokuapp.com/strategies
✅ Connected to MT5 account: 337519983
✅ 4 strategies running
✅ Real-time dashboards live
```

---

## 💰 **COST COMPARISON**

| Service | Free | Paid |
|---------|------|------|
| **Heroku** | 550 hrs/month | $7/month (always on) |
| **Replit** | Limited | $7/month |
| **Render** | 750 hours/month | $7-50/month |
| **PythonAnywhere** | 100 MHz CPU | $5/month |

---

## 🎯 **UPGRADE TO PAID (If Needed)**

For 24/7 trading without sleep:

```bash
# Option 1: Use Heroku dashboard
# Settings → Dyno Type → Change to "Standard"

# Option 2: Command line
heroku ps:scale web=1:standard

# Cost: $7-50/month depending on tier
```

---

## 🆘 **TROUBLESHOOTING**

### **"App crashed"**

```bash
heroku logs --tail
```

Check the error message and:
1. Missing dependency? Add to requirements.txt
2. Wrong config? Run `heroku config:set NAME=value`
3. Code error? Check local testing first

### **"Cannot find module"**

```bash
# Update requirements.txt
pip freeze > requirements.txt

# Redeploy
git add requirements.txt
git commit -m "Update dependencies"
git push heroku main
```

### **"Port not available"**

The app must run on the port Heroku assigns. The code should use:

```python
port = int(os.getenv('PORT', 5000))
app.run(host='0.0.0.0', port=port)
```

This is already configured in `dashboard_server.py`!

---

## ✅ **DEPLOYMENT CHECKLIST**

- [ ] Heroku account created
- [ ] Heroku CLI installed
- [ ] Logged in with `heroku login`
- [ ] Git repo initialized
- [ ] All files committed
- [ ] `Procfile` created
- [ ] `requirements.txt` created
- [ ] `.gitignore` created
- [ ] Environment variables set
- [ ] `git push heroku main` executed
- [ ] Deployment successful
- [ ] Dashboard accessible at https://your-app-name.herokuapp.com
- [ ] Navigation works (Main → Strategies → Main)
- [ ] All 4 strategies visible

---

## 🎉 **YOU'RE LIVE!**

Your trading bot is now running on Heroku's free tier!

**Access from anywhere:**
- **Main**: https://your-app-name.herokuapp.com
- **Strategies**: https://your-app-name.herokuapp.com/strategies

**Share with others:**
- Send them the link
- They can see your dashboard
- They can view strategy performance

---

## 📞 **SUPPORT**

For issues:

1. Check Heroku logs: `heroku logs --tail`
2. Test locally first: `python start_trading.py`
3. Verify config: `heroku config`
4. Check Procfile: `cat Procfile`

Heroku documentation: https://devcenter.heroku.com

---

**Happy Trading on Heroku!** 🚀📈💰
