"""Manual test of optimized parameters"""

from simple_backtest import SimpleBacktester
from config import COMMODITIES, BACKTEST


def test_parameters(commodity_symbol, commodity_name, params_list):
    """Test multiple parameter sets"""
    print(f'\n{"="*70}')
    print(f'{commodity_name}')
    print(f'{"="*70}\n')

    results = []
    for params in params_list:
        backtester = SimpleBacktester(
            short_ma=params['short_ma'],
            long_ma=params['long_ma'],
            rsi_period=14,
            rsi_level=params['rsi_level'],
            stop_loss_pct=params['stop_loss'],
            take_profit_pct=params['take_profit']
        )

        result = backtester.run_backtest(commodity_symbol)

        if result:
            results.append((params, result))

            print(f"SMA({params['short_ma']},{params['long_ma']}) "
                  f"RSI({params['rsi_level']}) "
                  f"SL({params['stop_loss']:.1f}%) "
                  f"TP({params['take_profit']:.1f}%)")
            print(f"  Return: {result['total_return']:.2f}% | "
                  f"Value: ${result['final_value']:.2f} | "
                  f"Trades: {result['total_trades']} (W: {result['winning_trades']})\n")

    # Show best result
    if results:
        best = max(results, key=lambda x: x[1]['total_return'])
        print(f'\n{"="*70}')
        print(f'BEST for {commodity_name}:')
        print(f'{"="*70}')
        print(f"Parameters:")
        print(f"  Short MA: {best[0]["short_ma"]}")
        print(f"  Long MA: {best[0]["long_ma"]}")
        print(f"  RSI Level: {best[0]["rsi_level"]}")
        print(f"  Stop Loss: {best[0]["stop_loss"]:.1f}%")
        print(f"  Take Profit: {best[0]["take_profit"]:.1f}%")
        print(f"\nResults:")
        print(f"  Initial: ${BACKTEST['initial_cash']:.2f}")
        print(f"  Final: ${best[1]['final_value']:.2f}")
        print(f"  P&L: ${best[1]['final_value'] - BACKTEST['initial_cash']:.2f}")
        print(f"  Return: {best[1]['total_return']:.2f}%")
        print(f"  Trades: {best[1]['total_trades']} (Winners: {best[1]['winning_trades']})")

        return best[0], best[1]


# Test selected parameters
gold_params = [
    {'short_ma': 10, 'long_ma': 40, 'rsi_level': 30, 'stop_loss': 1.0, 'take_profit': 3.0},
    {'short_ma': 10, 'long_ma': 50, 'rsi_level': 40, 'stop_loss': 1.0, 'take_profit': 4.0},
    {'short_ma': 15, 'long_ma': 50, 'rsi_level': 30, 'stop_loss': 1.5, 'take_profit': 4.0},
    {'short_ma': 15, 'long_ma': 60, 'rsi_level': 40, 'stop_loss': 1.5, 'take_profit': 5.0},
    {'short_ma': 20, 'long_ma': 50, 'rsi_level': 50, 'stop_loss': 2.0, 'take_profit': 5.0},  # Default
]

oil_params = [
    {'short_ma': 10, 'long_ma': 40, 'rsi_level': 30, 'stop_loss': 1.0, 'take_profit': 3.0},
    {'short_ma': 10, 'long_ma': 50, 'rsi_level': 40, 'stop_loss': 1.0, 'take_profit': 4.0},
    {'short_ma': 15, 'long_ma': 50, 'rsi_level': 30, 'stop_loss': 1.5, 'take_profit': 4.0},
    {'short_ma': 15, 'long_ma': 60, 'rsi_level': 40, 'stop_loss': 1.5, 'take_profit': 5.0},
    {'short_ma': 20, 'long_ma': 50, 'rsi_level': 50, 'stop_loss': 2.0, 'take_profit': 5.0},  # Default
]

print('='*70)
print('MANUAL PARAMETER TEST - BASELINE VS OPTIMIZED')
print('='*70)
print(f'Date Range: {BACKTEST["start_date"]} to {BACKTEST["end_date"]}')
print(f'Initial Capital: ${BACKTEST["initial_cash"]:.2f}')

best_gold = test_parameters('GC=F', 'GOLD (COMEX)', gold_params)
best_oil = test_parameters('CL=F', 'CRUDE OIL (WTI)', oil_params)

print('\n' + '='*70)
print('SUMMARY - BASELINE VS BEST FOUND')
print('='*70)

if best_gold:
    print(f'\nGOLD:')
    print(f'  Baseline: -0.39%')
    print(f'  Optimized: {best_gold[1]["total_return"]:.2f}%')
    improvement_gold = best_gold[1]["total_return"] - (-0.39)
    print(f'  Improvement: +{improvement_gold:.2f} percentage points')

if best_oil:
    print(f'\nCRUDE OIL:')
    print(f'  Baseline: +0.02%')
    print(f'  Optimized: {best_oil[1]["total_return"]:.2f}%')
    improvement_oil = best_oil[1]["total_return"] - 0.02
    print(f'  Improvement: +{improvement_oil:.2f} percentage points')
