"""Compare all three winning strategies"""

import pandas as pd
import yfinance as yf
from config import COMMODITIES, BACKTEST
from winning_strategies import Strategy1_FastMAMomentum, Strategy2_VolatilityBreakout, Strategy3_TrendFollowerWithATR


def fetch_data(symbol):
    """Fetch historical data"""
    print(f'Fetching {symbol}...', end='', flush=True)
    data = yf.download(symbol, start=BACKTEST['start_date'],
                      end=BACKTEST['end_date'], progress=False)
    print(' ✓')
    return data


def run_comparison():
    """Run all three strategies on all commodities"""

    print('='*80)
    print('WINNING STRATEGY COMPARISON - BACKTEST RESULTS')
    print('='*80)
    print(f'Date: {BACKTEST["start_date"]} to {BACKTEST["end_date"]}')
    print(f'Capital: ${BACKTEST["initial_cash"]:.2f}\n')

    strategies = [
        Strategy1_FastMAMomentum(),
        Strategy2_VolatilityBreakout(lookback=20, atr_multiplier_stop=1.5, atr_multiplier_target=3.0),
        Strategy3_TrendFollowerWithATR(ma_period=50, atr_multiple=2.0),
    ]

    all_results = []

    for symbol, name in COMMODITIES.items():
        print(f'\n{name} ({symbol})')
        print('-'*80)

        data = fetch_data(symbol)

        for strategy in strategies:
            result = strategy.run_backtest(data)

            print(f'\n{strategy.name}:')
            print(f'  Trades: {result["trades"]} | '
                  f'Win: {result["winning"]} | '
                  f'Loss: {result["losing"]}')
            print(f'  Win Rate: {result["win_rate"]:.1f}% | '
                  f'Return: {result["total_return"]:.2f}%')
            print(f'  P&L: ${result["total_pnl"]:.2f} | '
                  f'Final Value: ${result["final_value"]:.2f}')
            if result["trades"] > 0:
                print(f'  Avg Win: ${result["avg_win"]:.2f} | '
                      f'Avg Loss: ${result["avg_loss"]:.2f}')

            all_results.append({
                'commodity': name,
                'symbol': symbol,
                'strategy': strategy.name,
                'trades': result['trades'],
                'winning': result['winning'],
                'losing': result['losing'],
                'win_rate': result['win_rate'],
                'total_return': result['total_return'],
                'total_pnl': result['total_pnl'],
                'final_value': result['final_value'],
                'avg_win': result['avg_win'],
                'avg_loss': result['avg_loss'],
            })

    # Summary comparison
    df_results = pd.DataFrame(all_results)

    print('\n\n' + '='*80)
    print('SUMMARY: TOP PERFORMERS')
    print('='*80)

    # By return
    print('\n📈 BEST BY RETURN %:')
    top_return = df_results.nlargest(5, 'total_return')[['commodity', 'strategy', 'total_return', 'win_rate', 'trades']]
    for idx, row in top_return.iterrows():
        print(f'  {row["commodity"]:20} | {row["strategy"]:30} | '
              f'Return: {row["total_return"]:7.2f}% | Win Rate: {row["win_rate"]:5.1f}% | '
              f'Trades: {int(row["trades"]):3}')

    # By win rate
    print('\n🎯 BEST BY WIN RATE:')
    top_win = df_results[df_results['trades'] > 0].nlargest(5, 'win_rate')[['commodity', 'strategy', 'win_rate', 'total_return', 'trades']]
    for idx, row in top_win.iterrows():
        print(f'  {row["commodity"]:20} | {row["strategy"]:30} | '
              f'Win Rate: {row["win_rate"]:5.1f}% | Return: {row["total_return"]:7.2f}% | '
              f'Trades: {int(row["trades"]):3}')

    # By trades
    print('\n📊 MOST TRADES:')
    top_trades = df_results.nlargest(5, 'trades')[['commodity', 'strategy', 'trades', 'win_rate', 'total_return']]
    for idx, row in top_trades.iterrows():
        print(f'  {row["commodity"]:20} | {row["strategy"]:30} | '
              f'Trades: {int(row["trades"]):3} | Win Rate: {row["win_rate"]:5.1f}% | '
              f'Return: {row["total_return"]:7.2f}%')

    # Strategy comparison (average across all commodities)
    print('\n\n' + '='*80)
    print('STRATEGY PERFORMANCE (Average Across All Commodities)')
    print('='*80)

    strategy_stats = df_results.groupby('strategy').agg({
        'trades': 'mean',
        'win_rate': 'mean',
        'total_return': 'mean',
        'total_pnl': 'mean',
        'avg_win': 'mean',
        'avg_loss': 'mean',
    }).round(2)

    print(strategy_stats.to_string())

    # Commodity comparison
    print('\n\n' + '='*80)
    print('COMMODITY COMPARISON (Average Across All Strategies)')
    print('='*80)

    commodity_stats = df_results.groupby('commodity').agg({
        'trades': 'mean',
        'win_rate': 'mean',
        'total_return': 'mean',
        'total_pnl': 'mean',
    }).round(2)

    print(commodity_stats.to_string())

    # Best overall
    print('\n\n' + '='*80)
    print('🏆 BEST OVERALL (By Return %)')
    print('='*80)

    best = df_results.loc[df_results['total_return'].idxmax()]
    print(f'\nWinner: {best["commodity"]} - {best["strategy"]}')
    print(f'  Return: {best["total_return"]:.2f}%')
    print(f'  Trades: {int(best["trades"])}')
    print(f'  Win Rate: {best["win_rate"]:.1f}%')
    print(f'  P&L: ${best["total_pnl"]:.2f}')
    print(f'  Avg Win: ${best["avg_win"]:.2f} | Avg Loss: ${best["avg_loss"]:.2f}')

    # Comparison with old strategy
    print('\n\n' + '='*80)
    print('IMPROVEMENT vs OLD STRATEGY')
    print('='*80)

    old_gold_return = -0.39
    old_oil_return = 0.02
    old_avg_return = -0.19

    best_gold = df_results[df_results['commodity'] == 'Gold (COMEX)']['total_return'].max()
    best_oil = df_results[df_results['commodity'] == 'Crude Oil (WTI)']['total_return'].max()
    best_avg = df_results['total_return'].mean()

    print(f'\nGold:')
    print(f'  Old: {old_gold_return:.2f}%')
    print(f'  New: {best_gold:.2f}%')
    print(f'  Improvement: +{best_gold - old_gold_return:.2f} percentage points')

    print(f'\nCrude Oil:')
    print(f'  Old: {old_oil_return:.2f}%')
    print(f'  New: {best_oil:.2f}%')
    print(f'  Improvement: +{best_oil - old_oil_return:.2f} percentage points')

    print(f'\nAverage:')
    print(f'  Old: {old_avg_return:.2f}%')
    print(f'  New: {best_avg:.2f}%')
    print(f'  Improvement: +{best_avg - old_avg_return:.2f} percentage points')

    return df_results


if __name__ == '__main__':
    results = run_comparison()
