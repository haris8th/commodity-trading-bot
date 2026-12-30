"""
Paper Trading Simulator for Trend Follower + ATR Stop Strategy

This tracks your paper trades in real-time using live market data.
Perfect for validating the strategy before going live.
"""

import pandas as pd
import yfinance as yf
from datetime import datetime, timedelta
import json
import os


class PaperTrader:
    """Paper trading simulator - tracks hypothetical trades"""

    def __init__(self, initial_cash=10000, risk_per_trade=100, commodity='GC=F'):
        self.initial_cash = initial_cash
        self.cash = initial_cash
        self.risk_per_trade = risk_per_trade
        self.commodity = commodity
        self.trades = []
        self.open_position = None
        self.start_date = datetime.now()
        self.log_file = f'paper_trading_log_{commodity}.json'
        self.load_trades()

    def load_trades(self):
        """Load existing trades if they exist"""
        if os.path.exists(self.log_file):
            with open(self.log_file, 'r') as f:
                data = json.load(f)
                self.trades = data.get('trades', [])
                self.open_position = data.get('open_position')
                self.cash = data.get('cash', self.initial_cash)
            print(f'✓ Loaded {len(self.trades)} existing trades from {self.log_file}')

    def save_trades(self):
        """Save trades to file"""
        data = {
            'commodity': self.commodity,
            'initial_cash': self.initial_cash,
            'cash': self.cash,
            'trades': self.trades,
            'open_position': self.open_position,
            'last_updated': datetime.now().isoformat()
        }
        with open(self.log_file, 'w') as f:
            json.dump(data, f, indent=2)

    def get_latest_data(self):
        """Fetch latest data for commodity"""
        try:
            # Get last 100 days of data
            data = yf.download(self.commodity, period='100d', progress=False)
            return data
        except Exception as e:
            print(f'Error fetching data: {e}')
            return None

    def calculate_indicators(self, data):
        """Calculate 50-day MA and ATR"""
        df = data[['Close', 'High', 'Low']].copy()
        df.columns = ['close', 'high', 'low']

        # 50-day moving average
        df['ma_50'] = df['close'].rolling(50).mean()

        # ATR (14-period)
        df['tr'] = pd.concat([
            df['high'] - df['low'],
            abs(df['high'] - df['close'].shift(1)),
            abs(df['low'] - df['close'].shift(1))
        ], axis=1).max(axis=1)
        df['atr'] = df['tr'].rolling(14).mean()

        return df

    def check_buy_signal(self, prev_close, curr_close, prev_ma, curr_ma):
        """Check if buy signal triggered"""
        if pd.isna(curr_ma) or pd.isna(prev_ma):
            return False

        # Buy: Price crosses above 50-day MA
        return prev_close <= prev_ma and curr_close > curr_ma

    def check_sell_signal(self, curr_close, curr_ma):
        """Check if sell signal triggered"""
        if pd.isna(curr_ma):
            return False

        # Sell: Price crosses below 50-day MA
        return curr_close < curr_ma

    def open_buy_trade(self, price, atr, timestamp):
        """Open a new buy position"""
        if self.open_position is not None:
            return False

        self.open_position = {
            'entry_price': float(price),
            'entry_time': timestamp.isoformat(),
            'highest': float(price),
            'atr': float(atr),
            'type': 'long',
            'stop_price': float(price - (atr * 2))  # 2x ATR stop
        }

        print(f'\n✅ BUY SIGNAL @ ${price:.2f}')
        print(f'   Entry: ${self.open_position["entry_price"]:.2f}')
        print(f'   Stop: ${self.open_position["stop_price"]:.2f}')
        print(f'   ATR: {atr:.2f}')

        return True

    def close_sell_trade(self, price, reason, timestamp):
        """Close the buy position"""
        if self.open_position is None:
            return False

        entry_price = self.open_position['entry_price']
        pnl = price - entry_price
        pnl_pct = (pnl / entry_price) * 100

        trade = {
            'entry_price': entry_price,
            'exit_price': float(price),
            'entry_time': self.open_position['entry_time'],
            'exit_time': timestamp.isoformat(),
            'pnl': float(pnl),
            'pnl_pct': float(pnl_pct),
            'reason': reason,
            'type': 'long'
        }

        self.trades.append(trade)
        self.cash += pnl

        status = '✅ WIN' if pnl > 0 else '❌ LOSS'
        print(f'\n{status} SELL @ ${price:.2f} ({reason})')
        print(f'   Entry: ${entry_price:.2f}')
        print(f'   Exit: ${price:.2f}')
        print(f'   P&L: ${pnl:.2f} ({pnl_pct:.2f}%)')
        print(f'   Cash: ${self.cash:.2f}')

        self.open_position = None
        self.save_trades()

        return True

    def update(self):
        """Check for signals and update position"""
        data = self.get_latest_data()
        if data is None or data.empty:
            print('No data available')
            return

        df = self.calculate_indicators(data)

        # Get latest values
        curr_close = df['close'].iloc[-1]
        curr_ma = df['ma_50'].iloc[-1]
        curr_atr = df['atr'].iloc[-1]
        curr_high = df['high'].iloc[-1]
        curr_low = df['low'].iloc[-1]

        prev_close = df['close'].iloc[-2]
        prev_ma = df['ma_50'].iloc[-2]

        timestamp = datetime.now()

        print(f'\n' + '='*60)
        print(f'Paper Trading Update - {timestamp.strftime("%Y-%m-%d %H:%M:%S")}')
        print(f'='*60)
        print(f'Price: ${curr_close:.2f} | MA(50): ${curr_ma:.2f} | ATR: {curr_atr:.2f}')
        print(f'High: ${curr_high:.2f} | Low: ${curr_low:.2f}')

        # Check for buy signal
        if self.open_position is None:
            if self.check_buy_signal(prev_close, curr_close, prev_ma, curr_ma):
                self.open_buy_trade(curr_close, curr_atr, timestamp)

        # Check for sell signal
        elif self.open_position is not None:
            self.open_position['highest'] = max(self.open_position['highest'], curr_close)

            # ATR-based trailing stop
            trailing_stop = self.open_position['highest'] - (curr_atr * 2)

            if self.check_sell_signal(curr_close, curr_ma):
                self.close_sell_trade(curr_close, 'MA crossover', timestamp)
            elif curr_close <= trailing_stop:
                self.close_sell_trade(curr_close, f'ATR Stop (${trailing_stop:.2f})', timestamp)
            else:
                print(f'\n📊 Position Open')
                print(f'   Entry: ${self.open_position["entry_price"]:.2f}')
                print(f'   Current: ${curr_close:.2f}')
                print(f'   P&L: ${curr_close - self.open_position["entry_price"]:.2f}')
                print(f'   Stop: ${trailing_stop:.2f}')

        self.print_stats()

    def print_stats(self):
        """Print trading statistics"""
        print(f'\n' + '='*60)
        print('PAPER TRADING STATISTICS')
        print('='*60)

        print(f'\nAccount:')
        print(f'  Initial: ${self.initial_cash:.2f}')
        print(f'  Current: ${self.cash:.2f}')

        if self.trades:
            df_trades = pd.DataFrame(self.trades)

            total_pnl = df_trades['pnl'].sum()
            winning = len(df_trades[df_trades['pnl'] > 0])
            losing = len(df_trades[df_trades['pnl'] < 0])
            win_rate = (winning / len(df_trades) * 100) if len(df_trades) > 0 else 0

            print(f'\nTrades:')
            print(f'  Total: {len(df_trades)}')
            print(f'  Winning: {winning} ({winning/len(df_trades)*100:.1f}%)')
            print(f'  Losing: {losing} ({losing/len(df_trades)*100:.1f}%)')
            print(f'  Win Rate: {win_rate:.1f}%')

            print(f'\nPerformance:')
            print(f'  Total P&L: ${total_pnl:.2f}')
            print(f'  Avg Win: ${df_trades[df_trades["pnl"] > 0]["pnl"].mean():.2f}')
            print(f'  Avg Loss: ${df_trades[df_trades["pnl"] < 0]["pnl"].mean():.2f}')
            print(f'  Best Trade: ${df_trades["pnl"].max():.2f}')
            print(f'  Worst Trade: ${df_trades["pnl"].min():.2f}')

            return_pct = (total_pnl / self.initial_cash) * 100
            print(f'  Return: {return_pct:.2f}%')

        if self.open_position:
            print(f'\n⏳ Open Position:')
            print(f'  Entry: ${self.open_position["entry_price"]:.2f}')
            print(f'  Since: {self.open_position["entry_time"]}')
        else:
            print(f'\n⏸️  No Open Position')

        print(f'\n' + '='*60)


def main():
    """Main paper trading loop"""

    print('='*60)
    print('PAPER TRADING SIMULATOR - Trend Follower Strategy')
    print('='*60)
    print('\nOptions:')
    print('  1. Check for signals (Gold)')
    print('  2. Check for signals (Crude Oil)')
    print('  3. View statistics')
    print('  4. Reset all trades')
    print('  5. Exit')
    print()

    while True:
        choice = input('Enter choice (1-5): ').strip()

        if choice == '1':
            trader = PaperTrader(commodity='GC=F')
            trader.update()

        elif choice == '2':
            trader = PaperTrader(commodity='CL=F')
            trader.update()

        elif choice == '3':
            commodity = input('Gold (GC=F) or Oil (CL=F)? ').strip()
            trader = PaperTrader(commodity=commodity)
            trader.print_stats()

        elif choice == '4':
            commodity = input('Gold (GC=F) or Oil (CL=F)? ').strip()
            confirm = input(f'Reset all {commodity} trades? (yes/no): ').strip()
            if confirm.lower() == 'yes':
                log_file = f'paper_trading_log_{commodity}.json'
                if os.path.exists(log_file):
                    os.remove(log_file)
                    print(f'✓ Deleted {log_file}')

        elif choice == '5':
            print('Goodbye!')
            break

        else:
            print('Invalid choice')


if __name__ == '__main__':
    main()
