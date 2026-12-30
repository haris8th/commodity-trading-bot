# Live Deployment Guide

How to deploy your trading bot to a live production server.

---

## 🌐 **Deployment Options**

### **Option 1: AWS EC2 (Recommended for Production)**
- ✅ Always-on instance
- ✅ Scales easily
- ✅ Professional hosting
- ✅ Cost: ~$10-30/month for small instance

### **Option 2: Heroku (Easiest Setup)**
- ✅ No server management
- ✅ Auto-scaling
- ✅ Free tier available
- ✅ Cost: Free or $7+/month

### **Option 3: DigitalOcean (Good Balance)**
- ✅ Affordable droplets
- ✅ Simple to set up
- ✅ Good performance
- ✅ Cost: $4-6/month

### **Option 4: Your Own Server (Most Control)**
- ✅ Full control
- ✅ Run multiple bots
- ✅ No monthly fees (just electricity)
- ⚠️ Requires technical knowledge

---

## 📋 **Pre-Deployment Checklist**

Before deploying, ensure you have:

- ✅ All strategy files uploaded
- ✅ Dashboard files ready
- ✅ MT5 account credentials secure
- ✅ Database configured (if needed)
- ✅ Python 3.11+ installed on server
- ✅ Git repository configured
- ✅ SSL certificate (for HTTPS)

---

## 🚀 **OPTION 1: AWS EC2 Deployment (Step-by-Step)**

### **Step 1: Launch EC2 Instance**

1. Go to AWS Console → EC2
2. Click "Launch Instance"
3. Choose **Ubuntu 22.04 LTS** (free tier eligible)
4. Instance type: `t3.micro` (free tier)
5. Configure security group:
   - Allow SSH (port 22) from your IP
   - Allow HTTP (port 80) - for web
   - Allow HTTPS (port 443) - secure
6. Create/use key pair
7. Launch instance

### **Step 2: Connect to Instance**

```bash
ssh -i your-key.pem ubuntu@your-instance-ip
```

### **Step 3: Install Dependencies**

```bash
# Update system
sudo apt update
sudo apt upgrade -y

# Install Python and pip
sudo apt install python3-pip python3-venv git -y

# Install MetaTrader5 dependencies
sudo apt install build-essential libssl-dev libffi-dev python3-dev -y
```

### **Step 4: Clone Your Repository**

```bash
git clone https://github.com/yourusername/commodity-trading-bot.git
cd commodity-trading-bot
```

### **Step 5: Set Up Virtual Environment**

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### **Step 6: Configure Environment Variables**

```bash
nano .env
```

Add:
```
MT5_ACCOUNT=337519983
MT5_PASSWORD=your_password
MT5_SERVER=XMGlobal-MT5 9
FLASK_ENV=production
FLASK_HOST=0.0.0.0
FLASK_PORT=5000
```

### **Step 7: Set Up as Service (Auto-start)**

Create service file:
```bash
sudo nano /etc/systemd/system/trading-bot.service
```

Add:
```ini
[Unit]
Description=Trading Bot Service
After=network.target

[Service]
Type=simple
User=ubuntu
WorkingDirectory=/home/ubuntu/commodity-trading-bot
Environment="PATH=/home/ubuntu/commodity-trading-bot/venv/bin"
ExecStart=/home/ubuntu/commodity-trading-bot/venv/bin/python start_trading.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

### **Step 8: Enable and Start Service**

```bash
sudo systemctl enable trading-bot
sudo systemctl start trading-bot
sudo systemctl status trading-bot
```

### **Step 9: Set Up Nginx (Reverse Proxy)**

```bash
sudo apt install nginx -y
sudo nano /etc/nginx/sites-available/trading-bot
```

Add:
```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://localhost:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

Enable:
```bash
sudo ln -s /etc/nginx/sites-available/trading-bot /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

### **Step 10: Set Up HTTPS (Let's Encrypt)**

```bash
sudo apt install certbot python3-certbot-nginx -y
sudo certbot --nginx -d your-domain.com
```

---

## 🚀 **OPTION 2: Heroku Deployment (Easiest)**

### **Step 1: Install Heroku CLI**

```bash
curl https://cli-assets.heroku.com/install.sh | sh
```

### **Step 2: Create Procfile**

In project root:
```
web: python dashboard_server.py
worker: python start_trading.py
```

### **Step 3: Create requirements.txt**

```bash
pip freeze > requirements.txt
```

### **Step 4: Create Heroku App**

```bash
heroku login
heroku create your-app-name
```

### **Step 5: Set Environment Variables**

```bash
heroku config:set MT5_ACCOUNT=337519983
heroku config:set MT5_PASSWORD=your_password
heroku config:set MT5_SERVER=XMGlobal-MT5\ 9
```

### **Step 6: Deploy**

```bash
git add .
git commit -m "Deploy to production"
git push heroku main
```

### **Step 7: Access**

```
https://your-app-name.herokuapp.com
```

---

## 🚀 **OPTION 3: DigitalOcean Deployment**

### **Step 1: Create Droplet**

1. Go to DigitalOcean → Create Droplet
2. Choose **Ubuntu 22.04**
3. Select **$5/month** plan
4. Add SSH key
5. Create droplet

### **Step 2: Connect**

```bash
ssh root@your-droplet-ip
```

### **Step 3-10: Same as AWS Steps 3-10 above**

Just follow AWS EC2 steps starting from "Install Dependencies"

---

## 🔐 **Security Best Practices**

### **1. Secure Your Credentials**

Never hardcode passwords. Use environment variables:

```python
import os
MT5_ACCOUNT = os.getenv('MT5_ACCOUNT')
MT5_PASSWORD = os.getenv('MT5_PASSWORD')
MT5_SERVER = os.getenv('MT5_SERVER')
```

### **2. Use HTTPS**

Always use SSL/TLS certificates:
```bash
sudo certbot certonly --standalone -d your-domain.com
```

### **3. Firewall Configuration**

```bash
# Allow only necessary ports
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP
sudo ufw allow 443/tcp   # HTTPS
sudo ufw enable
```

### **4. Database Security**

If using database:
- Use strong passwords
- Restrict access to localhost only
- Use encrypted connections
- Regular backups

### **5. API Keys**

Store in environment variables or secrets manager:
- Never commit to Git
- Use `.env` file (add to .gitignore)
- Rotate regularly

---

## 📊 **Monitoring Your Bot**

### **Check Status**

```bash
# View logs
sudo journalctl -u trading-bot -f

# Check if running
sudo systemctl status trading-bot

# Restart if needed
sudo systemctl restart trading-bot
```

### **Monitor Dashboards**

Access from anywhere:
- Main: `https://your-domain.com`
- Strategies: `https://your-domain.com/strategies`

### **Email Alerts (Optional)**

Add to `dashboard_server.py`:
```python
import smtplib
from email.mime.text import MIMEText

def send_alert(subject, message):
    # Send email when trades happen
    # or if error occurs
```

---

## 🔄 **Continuous Integration/Deployment**

### **GitHub Actions Setup**

Create `.github/workflows/deploy.yml`:

```yaml
name: Deploy to Production

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      
      - name: Deploy to Server
        env:
          DEPLOY_KEY: ${{ secrets.DEPLOY_KEY }}
          SERVER_IP: ${{ secrets.SERVER_IP }}
        run: |
          mkdir -p ~/.ssh
          echo "$DEPLOY_KEY" > ~/.ssh/id_rsa
          chmod 600 ~/.ssh/id_rsa
          ssh -o StrictHostKeyChecking=no ubuntu@$SERVER_IP 'cd commodity-trading-bot && git pull && source venv/bin/activate && pip install -r requirements.txt && systemctl restart trading-bot'
```

---

## 📈 **Scaling to Multiple Strategies**

### **Run Multiple Instances**

```bash
# Instance 1: EURUSD
python start_trading.py --symbol EURUSD --config config1.json

# Instance 2: GBPUSD
python start_trading.py --symbol GBPUSD --config config2.json

# Instance 3: AUDUSD
python start_trading.py --symbol AUDUSD --config config3.json
```

### **Load Balancer**

```nginx
upstream trading_backends {
    server localhost:5000;
    server localhost:5001;
    server localhost:5002;
}

server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://trading_backends;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

---

## 💾 **Backup Strategy**

### **Daily Backups**

```bash
# Create backup script
nano backup.sh
```

```bash
#!/bin/bash
BACKUP_DIR="/backups/trading-bot"
DATE=$(date +%Y%m%d_%H%M%S)
mkdir -p $BACKUP_DIR

# Backup database
pg_dump trading_db > $BACKUP_DIR/db_$DATE.sql

# Backup config files
tar -czf $BACKUP_DIR/config_$DATE.tar.gz /home/ubuntu/commodity-trading-bot/

# Keep only last 30 days
find $BACKUP_DIR -type f -mtime +30 -delete
```

Schedule with cron:
```bash
crontab -e
# Add: 0 2 * * * /home/ubuntu/commodity-trading-bot/backup.sh
```

---

## 🆘 **Troubleshooting**

### **Bot Won't Start**

```bash
# Check logs
sudo journalctl -u trading-bot -n 50

# Check Python errors
source venv/bin/activate
python start_trading.py
```

### **Dashboard Not Loading**

```bash
# Check Nginx
sudo nginx -t
sudo systemctl restart nginx

# Check if Flask is running
curl http://localhost:5000
```

### **MT5 Connection Failed**

```bash
# Ensure MT5 is running and accessible
# Check credentials in environment variables
env | grep MT5

# Test connection manually
python -c "
import MetaTrader5 as mt5
if mt5.initialize():
    print('MT5 Available')
"
```

### **Out of Memory**

```bash
# Check memory usage
free -h

# Increase swap
sudo fallocate -l 4G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
```

---

## 📋 **Deployment Checklist**

- [ ] Server set up (AWS/Heroku/DigitalOcean)
- [ ] Python and dependencies installed
- [ ] Code cloned and configured
- [ ] Environment variables set
- [ ] Service file created and enabled
- [ ] Nginx reverse proxy configured
- [ ] SSL certificate installed
- [ ] Firewall rules set
- [ ] Bot running and accessible
- [ ] Dashboards loading
- [ ] Logs being captured
- [ ] Backups configured
- [ ] Domain configured
- [ ] Monitoring alerts set up

---

## 💰 **Cost Comparison**

| Option | Startup | Monthly | Pros | Cons |
|--------|---------|---------|------|------|
| **AWS EC2** | Free | $10-30 | Reliable, scalable | Complex setup |
| **Heroku** | Free | $7-50 | Easiest setup | Less control |
| **DigitalOcean** | Free | $4-6 | Affordable | Manual setup |
| **Home Server** | $200-500 | $0 | Full control | 24/7 electricity |

---

## 🎯 **Next Steps**

1. Choose your hosting provider
2. Follow the deployment guide for your choice
3. Test the bot on production
4. Monitor logs and dashboards
5. Set up backups
6. Configure alerts

**Your trading bot will then run 24/7 automatically!** 🚀

---

## 📞 **Support**

If you encounter issues:

1. Check the logs: `sudo journalctl -u trading-bot -f`
2. Verify environment variables: `env | grep MT5`
3. Test locally first: `python start_trading.py`
4. Check documentation for your hosting provider

Happy trading! 📈💰
