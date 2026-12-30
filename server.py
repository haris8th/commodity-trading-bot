from flask import Flask
import os

app = Flask(__name__)

@app.route('/')
def index():
    return '''
    <!DOCTYPE html>
    <html>
    <head><title>Trading Bot Live</title></head>
    <body style="background:#1a1a2e;color:white;font-family:Arial;padding:20px">
    <h1>✅ Trading Bot is LIVE!</h1>
    <p>Your professional commodity trading bot with 4 strategies is deployed.</p>
    </body>
    </html>
    '''

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
