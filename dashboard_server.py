"""
Live Trading Dashboard Server
Real-time display of trades with IB account integration
"""

from flask import Flask, render_template, jsonify, request
import pandas as pd
import json
import os
from datetime import datetime, timedelta
import threading
import time

# Handle optional imports for compatibility with different environments
try:
    from ib_insync import IB, Future, util
except ImportError:
    IB = None
    Future = None
    util = None

try:
    from strategy_manager import StrategyManager
except ImportError:
    StrategyManager = None

app = Flask(__name__)

class DashboardManager:
    def __init__(self):
        self.ib = None
        self.connected = False
        self.portfolio = []
        self.trades = []
        self.account_info = {}
        self.market_data = {}
        # Initialize strategy manager if available
        self.strategy_manager = StrategyManager() if StrategyManager else None
        if hasattr(self, 'load_trades'):
            self.load_trades()

    def connect_ib(self, host='127.0.0.1', port=7497, client_id=1):
        """Connect to Interactive Brokers"""
        try:
            self.ib = IB()
            self.ib.connect(host, port, clientId=client_id)
            self.connected = True
            self.start_data_feed()
            return True
        except Exception as e:
            print(f'Error connecting to IB: {e}')
            self.connected = False
            return False

    def disconnect_ib(self):
        """Disconnect from IB"""
        if self.ib:
            self.ib.disconnect()
            self.connected = False

    def get_account_info(self):
        """Get account information from IB"""
        try:
            if self.connected and self.ib:
                account_values = self.ib.accountValues()
                self.account_info = {
                    'cash': float([v.value for v in account_values if v.tag == 'CashBalance'][0]),
                    'buying_power': float([v.value for v in account_values if v.tag == 'BuyingPower'][0]),
                    'portfolio_value': float([v.value for v in account_values if v.tag == 'NetLiquidation'][0]),
                    'unrealized_pnl': float([v.value for v in account_values if v.tag == 'UnrealizedPnL'][0]),
                }
                return self.account_info
        except Exception as e:
            print(f'Error getting account info: {e}')

        return self.account_info

    def get_portfolio(self):
        """Get current open positions"""
        try:
            if self.connected and self.ib:
                portfolio = self.ib.portfolio()
                self.portfolio = [
                    {
                        'symbol': pos.contract.symbol,
                        'position': pos.position,
                        'market_price': pos.marketPrice,
                        'market_value': pos.marketValue,
                        'avg_cost': pos.averageCost,
                        'unrealized_pnl': pos.unrealizedPNL,
                        'realized_pnl': pos.realizedPNL,
                    }
                    for pos in portfolio
                ]
                return self.portfolio
        except Exception as e:
            print(f'Error getting portfolio: {e}')

        return self.portfolio

    def get_market_data(self, symbol):
        """Get live market data"""
        try:
            if self.connected and self.ib:
                contract = Future(symbol=symbol, exchange='NYMEX', currency='USD')
                ticker = self.ib.reqMktData(contract)
                self.ib.sleep(1)

                if ticker:
                    self.market_data[symbol] = {
                        'symbol': symbol,
                        'bid': ticker.bid,
                        'ask': ticker.ask,
                        'last': ticker.last,
                        'high': ticker.high,
                        'low': ticker.low,
                        'close': ticker.close,
                        'volume': ticker.volume,
                        'timestamp': datetime.now().isoformat()
                    }
                    return self.market_data[symbol]
        except Exception as e:
            print(f'Error getting market data: {e}')

        return self.market_data.get(symbol, {})

    def load_trades(self):
        """Load paper trading trades"""
        try:
            if os.path.exists('paper_trading_log_GC=F.json'):
                with open('paper_trading_log_GC=F.json', 'r') as f:
                    data = json.load(f)
                    self.trades.extend(data.get('trades', []))

            if os.path.exists('paper_trading_log_CL=F.json'):
                with open('paper_trading_log_CL=F.json', 'r') as f:
                    data = json.load(f)
                    self.trades.extend(data.get('trades', []))
        except Exception as e:
            print(f'Error loading trades: {e}')

    def get_statistics(self):
        """Calculate trading statistics"""
        if not self.trades:
            return {
                'total_trades': 0,
                'winning_trades': 0,
                'losing_trades': 0,
                'win_rate': 0,
                'total_pnl': 0,
                'avg_win': 0,
                'avg_loss': 0,
            }

        df = pd.DataFrame(self.trades)
        total_pnl = df['pnl'].sum()
        winning = len(df[df['pnl'] > 0])
        losing = len(df[df['pnl'] < 0])

        return {
            'total_trades': len(df),
            'winning_trades': winning,
            'losing_trades': losing,
            'win_rate': (winning / len(df) * 100) if len(df) > 0 else 0,
            'total_pnl': float(total_pnl),
            'avg_win': float(df[df['pnl'] > 0]['pnl'].mean()) if winning > 0 else 0,
            'avg_loss': float(df[df['pnl'] < 0]['pnl'].mean()) if losing > 0 else 0,
        }

    def start_data_feed(self):
        """Start background data feed"""
        def feed():
            while self.connected:
                try:
                    self.get_account_info()
                    self.get_portfolio()
                    self.get_market_data('GC')
                    self.get_market_data('CL')
                    time.sleep(5)  # Update every 5 seconds
                except Exception as e:
                    print(f'Error in data feed: {e}')
                    time.sleep(5)

        thread = threading.Thread(target=feed, daemon=True)
        thread.start()

# Initialize manager
# Initialize manager lazily to avoid startup errors
manager = None

def get_manager():
    global manager
    if manager is None:
        try:
            manager = DashboardManager()
        except Exception as e:
            print(f"Error initializing DashboardManager: {e}")
            # Create a minimal manager object
            manager = DashboardManager.__new__(DashboardManager)
            manager.ib = None
            manager.connected = False
            manager.portfolio = []
            manager.trades = []
            manager.account_info = {}
            manager.market_data = {}
            manager.strategy_manager = None
    return manager

# Update all references to manager to use get_manager()
# This will be called in route handlers

# Routes
@app.route('/')
def dashboard():
    """Serve enhanced premium dashboard"""
    return render_template('enhanced_dashboard.html')

@app.route('/api/status')
def api_status():
    """Get connection status"""
    return jsonify({
        'connected': manager.connected,
        'ib_connected': manager.connected,
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/account')
def api_account():
    """Get account info"""
    return jsonify(manager.get_account_info())

@app.route('/api/portfolio')
def api_portfolio():
    """Get current positions"""
    return jsonify(manager.get_portfolio())

@app.route('/api/trades')
def api_trades():
    """Get recent trades"""
    # Get last 50 trades
    trades = sorted(manager.trades,
                   key=lambda x: x.get('exit_time', x.get('entry_time', '')),
                   reverse=True)[:50]
    return jsonify(trades)

@app.route('/api/statistics')
def api_statistics():
    """Get trading statistics"""
    return jsonify(manager.get_statistics())

@app.route('/api/market/<symbol>')
def api_market(symbol):
    """Get market data for symbol"""
    return jsonify(manager.get_market_data(symbol))

@app.route('/api/connect', methods=['POST'])
def api_connect():
    """Connect to IB"""
    success = manager.connect_ib()
    return jsonify({
        'success': success,
        'message': 'Connected to IB Gateway' if success else 'Failed to connect',
        'connected': manager.connected
    })

@app.route('/api/disconnect', methods=['POST'])
def api_disconnect():
    """Disconnect from IB"""
    manager.disconnect_ib()
    return jsonify({
        'success': True,
        'connected': manager.connected
    })

@app.route('/api/mt5/connect', methods=['POST'])
def api_mt5_connect():
    """Connect to MT5 account (XM, etc.)"""
    try:
        import MetaTrader5 as mt5

        data = request.json
        account_number = data.get('account_number')
        password = data.get('password')
        server = data.get('server', 'XMGlobal-MT5')

        # Initialize MT5
        if not mt5.initialize():
            return jsonify({
                'success': False,
                'message': f'MT5 initialization failed: {mt5.last_error()}'
            })

        # Connect to account
        authorized = mt5.login(
            login=int(account_number),
            password=password,
            server=server
        )

        if authorized:
            account_info = mt5.account_info()
            manager.account_info = {
                'cash': float(account_info.balance),
                'buying_power': float(account_info.margin_free),
                'portfolio_value': float(account_info.equity),
                'unrealized_pnl': float(account_info.profit),
            }

            return jsonify({
                'success': True,
                'message': f'Connected to MT5: {account_number} on {server}',
                'account_info': manager.account_info,
                'connected': True
            })
        else:
            return jsonify({
                'success': False,
                'message': f'MT5 login failed: {mt5.last_error()}'
            })

    except ImportError:
        return jsonify({
            'success': False,
            'message': 'MetaTrader5 not installed. Run: pip install MetaTrader5'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': f'Connection error: {str(e)}'
        })

@app.route('/api/mt5/disconnect', methods=['POST'])
def api_mt5_disconnect():
    """Disconnect from MT5"""
    try:
        import MetaTrader5 as mt5
        mt5.shutdown()
        return jsonify({
            'success': True,
            'message': 'Disconnected from MT5'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        })

# ===== STRATEGY MANAGEMENT ENDPOINTS =====

@app.route('/strategies')
def strategies_page():
    """Serve strategy comparison dashboard"""
    return render_template('strategies_dashboard.html')

@app.route('/api/strategies/comparison')
def get_strategies_comparison():
    """Get comparison data for all strategies"""
    try:
        rankings = manager.strategy_manager.compare_strategies()
        return jsonify({
            'success': True,
            'timestamp': datetime.now().isoformat(),
            'rankings': rankings,
            'best_strategy': manager.strategy_manager.get_winning_strategy(),
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/api/strategies/signals', methods=['POST'])
def get_strategy_signals():
    """Get signals from all strategies for given OHLC data"""
    try:
        data = request.json
        ohlc_data = data.get('ohlc_data', [])

        signals = manager.strategy_manager.get_all_signals(ohlc_data)

        return jsonify({
            'success': True,
            'signals': signals,
            'timestamp': datetime.now().isoformat(),
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/api/strategies/record-trade', methods=['POST'])
def record_strategy_trade():
    """Record trade result for a strategy"""
    try:
        data = request.json
        strategy_name = data.get('strategy_name')
        entry_price = data.get('entry_price')
        exit_price = data.get('exit_price')
        side = data.get('side')  # 1 for BUY, -1 for SELL

        manager.strategy_manager.record_trade_result(
            strategy_name, entry_price, exit_price, side
        )

        return jsonify({
            'success': True,
            'message': f'Trade recorded for {strategy_name}',
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/api/strategies/list')
def list_strategies():
    """List all available strategies"""
    try:
        strategies_list = []
        for name, strategy in manager.strategy_manager.strategies.items():
            strategies_list.append({
                'id': name,
                'name': strategy.name,
            })

        return jsonify({
            'success': True,
            'strategies': strategies_list,
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

if __name__ == '__main__':
    # Create templates directory if it doesn't exist
    os.makedirs('templates', exist_ok=True)

    # Get port from environment variable (Railway) or default to 5000
    port = int(os.getenv('PORT', 5000))

    print('='*60)
    print('TRADING DASHBOARD SERVER')
    print('='*60)
    print(f'\nStarting server on http://localhost:{port}')
    print('\nOptions:')
    print(f'  1. Paper Trading Dashboard: http://localhost:{port}')
    print('  2. Connect to IB account: Click "Connect to IB" button')
    print('  3. View live trades: Updates every 5 seconds')
    print('\nPress Ctrl+C to stop\n')

    app.run(debug=False, host='0.0.0.0', port=port)
