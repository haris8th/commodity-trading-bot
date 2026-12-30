"""Simple strategy optimizer"""

import pandas as pd
from simple_backtest import SimpleBacktester
from config import COMMODITIES, BACKTEST


class SimpleOptimizer:
    """Optimize strategy parameters using the simple backtester"""

    def __init__(self):
        self.results = []

    def optimize_commodity(self, symbol, commodity_name):
        """Optimize parameters for a commodity"""
        print(f'\nOptimizing: {commodity_name} ({symbol})')
        print('='*70)

        # Parameter ranges to test
        short_ma_range = [10, 15, 20, 25, 30]
        long_ma_range = [40, 50, 60, 70, 80]
        rsi_level_range = [30, 40, 50]
        stop_loss_range = [1.0, 1.5, 2.0, 2.5, 3.0]
        take_profit_range = [3.0, 4.0, 5.0, 6.0]

        best_result = None
        best_params = None
        test_count = 0

        total_tests = sum(1 for _ in short_ma_range
                         for _ in long_ma_range
                         for _ in rsi_level_range
                         for _ in stop_loss_range
                         for _ in take_profit_range
                         if _)

        print(f'Testing {total_tests} parameter combinations...\n')

        for short_ma in short_ma_range:
            for long_ma in long_ma_range:
                # Skip if short_ma >= long_ma
                if short_ma >= long_ma:
                    continue

                for rsi_level in rsi_level_range:
                    for stop_loss in stop_loss_range:
                        for take_profit in take_profit_range:
                            test_count += 1

                            backtester = SimpleBacktester(
                                short_ma=short_ma,
                                long_ma=long_ma,
                                rsi_period=14,
                                rsi_level=rsi_level,
                                stop_loss_pct=stop_loss,
                                take_profit_pct=take_profit
                            )

                            result = backtester.run_backtest(symbol)

                            if result:
                                # Print progress every 25 tests
                                if test_count % 25 == 0 or best_result is None:
                                    print(f'  Progress: {test_count}/{total_tests} | '
                                          f'Best return: {best_result["total_return"]:.2f}%'
                                          if best_result else f'  Progress: {test_count}/{total_tests}')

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
                                        'total_trades': result['total_trades'],
                                        'winning_trades': result['winning_trades'],
                                    })

        print(f'\n✓ Optimization complete for {commodity_name}')
        print('\nBEST PARAMETERS FOUND:')
        print('-'*70)
        if best_params and best_result:
            print(f'Short MA: {best_params["short_ma"]}')
            print(f'Long MA: {best_params["long_ma"]}')
            print(f'RSI Level: {best_params["rsi_level"]}')
            print(f'Stop Loss: {best_params["stop_loss_pct"]}%')
            print(f'Take Profit: {best_params["take_profit_pct"]}%')
            print(f'\nResults:')
            print(f'Total Return: {best_result["total_return"]:.2f}%')
            print(f'Final Value: ${best_result["final_value"]:.2f}')
            print(f'Trades: {best_result["total_trades"]} (W: {best_result["winning_trades"]})')

        return best_params, best_result

    def run_optimization(self):
        """Run optimization for all commodities"""
        print('\n' + '='*70)
        print('STRATEGY PARAMETER OPTIMIZATION')
        print('='*70)
        print(f'Date Range: {BACKTEST["start_date"]} to {BACKTEST["end_date"]}')
        print(f'Initial Capital: ${BACKTEST["initial_cash"]:.2f}')

        for symbol, name in COMMODITIES.items():
            best_params, best_result = self.optimize_commodity(symbol, name)

        self.print_comparison()

    def print_comparison(self):
        """Print top 15 parameter combinations"""
        if not self.results:
            print('No results to compare')
            return

        df = pd.DataFrame(self.results)

        print('\n' + '='*70)
        print('TOP 15 PARAMETER COMBINATIONS (by return %)')
        print('='*70)

        df_sorted = df.sort_values('total_return', ascending=False).head(15)

        for idx, (_, row) in enumerate(df_sorted.iterrows(), 1):
            print(f'\n#{idx} | {row["commodity"]}')
            print(f'  Params: SMA({int(row["short_ma"])},{int(row["long_ma"])}) '
                  f'RSI({int(row["rsi_level"])}) '
                  f'SL({row["stop_loss_pct"]:.1f}%) TP({row["take_profit_pct"]:.1f}%)')
            print(f'  Return: {row["total_return"]:.2f}% | '
                  f'Value: ${row["final_value"]:.2f} | '
                  f'Trades: {int(row["total_trades"])} (W: {int(row["winning_trades"])})')


if __name__ == '__main__':
    optimizer = SimpleOptimizer()
    optimizer.run_optimization()
