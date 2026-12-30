"""Simple backtest engine without complex dependencies"""

import pandas as pd
import yfinance as yf
from datetime import datetime
from config import COMMODITIES, BACKTEST


class SimpleBacktester:
    """Simplified backtester with MA crossover + RSI strategy"""

    def __init__(self, short_ma=20, long_ma=50, rsi_period=14, rsi_level=50,
                 stop_loss_pct=2.0, take_profit_pct=5.0):
        self.short_ma = short_ma
        self.long_ma = long_ma
        self.rsi_period = rsi_period
        self.rsi_level = rsi_level
        self.stop_loss_pct = stop_loss_pct
        self.take_profit_pct = take_profit_pct

    def fetch_data(self, symbol):
        """Fetch historical data"""
        print(f'  Fetching data for {symbol}...', end='', flush=True)
        data = yf.download(symbol, start=BACKTEST['start_date'],
                          end=BACKTEST['end_date'], progress=False)
        print(' ✓')
        return data

    def calculate_indicators(self, data):
        """Calculate MA and RSI"""
        df = data[['Close']].copy()
        df.columns = ['close']

        df['sma_short'] = df['close'].rolling(self.short_ma).mean()
        df['sma_long'] = df['close'].rolling(self.long_ma).mean()

        # Calculate RSI
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(self.rsi_period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(self.rsi_period).mean()
        rs = gain / loss
        df['rsi'] = 100 - (100 / (1 + rs))

        df['signal'] = 0  # 0=no signal, 1=buy, -1=sell

        for i in range(1, len(df)):
            prev_ma_short = df['sma_short'].iloc[i-1]
            curr_ma_short = df['sma_short'].iloc[i]
            prev_ma_long = df['sma_long'].iloc[i-1]
            curr_ma_long = df['sma_long'].iloc[i]
            rsi = df['rsi'].iloc[i]

            # Skip NaN values
            if pd.isna(prev_ma_short) or pd.isna(rsi):
                continue

            # Buy signal: short MA crosses above long MA + RSI < 50
            if (prev_ma_short <= prev_ma_long and
                curr_ma_short > curr_ma_long and
                rsi < self.rsi_level):
                df.loc[df.index[i], 'signal'] = 1

            # Sell signal: short MA crosses below long MA + RSI > 50
            elif (prev_ma_short >= prev_ma_long and
                  curr_ma_short < curr_ma_long and
                  rsi > (100 - self.rsi_level)):
                df.loc[df.index[i], 'signal'] = -1

        return df

    def run_backtest(self, symbol):
        """Run backtest and return results"""
        try:
            data = self.fetch_data(symbol)
            if data.empty:
                return None

            df = self.calculate_indicators(data)

            # Simulate trading
            cash = BACKTEST['initial_cash']
            position = None
            trades = []

            for i in range(len(df)):
                price = df['close'].iloc[i]
                signal = df['signal'].iloc[i]

                if position is None and signal == 1:
                    # Open long position
                    position = {
                        'entry_price': price,
                        'size': 1,  # 1 unit per trade
                        'entry_idx': i,
                        'type': 'long'
                    }

                elif position is not None and position['type'] == 'long':
                    # Check stop loss / take profit
                    stop_price = position['entry_price'] * (1 - self.stop_loss_pct / 100)
                    target_price = position['entry_price'] * (1 + self.take_profit_pct / 100)

                    if price <= stop_price or price >= target_price or signal == -1:
                        # Close position
                        pnl = (price - position['entry_price']) * position['size']
                        trades.append({
                            'entry_price': position['entry_price'],
                            'exit_price': price,
                            'pnl': pnl,
                            'return_pct': ((price - position['entry_price']) / position['entry_price']) * 100
                        })
                        position = None

            # Calculate results
            total_pnl = sum(t['pnl'] for t in trades)
            final_value = BACKTEST['initial_cash'] + total_pnl
            total_return = (total_pnl / BACKTEST['initial_cash']) * 100

            return {
                'trades': trades,
                'total_trades': len(trades),
                'winning_trades': sum(1 for t in trades if t['pnl'] > 0),
                'losing_trades': sum(1 for t in trades if t['pnl'] < 0),
                'total_pnl': total_pnl,
                'final_value': final_value,
                'total_return': total_return,
                'avg_win': sum(t['pnl'] for t in trades if t['pnl'] > 0) / max(sum(1 for t in trades if t['pnl'] > 0), 1),
                'avg_loss': sum(t['pnl'] for t in trades if t['pnl'] < 0) / max(sum(1 for t in trades if t['pnl'] < 0), 1),
            }

        except Exception as e:
            print(f'    Error: {e}')
            return None

    def print_results(self, commodity_name, symbol, results):
        """Print backtest results"""
        if results is None:
            print(f'✗ Failed to backtest {commodity_name}')
            return

        print(f'\n{commodity_name} ({symbol}):')
        print(f'  Trades: {results["total_trades"]} (W: {results["winning_trades"]}, L: {results["losing_trades"]})')
        print(f'  Initial Value: ${BACKTEST["initial_cash"]:.2f}')
        print(f'  Final Value: ${results["final_value"]:.2f}')
        print(f'  Total P&L: ${results["total_pnl"]:.2f}')
        print(f'  Return: {results["total_return"]:.2f}%')

        if results["winning_trades"] > 0:
            print(f'  Avg Win: ${results["avg_win"]:.2f}')
        if results["losing_trades"] > 0:
            print(f'  Avg Loss: ${results["avg_loss"]:.2f}')


def main():
    print('='*70)
    print('BACKTEST: DEFAULT PARAMETERS')
    print('='*70)
    print(f'Date Range: {BACKTEST["start_date"]} to {BACKTEST["end_date"]}')
    print(f'Initial Capital: ${BACKTEST["initial_cash"]:.2f}\n')

    backtester = SimpleBacktester(
        short_ma=20,
        long_ma=50,
        rsi_period=14,
        rsi_level=50,
        stop_loss_pct=2.0,
        take_profit_pct=5.0
    )

    results = {}
    for symbol, name in COMMODITIES.items():
        result = backtester.run_backtest(symbol)
        results[name] = result
        backtester.print_results(name, symbol, result)

    print('\n' + '='*70)
    print('SUMMARY')
    print('='*70)

    all_returns = [r['total_return'] for r in results.values() if r is not None]
    if all_returns:
        print(f'\nAverage Return: {sum(all_returns) / len(all_returns):.2f}%')
        print(f'Best Return: {max(all_returns):.2f}%')
        print(f'Worst Return: {min(all_returns):.2f}%')

    return results


if __name__ == '__main__':
    main()
