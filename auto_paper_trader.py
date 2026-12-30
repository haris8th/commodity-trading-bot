"""
Automated Paper Trader - Checks for signals automatically
Runs in background and updates dashboard in real-time
"""

import pandas as pd
import yfinance as yf
import time
import json
import os
from datetime import datetime


class AutoPaperTrader:
    """Automated paper trader that checks signals continuously"""

    def __init__(self, symbol='GC=F', commodity_name='Gold'):
        self.symbol = symbol
        self.commodity_name = commodity_name
        self.log_file = f'paper_trading_log_{symbol}.json'
        self.last_check = None
        self.position = None
        self.trades = []
        self.load_trades()

    def load_trades(self):
        """Load existing trades"""
        if os.path.exists(self.log_file):
            with open(self.log_file, 'r') as f:
                data = json.load(f)
                self.trades = data.get('trades', [])
                self.position = data.get('open_position')
                print(f'✓ Loaded {len(self.trades)} trades for {self.commodity_name}')

    def save_trades(self):
        """Save trades to file"""
        data = {
            'commodity': self.commodity_name,
            'symbol': self.symbol,
            'trades': self.trades,
            'open_position': self.position,
            'last_updated': datetime.now().isoformat()
        }
        with open(self.log_file, 'w') as f:
            json.dump(data, f, indent=2)

    def fetch_data(self):
        """Fetch latest data"""
        try:
            data = yf.download(self.symbol, period='100d', progress=False)
            return data
        except Exception as e:
            print(f'Error fetching data: {e}')
            return None

    def calculate_indicators(self, data):
        """Calculate MA and ATR"""
        df = data[['Close', 'High', 'Low']].copy()
        df.columns = ['close', 'high', 'low']

        df['ma_50'] = df['close'].rolling(50).mean()

        df['tr'] = pd.concat([
            df['high'] - df['low'],
            abs(df['high'] - df['close'].shift(1)),
            abs(df['low'] - df['close'].shift(1))
        ], axis=1).max(axis=1)
        df['atr'] = df['tr'].rolling(14).mean()

        return df

    def check_signals(self, df):
        """Check for buy/sell signals"""
        if len(df) < 50:
            return None

        curr_close = df['close'].iloc[-1]
        curr_ma = df['ma_50'].iloc[-1]
        prev_close = df['close'].iloc[-2]
        prev_ma = df['ma_50'].iloc[-2]
        curr_atr = df['atr'].iloc[-1]

        if pd.isna(curr_ma) or pd.isna(prev_ma):
            return None

        # Buy signal: price crosses above MA
        if prev_close <= prev_ma and curr_close > curr_ma:
            return {
                'signal': 'BUY',
                'price': float(curr_close),
                'ma': float(curr_ma),
                'atr': float(curr_atr),
                'time': datetime.now().isoformat()
            }

        # Sell signal: price crosses below MA
        elif prev_close >= prev_ma and curr_close < curr_ma:
            return {
                'signal': 'SELL',
                'price': float(curr_close),
                'ma': float(curr_ma),
                'reason': 'MA Crossover',
                'time': datetime.now().isoformat()
            }

        # Check trailing stop if position open
        if self.position:
            trailing_stop = self.position['highest'] - (curr_atr * 2)
            if curr_close <= trailing_stop:
                return {
                    'signal': 'SELL',
                    'price': float(curr_close),
                    'reason': f'ATR Stop (${trailing_stop:.2f})',
                    'time': datetime.now().isoformat()
                }

            # Update highest
            self.position['highest'] = max(self.position['highest'], curr_close)

        return None

    def process_signal(self, signal, df):
        """Process a signal"""
        if signal['signal'] == 'BUY' and self.position is None:
            self.position = {
                'entry_price': signal['price'],
                'entry_time': signal['time'],
                'highest': signal['price'],
                'atr': signal['atr'],
                'type': 'long'
            }
            print(f'\n✅ BUY {self.commodity_name} @ ${signal["price"]:.2f}')
            print(f'   Stop: ${signal["price"] - (signal["atr"] * 2):.2f}')

        elif signal['signal'] == 'SELL' and self.position:
            entry_price = self.position['entry_price']
            exit_price = signal['price']
            pnl = exit_price - entry_price
            pnl_pct = (pnl / entry_price) * 100

            trade = {
                'entry_price': entry_price,
                'exit_price': exit_price,
                'entry_time': self.position['entry_time'],
                'exit_time': signal['time'],
                'pnl': float(pnl),
                'pnl_pct': float(pnl_pct),
                'reason': signal.get('reason', 'Signal'),
                'type': 'long'
            }

            self.trades.append(trade)
            status = '✅ WIN' if pnl > 0 else '❌ LOSS'
            print(f'\n{status} SELL {self.commodity_name} @ ${exit_price:.2f} ({signal.get("reason", "Signal")})')
            print(f'   P&L: ${pnl:.2f} ({pnl_pct:.2f}%)')

            self.position = None
            self.save_trades()

    def check_and_update(self):
        """Check for signals and update"""
        try:
            data = self.fetch_data()
            if data is None or data.empty:
                return

            df = self.calculate_indicators(data)
            signal = self.check_signals(df)

            if signal:
                self.process_signal(signal, df)
            elif self.position:
                print(f'\n📊 {self.commodity_name} - Position Open')
                curr_close = df['close'].iloc[-1]
                pnl = curr_close - self.position['entry_price']
                print(f'   Entry: ${self.position["entry_price"]:.2f}')
                print(f'   Current: ${curr_close:.2f}')
                print(f'   P&L: ${pnl:.2f}')

        except Exception as e:
            print(f'Error: {e}')

    def print_status(self):
        """Print current status"""
        print(f'\n' + '='*60)
        print(f'{self.commodity_name} - Paper Trading Status')
        print('='*60)

        if self.trades:
            df_trades = pd.DataFrame(self.trades)
            total_pnl = df_trades['pnl'].sum()
            winning = len(df_trades[df_trades['pnl'] > 0])
            losing = len(df_trades[df_trades['pnl'] < 0])
            win_rate = (winning / len(df_trades) * 100) if len(df_trades) > 0 else 0

            print(f'\nTrades: {len(df_trades)}')
            print(f'  Winning: {winning} ({winning/len(df_trades)*100:.1f}%)')
            print(f'  Losing: {losing} ({losing/len(df_trades)*100:.1f}%)')
            print(f'  Total P&L: ${total_pnl:.2f}')
            print(f'  Win Rate: {win_rate:.1f}%')
        else:
            print('\nNo trades yet - waiting for signals...')

        if self.position:
            print(f'\n⏳ Position Open:')
            print(f'  Entry: ${self.position["entry_price"]:.2f}')
            print(f'  Since: {self.position["entry_time"]}')
        else:
            print(f'\n⏸️  No Open Position')

        print('='*60)


def run_auto_trader():
    """Main auto trader loop"""
    print('='*60)
    print('AUTOMATED PAPER TRADER')
    print('='*60)
    print('\nTrading Strategy: Trend Follower + ATR Stop')
    print('Commodities: Gold (GC=F) & Crude Oil (CL=F)')
    print('\nRunning continuously...')
    print('Updates dashboard every 5 seconds')
    print('Close this window to stop\n')

    # Create traders for both commodities
    gold_trader = AutoPaperTrader('GC=F', 'Gold (COMEX)')
    oil_trader = AutoPaperTrader('CL=F', 'Crude Oil (WTI)')

    traders = [gold_trader, oil_trader]
    counter = 0

    try:
        while True:
            counter += 1

            # Check both commodities
            for trader in traders:
                trader.check_and_update()

            # Print full status every 60 seconds
            if counter % 12 == 0:  # 12 * 5 seconds = 60 seconds
                for trader in traders:
                    trader.print_status()
                print(f'\n[{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}] Next check in 5 seconds...\n')

            time.sleep(5)  # Check every 5 seconds

    except KeyboardInterrupt:
        print('\n\nStopping paper trader...')
        for trader in traders:
            trader.print_status()
        print('\nPaper trading stopped.')


if __name__ == '__main__':
    run_auto_trader()
