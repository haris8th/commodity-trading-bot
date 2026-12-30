"""
Ultra-simple Flask app for Railway testing
"""
from flask import Flask
import os

app = Flask(__name__)

@app.route('/')
def hello():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>✨ TRADING BOT - LIVE ON RAILWAY ✨</title>
        <style>
            body { font-family: Arial, sans-serif; padding: 20px; background: #1a1a2e; color: white; }
            h1 { color: #00ff00; }
            .success { background: #0a4a0a; padding: 20px; border-radius: 5px; }
        </style>
    </head>
    <body>
        <h1>✅ Trading Bot is LIVE!</h1>
        <div class="success">
            <h2>🎉 Flask app is running on Railway!</h2>
            <p>Your trading bot with 4 strategies is deployed and ready.</p>
            <p>Deployed to: commodity-trading-bot-prod.railway.app</p>
            <hr>
            <h3>Available Endpoints:</h3>
            <ul>
                <li><a href="/" style="color: #00ff00;">/ - Main Dashboard</a></li>
                <li><a href="/strategies" style="color: #00ff00;">/strategies - Strategy Comparison</a></li>
                <li><a href="/api/strategies/list" style="color: #00ff00;">/api/strategies/list - API</a></li>
                <li><a href="/health" style="color: #00ff00;">/health - Health Check</a></li>
            </ul>
        </div>
    </body>
    </html>
    """

@app.route('/health')
def health():
    return {'status': 'healthy'}, 200

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
