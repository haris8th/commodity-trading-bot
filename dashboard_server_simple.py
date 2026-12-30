"""
Simple Trading Dashboard Server - Minimal version for Railway compatibility
Serves static HTML files without complex dependencies
"""

from flask import Flask, render_template, jsonify
import os
from datetime import datetime

app = Flask(__name__, template_folder='templates')

# Simple data for dashboard
class SimpleManager:
    def __init__(self):
        self.account_balance = 10000.00
        self.portfolio_value = 10000.00
        self.total_pnl = 0.00
        self.win_rate = 0

        # Strategy data
        self.strategies = {
            'rsi': {
                'id': 'rsi',
                'name': 'RSI Strategy',
                'type': 'Oscillator',
                'total_trades': 0,
                'winning_trades': 0,
                'losing_trades': 0,
                'win_rate': 0,
                'total_pnl': 0,
                'avg_win': 0,
                'avg_loss': 0,
                'profit_factor': 0,
                'overall_score': 0
            },
            'moving_average': {
                'id': 'moving_average',
                'name': 'Moving Average Strategy',
                'type': 'Trend',
                'total_trades': 0,
                'winning_trades': 0,
                'losing_trades': 0,
                'win_rate': 0,
                'total_pnl': 0,
                'avg_win': 0,
                'avg_loss': 0,
                'profit_factor': 0,
                'overall_score': 0
            },
            'macd': {
                'id': 'macd',
                'name': 'MACD Strategy',
                'type': 'Momentum',
                'total_trades': 0,
                'winning_trades': 0,
                'losing_trades': 0,
                'win_rate': 0,
                'total_pnl': 0,
                'avg_win': 0,
                'avg_loss': 0,
                'profit_factor': 0,
                'overall_score': 0
            },
            'bollinger_bands': {
                'id': 'bollinger_bands',
                'name': 'Bollinger Bands Strategy',
                'type': 'Volatility',
                'total_trades': 0,
                'winning_trades': 0,
                'losing_trades': 0,
                'win_rate': 0,
                'total_pnl': 0,
                'avg_win': 0,
                'avg_loss': 0,
                'profit_factor': 0,
                'overall_score': 0
            }
        }

manager = SimpleManager()

@app.route('/')
def dashboard():
    """Main dashboard page"""
    try:
        return render_template('enhanced_dashboard.html')
    except Exception as e:
        return f"<h1>Trading Dashboard</h1><p>Server is running but template not found: {e}</p>", 500

@app.route('/strategies')
def strategies():
    """Strategy comparison page"""
    try:
        return render_template('strategies_dashboard.html')
    except Exception as e:
        return f"<h1>Strategies Dashboard</h1><p>Server is running but template not found: {e}</p>", 500

@app.route('/api/strategies/list')
def list_strategies():
    """List all strategies"""
    try:
        strategies_list = [
            {
                'id': name,
                'name': strategy['name'],
                'type': strategy['type'],
            }
            for name, strategy in manager.strategies.items()
        ]
        return jsonify({
            'success': True,
            'strategies': strategies_list,
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/strategies/comparison')
def get_comparison():
    """Get strategy comparison data"""
    try:
        strategies_list = []
        for name, strategy in manager.strategies.items():
            strategies_list.append({
                'id': name,
                'name': strategy['name'],
                'total_trades': strategy['total_trades'],
                'winning_trades': strategy['winning_trades'],
                'losing_trades': strategy['losing_trades'],
                'win_rate': strategy['win_rate'],
                'total_pnl': strategy['total_pnl'],
                'avg_win': strategy['avg_win'],
                'avg_loss': strategy['avg_loss'],
                'profit_factor': strategy['profit_factor'],
                'overall_score': strategy['overall_score']
            })

        return jsonify({
            'success': True,
            'strategies': strategies_list,
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/health')
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat()
    })

if __name__ == '__main__':
    # Create templates directory if it doesn't exist
    os.makedirs('templates', exist_ok=True)

    # Get port from environment variable (Railway) or default to 5000
    port = int(os.getenv('PORT', 5000))

    print('='*60)
    print('TRADING DASHBOARD SERVER (SIMPLE)')
    print('='*60)
    print(f'\nStarting server on http://localhost:{port}')
    print('\nEndpoints:')
    print(f'  Dashboard: http://localhost:{port}/')
    print(f'  Strategies: http://localhost:{port}/strategies')
    print(f'  Health: http://localhost:{port}/health')
    print('\nPress Ctrl+C to stop\n')

    app.run(debug=False, host='0.0.0.0', port=port)
