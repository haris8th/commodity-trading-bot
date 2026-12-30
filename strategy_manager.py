"""
Strategy Manager - Runs multiple strategies and compares performance
"""

import json
from datetime import datetime
from strategies.rsi_strategy import RSIStrategy
from strategies.moving_average_strategy import MovingAverageStrategy
from strategies.macd_strategy import MACDStrategy
from strategies.bollinger_bands_strategy import BollingerBandsStrategy


class StrategyManager:
    def __init__(self):
        """Initialize all available strategies"""
        self.strategies = {
            'rsi': RSIStrategy(),
            'moving_average': MovingAverageStrategy(),
            'macd': MACDStrategy(),
            'bollinger_bands': BollingerBandsStrategy(),
        }

        # Performance tracking for each strategy
        self.performance = {
            strategy_name: {
                'total_trades': 0,
                'winning_trades': 0,
                'losing_trades': 0,
                'total_pnl': 0,
                'win_rate': 0,
                'avg_win': 0,
                'avg_loss': 0,
                'profit_factor': 0,
            }
            for strategy_name in self.strategies.keys()
        }

    def get_all_signals(self, ohlc_data):
        """
        Get signals from all strategies
        Returns dict with strategy name -> signal (1=BUY, -1=SELL, 0=HOLD)
        """
        signals = {}

        for strategy_name, strategy in self.strategies.items():
            try:
                signal = strategy.generate_signal(ohlc_data)
                signals[strategy_name] = {
                    'signal': signal,
                    'strategy_name': strategy.name,
                }
            except Exception as e:
                signals[strategy_name] = {
                    'signal': 0,
                    'error': str(e),
                }

        return signals

    def get_strategy_performance(self):
        """Return performance metrics for all strategies"""
        return {
            'timestamp': datetime.now().isoformat(),
            'strategies': self.performance,
            'best_strategy': self._get_best_strategy(),
        }

    def _get_best_strategy(self):
        """Find the best performing strategy"""
        if not self.performance:
            return None

        best_name = max(
            self.performance.items(),
            key=lambda x: x[1]['win_rate'] if x[1]['total_trades'] > 0 else 0
        )

        return {
            'name': best_name[0],
            'full_name': self.strategies[best_name[0]].name,
            'win_rate': best_name[1]['win_rate'],
            'total_pnl': best_name[1]['total_pnl'],
        }

    def record_trade_result(self, strategy_name, entry_price, exit_price, side):
        """Record trade result for a strategy"""
        if strategy_name not in self.performance:
            return

        pnl = (exit_price - entry_price) * 10000 if side == 1 else (entry_price - exit_price) * 10000
        is_win = pnl > 0

        perf = self.performance[strategy_name]
        perf['total_trades'] += 1

        if is_win:
            perf['winning_trades'] += 1
            perf['avg_win'] = (perf['avg_win'] * (perf['winning_trades'] - 1) + pnl) / perf['winning_trades']
        else:
            perf['losing_trades'] += 1
            perf['avg_loss'] = (perf['avg_loss'] * (perf['losing_trades'] - 1) + pnl) / perf['losing_trades']

        perf['total_pnl'] += pnl
        perf['win_rate'] = (perf['winning_trades'] / perf['total_trades'] * 100) if perf['total_trades'] > 0 else 0

        # Calculate profit factor
        if perf['avg_loss'] != 0:
            perf['profit_factor'] = abs(perf['avg_win'] / perf['avg_loss'])

    def compare_strategies(self):
        """Compare all strategies and return rankings"""
        rankings = []

        for strategy_name, perf in self.performance.items():
            if perf['total_trades'] == 0:
                score = 0
            else:
                # Score based on win rate and profit factor
                score = (perf['win_rate'] * perf['profit_factor']) if perf['profit_factor'] > 0 else perf['win_rate']

            rankings.append({
                'strategy': strategy_name,
                'name': self.strategies[strategy_name].name,
                'trades': perf['total_trades'],
                'wins': perf['winning_trades'],
                'losses': perf['losing_trades'],
                'win_rate': round(perf['win_rate'], 2),
                'total_pnl': round(perf['total_pnl'], 2),
                'avg_win': round(perf['avg_win'], 2),
                'avg_loss': round(perf['avg_loss'], 2),
                'profit_factor': round(perf['profit_factor'], 2),
                'score': round(score, 2),
            })

        # Sort by score (best first)
        rankings.sort(key=lambda x: x['score'], reverse=True)

        return rankings

    def get_winning_strategy(self):
        """Get the strategy with highest win rate"""
        rankings = self.compare_strategies()
        return rankings[0] if rankings else None

    def save_results(self, filename='strategy_results.json'):
        """Save strategy performance results to file"""
        results = {
            'timestamp': datetime.now().isoformat(),
            'comparison': self.compare_strategies(),
            'detailed_performance': self.performance,
        }

        with open(filename, 'w') as f:
            json.dump(results, f, indent=2)

        return results


# Example usage
if __name__ == "__main__":
    manager = StrategyManager()

    # Mock OHLC data
    mock_data = [
        {'close': 1.0800 + (i * 0.0001)} for i in range(100)
    ]

    # Get signals from all strategies
    signals = manager.get_all_signals(mock_data)

    print("\n=== STRATEGY SIGNALS ===")
    for strategy_name, signal_info in signals.items():
        print(f"{signal_info['strategy_name']}: {signal_info['signal']}")

    # Record some mock trades
    manager.record_trade_result('rsi', 1.0850, 1.0860, 1)  # +10 pips win
    manager.record_trade_result('rsi', 1.0860, 1.0850, 1)  # -10 pips loss
    manager.record_trade_result('moving_average', 1.0850, 1.0870, 1)  # +20 pips win
    manager.record_trade_result('macd', 1.0850, 1.0840, 1)  # -10 pips loss
    manager.record_trade_result('bollinger_bands', 1.0850, 1.0875, 1)  # +25 pips win

    # Compare strategies
    print("\n=== STRATEGY COMPARISON ===")
    rankings = manager.compare_strategies()
    for i, rank in enumerate(rankings, 1):
        print(f"{i}. {rank['name']}")
        print(f"   Trades: {rank['trades']} | Win Rate: {rank['win_rate']}%")
        print(f"   P&L: {rank['total_pnl']} | Score: {rank['score']}\n")
