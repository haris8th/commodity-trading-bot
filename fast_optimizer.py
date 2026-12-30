"""Fast strategy optimizer - fetches data once per commodity"""

import pandas as pd
import yfinance as yf
from config import COMMODITIES, BACKTEST


class FastOptimizer:
    """Fast optimizer that fetches data once"""

    def __init__(self):
        self.results = []
        self.data_cache = {}

    def fetch_all_data(self):
        """Fetch all data once"""
        print('Fetching historical data for all commodities...')
        for symbol, name in COMMODITIES.items():
            print(f'  {name}...', end='', flush=True)
            data = yf.download(symbol, start=BACKTEST['start_date'],
                              end=BACKTEST['end_date'], progress=False)
            self.data_cache[symbol] = data
            print(' ✓')
        print()

    def calculate_indicators(self, data, short_ma, long_ma, rsi_period):
        """Calculate MA and RSI"""
        df = data[['Close']].copy()
        df.columns = ['close']

        df['sma_short'] = df['close'].rolling(short_ma).mean()
        df['sma_long'] = df['close'].rolling(long_ma).mean()

        # Calculate RSI
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(rsi_period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(rsi_period).mean()
        rs = gain / loss
        df['rsi'] = 100 - (100 / (1 + rs))

        return df

    def run_single_backtest(self, df, rsi_level, stop_loss_pct, take_profit_pct):
        """Run backtest on data"""
        cash = BACKTEST['initial_cash']
        position = None
        trades = []

        for i in range(1, len(df)):
            price = df['close'].iloc[i]
            prev_ma_short = df['sma_short'].iloc[i-1]
            curr_ma_short = df['sma_short'].iloc[i]
            prev_ma_long = df['sma_long'].iloc[i-1]
            curr_ma_long = df['sma_long'].iloc[i]
            rsi = df['rsi'].iloc[i]

            # Skip NaN values
            if pd.isna(prev_ma_short) or pd.isna(rsi):
                continue

            if position is None:
                # Buy signal
                if (prev_ma_short <= prev_ma_long and
                    curr_ma_short > curr_ma_long and
                    rsi < rsi_level):
                    position = {
                        'entry_price': price,
                        'size': 1,
                        'type': 'long'
                    }
                # Sell signal (short)
                elif (prev_ma_short >= prev_ma_long and
                      curr_ma_short < curr_ma_long and
                      rsi > (100 - rsi_level)):
                    position = {
                        'entry_price': price,
                        'size': 1,
                        'type': 'short'
                    }

            elif position is not None:
                if position['type'] == 'long':
                    stop_price = position['entry_price'] * (1 - stop_loss_pct / 100)
                    target_price = position['entry_price'] * (1 + take_profit_pct / 100)

                    if price <= stop_price or price >= target_price:
                        pnl = (price - position['entry_price']) * position['size']
                        trades.append({
                            'pnl': pnl,
                            'return_pct': ((price - position['entry_price']) / position['entry_price']) * 100
                        })
                        position = None

        # Calculate results
        total_pnl = sum(t['pnl'] for t in trades)
        final_value = BACKTEST['initial_cash'] + total_pnl
        total_return = (total_pnl / BACKTEST['initial_cash']) * 100
        winning = sum(1 for t in trades if t['pnl'] > 0)

        return {
            'trades': len(trades),
            'winning': winning,
            'total_pnl': total_pnl,
            'final_value': final_value,
            'total_return': total_return,
        }

    def optimize_commodity(self, symbol, commodity_name):
        """Optimize for a single commodity"""
        print(f'\nOptimizing: {commodity_name}')
        print('='*70)

        if symbol not in self.data_cache:
            print(f'  No data for {commodity_name}')
            return

        data = self.data_cache[symbol]

        # Parameter ranges
        short_ma_range = [10, 15, 20, 25, 30]
        long_ma_range = [40, 50, 60, 70, 80]
        rsi_level_range = [30, 40, 50]
        stop_loss_range = [1.0, 1.5, 2.0, 2.5, 3.0]
        take_profit_range = [3.0, 4.0, 5.0, 6.0]

        best_result = None
        best_params = None
        test_count = 0

        total_tests = sum(1 for sm in short_ma_range
                         for lm in long_ma_range
                         if sm < lm
                         for _ in rsi_level_range
                         for _ in stop_loss_range
                         for _ in take_profit_range)

        print(f'Testing {total_tests} combinations...\n')

        for short_ma in short_ma_range:
            for long_ma in long_ma_range:
                if short_ma >= long_ma:
                    continue

                # Calculate indicators once per MA combination
                df = self.calculate_indicators(data, short_ma, long_ma, 14)

                for rsi_level in rsi_level_range:
                    for stop_loss in stop_loss_range:
                        for take_profit in take_profit_range:
                            test_count += 1

                            result = self.run_single_backtest(df, rsi_level, stop_loss, take_profit)

                            if test_count % 100 == 0:
                                best_ret = best_result['total_return'] if best_result else 0
                                print(f'  Progress: {test_count}/{total_tests} | Best: {best_ret:.2f}%')

                            if best_result is None or result['total_return'] > best_result['total_return']:
                                best_result = result
                                best_params = {
                                    'short_ma': short_ma,
                                    'long_ma': long_ma,
                                    'rsi_level': rsi_level,
                                    'stop_loss_pct': stop_loss,
                                    'take_profit_pct': take_profit,
                                }

                                self.results.append({
                                    'symbol': symbol,
                                    'commodity': commodity_name,
                                    'short_ma': short_ma,
                                    'long_ma': long_ma,
                                    'rsi_level': rsi_level,
                                    'stop_loss_pct': stop_loss,
                                    'take_profit_pct': take_profit,
                                    'total_return': result['total_return'],
                                    'final_value': result['final_value'],
                                    'trades': result['trades'],
                                    'winning': result['winning'],
                                })

        print(f'\n✓ Optimization complete')
        if best_params:
            print(f'\nBEST for {commodity_name}:')
            print(f'  SMA({best_params["short_ma"]},{best_params["long_ma"]}) '
                  f'RSI({best_params["rsi_level"]}) '
                  f'SL({best_params["stop_loss_pct"]:.1f}%) TP({best_params["take_profit_pct"]:.1f}%)')
            print(f'  Return: {best_result["total_return"]:.2f}% | '
                  f'Trades: {best_result["trades"]}')

    def run_optimization(self):
        """Run full optimization"""
        print('='*70)
        print('FAST STRATEGY PARAMETER OPTIMIZATION')
        print('='*70)
        print(f'Date: {BACKTEST["start_date"]} to {BACKTEST["end_date"]}')
        print(f'Capital: ${BACKTEST["initial_cash"]:.2f}\n')

        self.fetch_all_data()

        for symbol, name in COMMODITIES.items():
            self.optimize_commodity(symbol, name)

        self.print_comparison()

    def print_comparison(self):
        """Print top results"""
        if not self.results:
            print('No results')
            return

        df = pd.DataFrame(self.results)

        print('\n' + '='*70)
        print('TOP 20 PARAMETER COMBINATIONS')
        print('='*70)

        df_sorted = df.sort_values('total_return', ascending=False).head(20)

        for idx, (_, row) in enumerate(df_sorted.iterrows(), 1):
            symbol = row['commodity'].split('(')[-1].strip(')')
            print(f'\n#{idx} {symbol} | Return: {row["total_return"]:.2f}%')
            print(f'  SMA({int(row["short_ma"])},{int(row["long_ma"])}) '
                  f'RSI({int(row["rsi_level"])}) '
                  f'SL({row["stop_loss_pct"]:.1f}%) TP({row["take_profit_pct"]:.1f}%)')
            print(f'  Value: ${row["final_value"]:.2f} | '
                  f'Trades: {int(row["trades"])} (W: {int(row["winning"])})')


if __name__ == '__main__':
    optimizer = FastOptimizer()
    optimizer.run_optimization()
