import yfinance as yf
import pandas as pd
import time
from datetime import datetime, timedelta
from config import COMMODITIES, DEMO, STRATEGY, RISK_MANAGEMENT


class DemoTrader:
    """Paper trading simulator for real-time market data"""

    def __init__(self):
        self.cash = DEMO['initial_cash']
        self.positions = {}
        self.trades = []
        self.portfolio_value = DEMO['initial_cash']
        self.start_time = datetime.now()

    def get_live_data(self, symbols, period='1y'):
        """Fetch the latest data for all symbols"""
        try:
            data = yf.download(symbols, period=period, progress=False)
            return data
        except Exception as e:
            print(f'Error fetching data: {e}')
            return None

    def calculate_indicators(self, prices):
        """Calculate technical indicators"""
        df = pd.DataFrame({'close': prices})

        df['sma_short'] = df['close'].rolling(STRATEGY['short_ma_period']).mean()
        df['sma_long'] = df['close'].rolling(STRATEGY['long_ma_period']).mean()

        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(STRATEGY['rsi_period']).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(STRATEGY['rsi_period']).mean()
        rs = gain / loss
        df['rsi'] = 100 - (100 / (1 + rs))

        return df

    def check_signals(self, symbol, df):
        """Check for buy/sell signals"""
        if len(df) < STRATEGY['long_ma_period']:
            return None

        current = df.iloc[-1]
        previous = df.iloc[-2] if len(df) > 1 else None

        if previous is None:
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

    def execute_trade(self, symbol, signal, price):
        """Execute a trade"""
        if signal == 'BUY' and len(self.positions) < RISK_MANAGEMENT['max_positions']:
            if self.cash >= RISK_MANAGEMENT['position_size']:
                position_size = RISK_MANAGEMENT['position_size'] / price
                self.positions[symbol] = {
                    'entry_price': price,
                    'size': position_size,
                    'entry_time': datetime.now(),
                    'type': 'long'
                }
                self.cash -= RISK_MANAGEMENT['position_size']
                self.trades.append({
                    'timestamp': datetime.now(),
                    'symbol': symbol,
                    'type': 'BUY',
                    'price': price,
                    'size': position_size,
                    'cash_remaining': self.cash
                })
                print(f'[BUY] {symbol} @ ${price:.2f} | Size: {position_size:.4f} | Cash: ${self.cash:.2f}')

        elif signal == 'SELL' and symbol in self.positions:
            pos = self.positions[symbol]
            pnl = (price - pos['entry_price']) * pos['size']
            self.cash += (price * pos['size'])

            self.trades.append({
                'timestamp': datetime.now(),
                'symbol': symbol,
                'type': 'SELL',
                'price': price,
                'size': pos['size'],
                'pnl': pnl,
                'cash_remaining': self.cash
            })
            print(f'[SELL] {symbol} @ ${price:.2f} | P&L: ${pnl:.2f} | Cash: ${self.cash:.2f}')

            del self.positions[symbol]

    def check_stops(self):
        """Check for stop loss / take profit"""
        symbols_to_remove = []

        for symbol, pos in self.positions.items():
            current_price = yf.download(symbol, period='1d', progress=False)['Close'].iloc[-1]

            if pos['type'] == 'long':
                stop_price = pos['entry_price'] * (1 - RISK_MANAGEMENT['stop_loss_pct'] / 100)
                target_price = pos['entry_price'] * (1 + RISK_MANAGEMENT['take_profit_pct'] / 100)

                if current_price <= stop_price or current_price >= target_price:
                    pnl = (current_price - pos['entry_price']) * pos['size']
                    self.cash += (current_price * pos['size'])

                    reason = 'STOP LOSS' if current_price <= stop_price else 'TAKE PROFIT'
                    print(f'[{reason}] {symbol} @ ${current_price:.2f} | P&L: ${pnl:.2f}')

                    symbols_to_remove.append(symbol)

        for symbol in symbols_to_remove:
            del self.positions[symbol]

    def calculate_portfolio_value(self):
        """Calculate total portfolio value"""
        value = self.cash

        for symbol, pos in self.positions.items():
            current_price = yf.download(symbol, period='1d', progress=False)['Close'].iloc[-1]
            value += current_price * pos['size']

        return value

    def print_status(self):
        """Print current portfolio status"""
        self.portfolio_value = self.calculate_portfolio_value()
        return_pct = ((self.portfolio_value - DEMO['initial_cash']) / DEMO['initial_cash']) * 100

        print(f'\n--- Portfolio Status ---')
        print(f'Cash: ${self.cash:.2f}')
        print(f'Portfolio Value: ${self.portfolio_value:.2f}')
        print(f'Return: {return_pct:.2f}%')
        print(f'Open Positions: {len(self.positions)}')
        if self.positions:
            for symbol, pos in self.positions.items():
                print(f'  {symbol}: {pos["size"]:.4f} @ ${pos["entry_price"]:.2f}')

    def run_demo(self, duration_minutes=60):
        """Run the demo trader"""
        print(f'\n{"="*60}')
        print('DEMO TRADING (Paper Trading)')
        print(f'{"="*60}')
        print(f'Starting Capital: ${DEMO["initial_cash"]:.2f}')
        print(f'Duration: {duration_minutes} minutes')

        end_time = datetime.now() + timedelta(minutes=duration_minutes)

        while datetime.now() < end_time:
            print(f'\n[{datetime.now().strftime("%H:%M:%S")}] Checking signals...')

            try:
                for symbol, name in COMMODITIES.items():
                    df = self.get_live_data(symbol, period='1y')

                    if df is not None and not df.empty:
                        prices = df[symbol]['Close'] if isinstance(df, pd.DataFrame) and symbol in df.columns else df['Close']
                        df_indicators = self.calculate_indicators(prices)
                        signal = self.check_signals(symbol, df_indicators)

                        if signal:
                            current_price = prices.iloc[-1]
                            self.execute_trade(symbol, signal, current_price)

                self.check_stops()
                self.print_status()

            except Exception as e:
                print(f'Error in trading loop: {e}')

            time.sleep(DEMO['update_interval'])

        print(f'\n{"="*60}')
        print('DEMO SESSION COMPLETE')
        print(f'{"="*60}')
        self.print_status()
        print(f'Total Trades: {len(self.trades)}')


if __name__ == '__main__':
    trader = DemoTrader()
    trader.run_demo(duration_minutes=5)  # Run for 5 minutes as demo
