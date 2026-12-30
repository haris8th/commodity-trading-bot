"""
MT4/MT5 Account Connector for XM and other brokers
Connects to MT4/MT5 via ZeroMQ or direct API
"""

import MetaTrader5 as mt5
import pandas as pd
import json
import os
from datetime import datetime, timedelta


class MT5Connector:
    """
    Connect to MT5 account (XM, FXCM, Pepperstone, etc.)
    Supports both Demo and Live accounts
    """

    def __init__(self, account_number=None, password=None, server="XM.COM"):
        """
        Initialize MT5 connection

        Args:
            account_number: Your XM account number (e.g., 123456789)
            password: Your MT5 password
            server: Broker server (e.g., "XMGlobal-MT5" for XM)
        """
        self.account_number = account_number
        self.password = password
        self.server = server
        self.connected = False
        self.account_info = {}

    def connect(self):
        """Connect to MT5 terminal"""
        try:
            if not mt5.initialize():
                print(f"❌ MT5 initialization failed: {mt5.last_error()}")
                return False

            # Connect to account
            authorized = mt5.login(
                login=self.account_number,
                password=self.password,
                server=self.server
            )

            if authorized:
                self.connected = True
                print(f"✅ Connected to MT5: {self.account_number} on {self.server}")
                self.get_account_info()
                return True
            else:
                print(f"❌ MT5 login failed: {mt5.last_error()}")
                return False

        except Exception as e:
            print(f"❌ Connection error: {e}")
            return False

    def disconnect(self):
        """Disconnect from MT5"""
        try:
            mt5.shutdown()
            self.connected = False
            print("✓ MT5 disconnected")
        except Exception as e:
            print(f"Error disconnecting: {e}")

    def get_account_info(self):
        """Get account information"""
        try:
            account_info = mt5.account_info()
            if account_info:
                self.account_info = {
                    'balance': account_info.balance,
                    'equity': account_info.equity,
                    'margin': account_info.margin,
                    'margin_free': account_info.margin_free,
                    'margin_level': account_info.margin_level,
                    'profit': account_info.profit,
                    'name': account_info.name,
                    'currency': account_info.currency,
                }
                return self.account_info
        except Exception as e:
            print(f"Error getting account info: {e}")

        return self.account_info

    def get_positions(self):
        """Get current open positions"""
        try:
            positions = mt5.positions_get()
            if positions:
                position_list = []
                for pos in positions:
                    position_list.append({
                        'ticket': pos.ticket,
                        'symbol': pos.symbol,
                        'type': 'BUY' if pos.type == 0 else 'SELL',
                        'volume': pos.volume,
                        'open_price': pos.price_open,
                        'current_price': pos.price_current,
                        'sl': pos.sl,
                        'tp': pos.tp,
                        'profit': pos.profit,
                        'swap': pos.swap,
                        'commission': pos.commission,
                        'open_time': pos.time,
                    })
                return position_list
        except Exception as e:
            print(f"Error getting positions: {e}")

        return []

    def get_symbol_data(self, symbol, timeframe=1440):
        """
        Get historical data for symbol
        timeframe: 1440 = daily, 60 = 1-hour, etc.
        """
        try:
            # Request bars
            bars = mt5.copy_rates_from_pos(symbol, timeframe, 0, 100)

            if bars is None or len(bars) == 0:
                print(f"No data for {symbol}")
                return None

            # Convert to DataFrame
            df = pd.DataFrame(bars)
            df['time'] = pd.to_datetime(df['time'], unit='s')
            df = df[['time', 'open', 'high', 'low', 'close', 'tick_volume', 'real_volume']]
            df.columns = ['time', 'open', 'high', 'low', 'close', 'volume', 'real_volume']

            return df

        except Exception as e:
            print(f"Error getting data: {e}")
            return None

    def place_buy_order(self, symbol, volume, entry_price, stop_loss, take_profit, comment=""):
        """Place a BUY order"""
        try:
            request = {
                "action": mt5.TRADE_ACTION_DEAL,
                "symbol": symbol,
                "volume": volume,
                "type": mt5.ORDER_TYPE_BUY,
                "price": entry_price,
                "sl": stop_loss,
                "tp": take_profit,
                "deviation": 20,
                "magic": 123456,
                "comment": comment,
                "type_filling": mt5.ORDER_FILLING_IOC,
            }

            result = mt5.order_send(request)

            if result.retcode == mt5.TRADE_RETCODE_DONE:
                print(f"✅ BUY Order placed: {symbol} {volume} @ {entry_price}")
                return result
            else:
                print(f"❌ Order failed: {result.comment}")
                return None

        except Exception as e:
            print(f"Error placing order: {e}")
            return None

    def place_sell_order(self, symbol, volume, entry_price, stop_loss, take_profit, comment=""):
        """Place a SELL order"""
        try:
            request = {
                "action": mt5.TRADE_ACTION_DEAL,
                "symbol": symbol,
                "volume": volume,
                "type": mt5.ORDER_TYPE_SELL,
                "price": entry_price,
                "sl": stop_loss,
                "tp": take_profit,
                "deviation": 20,
                "magic": 123456,
                "comment": comment,
                "type_filling": mt5.ORDER_FILLING_IOC,
            }

            result = mt5.order_send(request)

            if result.retcode == mt5.TRADE_RETCODE_DONE:
                print(f"✅ SELL Order placed: {symbol} {volume} @ {entry_price}")
                return result
            else:
                print(f"❌ Order failed: {result.comment}")
                return None

        except Exception as e:
            print(f"Error placing order: {e}")
            return None

    def close_position(self, ticket, volume=None, comment=""):
        """Close an open position"""
        try:
            position = mt5.positions_get(ticket=ticket)
            if not position:
                print(f"Position {ticket} not found")
                return None

            pos = position[0]
            close_volume = volume or pos.volume
            order_type = mt5.ORDER_TYPE_SELL if pos.type == 0 else mt5.ORDER_TYPE_BUY

            request = {
                "action": mt5.TRADE_ACTION_DEAL,
                "symbol": pos.symbol,
                "volume": close_volume,
                "type": order_type,
                "position": ticket,
                "price": mt5.symbol_info_tick(pos.symbol).bid if order_type == mt5.ORDER_TYPE_SELL else mt5.symbol_info_tick(pos.symbol).ask,
                "deviation": 20,
                "magic": 123456,
                "comment": comment,
                "type_filling": mt5.ORDER_FILLING_IOC,
            }

            result = mt5.order_send(request)

            if result.retcode == mt5.TRADE_RETCODE_DONE:
                print(f"✅ Position {ticket} closed")
                return result
            else:
                print(f"❌ Close failed: {result.comment}")
                return None

        except Exception as e:
            print(f"Error closing position: {e}")
            return None

    def get_market_data(self, symbols=['GOLD', 'CRUDE OIL']):
        """Get current market data for symbols"""
        try:
            data = {}
            for symbol in symbols:
                tick = mt5.symbol_info_tick(symbol)
                if tick:
                    data[symbol] = {
                        'bid': tick.bid,
                        'ask': tick.ask,
                        'last': tick.last,
                        'time': datetime.fromtimestamp(tick.time).isoformat(),
                    }
            return data
        except Exception as e:
            print(f"Error getting market data: {e}")
            return {}


class MT4Connector:
    """
    MT4 Connection via ZeroMQ
    Requires EA running on MT4 for order management
    """

    def __init__(self, host='localhost', port=5555):
        """
        Initialize MT4 ZeroMQ connector
        Requires running ZeroMQ EA on MT4
        """
        self.host = host
        self.port = port
        self.connected = False

    def connect(self):
        """Connect via ZeroMQ"""
        try:
            import zmq
            self.context = zmq.Context()
            self.socket = self.context.socket(zmq.REQ)
            self.socket.connect(f"tcp://{self.host}:{self.port}")
            self.socket.setsockopt(zmq.RCVTIMEO, 5000)
            self.connected = True
            print("✅ Connected to MT4 via ZeroMQ")
            return True
        except ImportError:
            print("❌ ZeroMQ not installed. Install with: pip install zmq")
            return False
        except Exception as e:
            print(f"❌ Connection error: {e}")
            return False

    def send_order(self, order_data):
        """Send order to MT4"""
        try:
            self.socket.send_json(order_data)
            response = self.socket.recv_json()
            return response
        except Exception as e:
            print(f"Error sending order: {e}")
            return None


def demo_xm_connection():
    """Example: Connect to XM Demo Account"""

    print("="*60)
    print("XM ACCOUNT CONNECTION EXAMPLE")
    print("="*60)

    # Configuration for XM Demo
    XM_DEMO_CONFIG = {
        'account_number': 123456789,  # Your XM demo account
        'password': 'your_mt5_password',
        'server': 'XMGlobal-MT5'  # XM server name
    }

    print(f"\n1. Connecting to XM Demo Account...")
    connector = MT5Connector(**XM_DEMO_CONFIG)

    if connector.connect():
        print(f"\n2. Account Information:")
        info = connector.get_account_info()
        for key, value in info.items():
            print(f"   {key}: {value}")

        print(f"\n3. Current Positions:")
        positions = connector.get_positions()
        if positions:
            for pos in positions:
                print(f"   {pos['symbol']}: {pos['volume']} @ {pos['open_price']}")
        else:
            print("   No open positions")

        print(f"\n4. Market Data:")
        data = connector.get_market_data()
        for symbol, prices in data.items():
            print(f"   {symbol}: Bid={prices['bid']} Ask={prices['ask']}")

        # Example: Place a demo trade
        # result = connector.place_buy_order(
        #     symbol='XAUUSD',
        #     volume=1.0,
        #     entry_price=2050.00,
        #     stop_loss=2045.00,
        #     take_profit=2060.00,
        #     comment='Demo Trade from Python'
        # )

        connector.disconnect()
    else:
        print("Failed to connect to XM account")


if __name__ == '__main__':
    # Install MetaTrader5: pip install MetaTrader5
    demo_xm_connection()
