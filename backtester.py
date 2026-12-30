import backtrader as bt
import pandas as pd
import yfinance as yf
from datetime import datetime
from config import COMMODITIES, BACKTEST, RISK_MANAGEMENT
from strategy import CommodityTradingStrategy


class Backtester:
    def __init__(self):
        self.results = {}

    def fetch_data(self, symbol, start_date, end_date):
        """Fetch historical data from Yahoo Finance"""
        print(f'Fetching {symbol} data from {start_date} to {end_date}...')
        data = yf.download(symbol, start=start_date, end=end_date, progress=False)

        if data.empty:
            raise ValueError(f'No data found for {symbol}')

        # Ensure datetime index and proper formatting
        if not isinstance(data.index, pd.DatetimeIndex):
            data.index = pd.to_datetime(data.index)

        # Handle MultiIndex columns (when multiple symbols)
        if isinstance(data.columns, pd.MultiIndex):
            data.columns = data.columns.get_level_values(0)

        # Rename columns to lowercase
        data.columns = [col.lower() for col in data.columns]

        return data

    def run_backtest(self, commodity_symbol, commodity_name):
        """Run backtest for a single commodity"""
        print(f'\n{"="*60}')
        print(f'Backtesting: {commodity_name} ({commodity_symbol})')
        print(f'{"="*60}')

        try:
            df = self.fetch_data(
                commodity_symbol,
                BACKTEST['start_date'],
                BACKTEST['end_date']
            )

            cerebro = bt.Cerebro()
            data = bt.feeds.PandasData(dataname=df)
            cerebro.adddata(data)

            cerebro.addstrategy(CommodityTradingStrategy)
            cerebro.broker.setcash(BACKTEST['initial_cash'])
            cerebro.broker.setcommission(commission=BACKTEST['commission'])

            print(f'Starting Portfolio Value: ${cerebro.broker.getvalue():.2f}')

            cerebro.run()

            final_value = cerebro.broker.getvalue()
            total_return = ((final_value - BACKTEST['initial_cash']) / BACKTEST['initial_cash']) * 100

            print(f'Final Portfolio Value: ${final_value:.2f}')
            print(f'Total Return: {total_return:.2f}%')

            self.results[commodity_name] = {
                'symbol': commodity_symbol,
                'initial_value': BACKTEST['initial_cash'],
                'final_value': final_value,
                'total_return': total_return,
                'pnl': final_value - BACKTEST['initial_cash'],
            }

        except Exception as e:
            print(f'Error backtesting {commodity_name}: {str(e)}')
            import traceback
            traceback.print_exc()
            self.results[commodity_name] = {'error': str(e)}

    def run_all_backtests(self):
        """Run backtest for all commodities"""
        for symbol, name in COMMODITIES.items():
            self.run_backtest(symbol, name)

        self.print_summary()

    def print_summary(self):
        """Print backtest summary"""
        print(f'\n{"="*60}')
        print('BACKTEST SUMMARY')
        print(f'{"="*60}')

        for commodity, results in self.results.items():
            if 'error' not in results:
                print(f'\n{commodity}:')
                print(f'  Initial: ${results["initial_value"]:.2f}')
                print(f'  Final:   ${results["final_value"]:.2f}')
                print(f'  P&L:     ${results["pnl"]:.2f}')
                print(f'  Return:  {results["total_return"]:.2f}%')
            else:
                print(f'\n{commodity}: ERROR - {results["error"]}')


if __name__ == '__main__':
    backtester = Backtester()
    backtester.run_all_backtests()
