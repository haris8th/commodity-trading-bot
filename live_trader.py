import pandas as pd
import time
from datetime import datetime, timedelta
from config import COMMODITIES, STRATEGY, RISK_MANAGEMENT
from ib_insync import *


class LiveTrader:
    """Live trading with real broker account connection (Interactive Brokers)"""

    def __init__(self, host='127.0.0.1', port=7497, client_id=1):
        """
        Initialize live trader with IB connection

        Args:
            host: IB Gateway/TWS host (default: localhost)
            port: IB Gateway/TWS port (7497 for live, 7496 for paper)
            client_id: Unique client ID for this connection
        """
        self.ib = IB()
        self.host = host
        self.port = port
        self.client_id = client_id
        self.connected = False
        self.positions = {}
        self.trades = []
        self.portfolio_value = 0
        self.start_time = datetime.now()

        # Define contracts for commodities
        self.contracts = {
            'GC=F': Commodity(symbol='GC', exchange='NYMEX', currency='USD'),  # Gold
            'CL=F': Commodity(symbol='CL', exchange='NYMEX', currency='USD'),  # Crude Oil
        }

    def connect(self):
        """Connect to Interactive Brokers"""
        try:
            print(f'Connecting to IB Gateway at {self.host}:{self.port}...')
            self.ib.connect(self.host, self.port, clientId=self.client_id)
            self.connected = True
            print('✓ Connected to Interactive Brokers')
            return True
        except Exception as e:
            print(f'✗ Connection failed: {e}')
            print('Make sure IB Gateway or TWS is running and accepting connections')
            self.connected = False
            return False

    def disconnect(self):
        """Disconnect from Interactive Brokers"""
        if self.connected:
            self.ib.disconnect()
            self.connected = False
            print('Disconnected from Interactive Brokers')

    def get_account_info(self):
        """Get account information"""
        if not self.connected:
            print('Not connected to broker')
            return None

        try:
            account = self.ib.accountValues()[0]
            portfolio = self.ib.portfolio()

            info = {
                'cash': float([v.value for v in self.ib.accountValues() if v.tag == 'CashBalance'][0]),
                'buying_power': float([v.value for v in self.ib.accountValues() if v.tag == 'BuyingPower'][0]),
                'portfolio_value': float([v.value for v in self.ib.accountValues() if v.tag == 'NetLiquidation'][0]),
                'positions': len(portfolio),
            }
            return info
        except Exception as e:
            print(f'Error getting account info: {e}')
            return None

    def calculate_indicators(self, bars):
        """Calculate technical indicators from bars"""
        df = pd.DataFrame({
            'close': [bar.close for bar in bars],
            'high': [bar.high for bar in bars],
            'low': [bar.low for bar in bars],
        })

        df['sma_short'] = df['close'].rolling(STRATEGY['short_ma_period']).mean()
        df['sma_long'] = df['close'].rolling(STRATEGY['long_ma_period']).mean()

        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(STRATEGY['rsi_period']).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(STRATEGY['rsi_period']).mean()
        rs = gain / loss
        df['rsi'] = 100 - (100 / (1 + rs))

        return df

    def get_signal(self, contract):
        """Get trading signal for a contract"""
        try:
            bars = self.ib.reqHistoricalData(
                contract,
                endDateTime='',
                durationStr='2 D',
                barSizeSetting='1 hour',
                whatToShow='TRADES',
                useRTH=False,
            )

            if len(bars) < STRATEGY['long_ma_period']:
                return None

            df = self.calculate_indicators(bars)
            current = df.iloc[-1]
            previous = df.iloc[-2] if len(df) > 1 else None

            if previous is None or pd.isna(previous['sma_short']):
                return None

            buy_signal = (
                previous['sma_short'] <= previous['sma_long'] and
                current['sma_short'] > current['sma_long'] and
                current['rsi'] < 50
            )

            sell_signal = (
                previous['sma_short'] >= previous['sma_long'] and
                current['sma_short'] < current['sma_long'] and
                current['rsi'] > 50
            )

            return 'BUY' if buy_signal else ('SELL' if sell_signal else None)

        except Exception as e:
            print(f'Error getting signal: {e}')
            return None

    def place_order(self, contract, signal):
        """
        Place order based on signal
        WARNING: This will execute with REAL money if on live account
        """
        if not self.connected:
            print('Not connected to broker')
            return False

        try:
            account_info = self.get_account_info()
            if not account_info:
                return False

            if signal == 'BUY' and len(self.positions) < RISK_MANAGEMENT['max_positions']:
                if account_info['buying_power'] < RISK_MANAGEMENT['position_size']:
                    print(f'Insufficient buying power: {account_info["buying_power"]}')
                    return False

                # Calculate quantity based on position size
                quantity = int(RISK_MANAGEMENT['position_size'] / 1000)  # Adjust for contract multiplier
                if quantity == 0:
                    quantity = 1

                order = MarketOrder('BUY', quantity)
                trade = self.ib.placeOrder(contract, order)

                print(f'[ORDER PLACED] BUY {quantity} {contract.symbol} @ market price')
                print(f'Trade Status: {trade.orderStatus.status}')

                self.trades.append({
                    'timestamp': datetime.now(),
                    'contract': contract.symbol,
                    'signal': signal,
                    'quantity': quantity,
                    'trade_id': trade.order.orderId,
                })
                return True

            elif signal == 'SELL':
                # Find open position and sell it
                for pos in self.ib.portfolio():
                    if pos.contract.symbol == contract.symbol:
                        order = MarketOrder('SELL', abs(pos.position))
                        trade = self.ib.placeOrder(pos.contract, order)

                        print(f'[ORDER PLACED] SELL {abs(pos.position)} {contract.symbol} @ market price')
                        print(f'Trade Status: {trade.orderStatus.status}')

                        return True

        except Exception as e:
            print(f'Error placing order: {e}')
            return False

    def run_live(self, check_interval=60):
        """
        Run live trading

        WARNING: This will trade with REAL MONEY on a live account
        Use paper trading first (port 7496)
        """
        if not self.connect():
            return False

        print(f'\n{"="*60}')
        print('LIVE TRADING')
        print(f'{"="*60}')

        try:
            account_info = self.get_account_info()
            if account_info:
                print(f'Account Balance: ${account_info["cash"]:.2f}')
                print(f'Buying Power: ${account_info["buying_power"]:.2f}')
                print(f'Portfolio Value: ${account_info["portfolio_value"]:.2f}')

            print(f'\nMonitoring signals every {check_interval} seconds...')
            print('Press Ctrl+C to stop\n')

            while True:
                for symbol, name in COMMODITIES.items():
                    if symbol in self.contracts:
                        contract = self.contracts[symbol]
                        signal = self.get_signal(contract)

                        if signal:
                            print(f'[{datetime.now().strftime("%H:%M:%S")}] {name}: {signal} signal detected')
                            print('Place order manually in IB or modify code to auto-execute')

                time.sleep(check_interval)

        except KeyboardInterrupt:
            print('\nStopping live trader...')
        finally:
            self.disconnect()

    def print_live_positions(self):
        """Print current open positions"""
        if not self.connected:
            print('Not connected to broker')
            return

        positions = self.ib.portfolio()
        if positions:
            print('\n--- Open Positions ---')
            for pos in positions:
                print(f'{pos.contract.symbol}: {pos.position} @ {pos.marketPrice}')
        else:
            print('No open positions')


if __name__ == '__main__':
    # WARNING: Uncomment only after testing with paper trading (port 7496)
    # trader = LiveTrader(port=7497)  # 7497 for live, 7496 for paper
    # trader.run_live(check_interval=60)

    # For now, just show connection test
    trader = LiveTrader(port=7496)  # Paper trading
    if trader.connect():
        info = trader.get_account_info()
        if info:
            print('\nAccount Info:')
            print(f'  Cash: ${info["cash"]:.2f}')
            print(f'  Buying Power: ${info["buying_power"]:.2f}')
            print(f'  Portfolio: ${info["portfolio_value"]:.2f}')
        trader.disconnect()
