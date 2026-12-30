import backtrader as bt
import pandas as pd
import yfinance as yf
from datetime import datetime
from config import COMMODITIES, BACKTEST, RISK_MANAGEMENT
from strategy import CommodityTradingStrategy


class OptimizedStrategy(bt.Strategy):
    """Strategy with configurable parameters for optimization"""

    def __init__(self, short_ma=20, long_ma=50, rsi_period=14,
                 rsi_oversold=50, stop_loss_pct=2.0, take_profit_pct=5.0):
        self.short_ma = bt.indicators.SMA(self.data.close, period=short_ma)
        self.long_ma = bt.indicators.SMA(self.data.close, period=long_ma)
        self.rsi = bt.indicators.RSI(self.data.close, period=rsi_period)

        self.crossover = bt.indicators.CrossOver(self.short_ma, self.long_ma)

        self.rsi_oversold = rsi_oversold
        self.stop_loss_pct = stop_loss_pct
        self.take_profit_pct = take_profit_pct

        self.entry_price = None
        self.position_type = None

    def next(self):
        if not self.position:
            if self.crossover > 0 and self.rsi < self.rsi_oversold:
                self.buy()
                self.entry_price = self.data.close[0]
                self.position_type = 'long'

            elif self.crossover < 0 and self.rsi > (100 - self.rsi_oversold):
                self.sell()
                self.entry_price = self.data.close[0]
                self.position_type = 'short'
        else:
            if self.position_type == 'long':
                stop_price = self.entry_price * (1 - self.stop_loss_pct / 100)
                target_price = self.entry_price * (1 + self.take_profit_pct / 100)

                if self.data.close[0] <= stop_price or self.data.close[0] >= target_price:
                    self.close()

            elif self.position_type == 'short':
                stop_price = self.entry_price * (1 + self.stop_loss_pct / 100)
                target_price = self.entry_price * (1 - self.take_profit_pct / 100)

                if self.data.close[0] >= stop_price or self.data.close[0] <= target_price:
                    self.close()


class StrategyOptimizer:
    """Optimize strategy parameters"""

    def __init__(self):
        self.results = []

    def fetch_data(self, symbol, start_date, end_date):
        """Fetch historical data"""
        print(f'  Fetching {symbol} data...', end='', flush=True)
        data = yf.download(symbol, start=start_date, end=end_date, progress=False)
        print(' ✓')
        return data

    def backtest_params(self, commodity_symbol, params):
        """Run backtest with specific parameters"""
        try:
            df = self.fetch_data(commodity_symbol, BACKTEST['start_date'], BACKTEST['end_date'])

            if df.empty:
                return None

            cerebro = bt.Cerebro()

            data = bt.feeds.PandasData(dataname=df)
            cerebro.adddata(data)

            # Create strategy class with specific parameters
            class StrategyWithParams(OptimizedStrategy):
                params = params

                def __init__(self):
                    super().__init__(
                        short_ma=self.params.get('short_ma', 20),
                        long_ma=self.params.get('long_ma', 50),
                        rsi_period=self.params.get('rsi_period', 14),
                        rsi_oversold=self.params.get('rsi_oversold', 50),
                        stop_loss_pct=self.params.get('stop_loss_pct', 2.0),
                        take_profit_pct=self.params.get('take_profit_pct', 5.0),
                    )

            cerebro.addstrategy(StrategyWithParams)
            cerebro.broker.setcash(BACKTEST['initial_cash'])
            cerebro.broker.setcommission(commission=BACKTEST['commission'])

            cerebro.run()

            final_value = cerebro.broker.getvalue()
            total_return = ((final_value - BACKTEST['initial_cash']) / BACKTEST['initial_cash']) * 100

            return {
                'final_value': final_value,
                'total_return': total_return,
                'pnl': final_value - BACKTEST['initial_cash'],
            }

        except Exception as e:
            print(f'    Error: {e}')
            return None

    def optimize_commodity(self, symbol, commodity_name):
        """Optimize parameters for a single commodity"""
        print(f'\nOptimizing: {commodity_name} ({symbol})')
        print('='*70)

        # Parameter ranges to test
        short_ma_range = [10, 15, 20, 25, 30]
        long_ma_range = [40, 50, 60, 70, 80]
        rsi_oversold_range = [30, 40, 50]
        stop_loss_range = [1.0, 1.5, 2.0, 2.5]
        take_profit_range = [3.0, 4.0, 5.0, 6.0, 7.0]

        best_result = None
        best_params = None
        test_count = 0
        total_tests = (len(short_ma_range) * len(long_ma_range) *
                      len(rsi_oversold_range) * len(stop_loss_range) *
                      len(take_profit_range))

        print(f'Testing {total_tests} parameter combinations...\n')

        for short_ma in short_ma_range:
            for long_ma in long_ma_range:
                # Skip if short_ma >= long_ma
                if short_ma >= long_ma:
                    continue

                for rsi_oversold in rsi_oversold_range:
                    for stop_loss in stop_loss_range:
                        for take_profit in take_profit_range:
                            test_count += 1

                            params = {
                                'short_ma': short_ma,
                                'long_ma': long_ma,
                                'rsi_period': 14,
                                'rsi_oversold': rsi_oversold,
                                'stop_loss_pct': stop_loss,
                                'take_profit_pct': take_profit,
                            }

                            result = self.backtest_params(symbol, params)

                            if result:
                                # Print progress every 25 tests
                                if test_count % 25 == 0:
                                    print(f'  Progress: {test_count}/{total_tests} tests | '
                                          f'Best return: {best_result["total_return"]:.2f}%'
                                          if best_result else f'  Progress: {test_count}/{total_tests} tests')

                                if best_result is None or result['total_return'] > best_result['total_return']:
                                    best_result = result
                                    best_params = params
                                    self.results.append({
                                        'symbol': symbol,
                                        'commodity': commodity_name,
                                        'short_ma': short_ma,
                                        'long_ma': long_ma,
                                        'rsi_oversold': rsi_oversold,
                                        'stop_loss_pct': stop_loss,
                                        'take_profit_pct': take_profit,
                                        'final_value': result['final_value'],
                                        'total_return': result['total_return'],
                                        'pnl': result['pnl'],
                                    })

        print(f'\n✓ Optimization complete for {commodity_name}')
        print('\nBEST PARAMETERS FOUND:')
        print('-'*70)
        if best_params:
            print(f'Short MA Period: {best_params["short_ma"]}')
            print(f'Long MA Period: {best_params["long_ma"]}')
            print(f'RSI Oversold: {best_params["rsi_oversold"]}')
            print(f'Stop Loss: {best_params["stop_loss_pct"]}%')
            print(f'Take Profit: {best_params["take_profit_pct"]}%')
            print(f'\nResults:')
            print(f'Final Value: ${best_result["final_value"]:.2f}')
            print(f'Total Return: {best_result["total_return"]:.2f}%')
            print(f'P&L: ${best_result["pnl"]:.2f}')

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
        """Print comparison of all tested parameters"""
        if not self.results:
            print('No results to compare')
            return

        df = pd.DataFrame(self.results)

        print('\n' + '='*70)
        print('TOP 10 PARAMETER COMBINATIONS (by return %)')
        print('='*70)

        df_sorted = df.sort_values('total_return', ascending=False).head(10)

        for idx, row in df_sorted.iterrows():
            print(f'\n#{int(idx)+1} | {row["commodity"]}')
            print(f'  Params: SMA({int(row["short_ma"])},{int(row["long_ma"])}) '
                  f'RSI({int(row["rsi_oversold"])}) '
                  f'SL({row["stop_loss_pct"]:.1f}%) TP({row["take_profit_pct"]:.1f}%)')
            print(f'  Return: {row["total_return"]:.2f}% | '
                  f'Final Value: ${row["final_value"]:.2f} | '
                  f'P&L: ${row["pnl"]:.2f}')


if __name__ == '__main__':
    optimizer = StrategyOptimizer()
    optimizer.run_optimization()
