# Trading Strategies Guide

This document describes all available trading strategies and how to compare their performance.

---

## 📊 Available Strategies

### 1. **RSI Strategy** (Relative Strength Index)
- **File**: `strategies/rsi_strategy.py`
- **Logic**: 
  - **BUY**: When RSI < 30 (Oversold)
  - **SELL**: When RSI > 70 (Overbought)
- **Parameters**:
  - RSI Period: 14
  - Oversold Level: 30
  - Overbought Level: 70
  - Take Profit: 50 pips
  - Stop Loss: 20 pips
- **Best For**: Mean reversion trading, identifying overextended moves
- **Timeframe**: 15-minute candles

**Example**:
```python
from strategies.rsi_strategy import RSIStrategy

strategy = RSIStrategy()
signal = strategy.generate_signal(ohlc_data)  # Returns 1 (BUY), -1 (SELL), or 0 (HOLD)
tp, sl = strategy.get_exit_levels(entry_price, side)  # Get Take Profit & Stop Loss
```

---

### 2. **Moving Average Strategy** (MA Crossover)
- **File**: `strategies/moving_average_strategy.py`
- **Logic**:
  - **BUY**: When Fast MA (20) crosses above Slow MA (50) - Golden Cross
  - **SELL**: When Fast MA crosses below Slow MA - Death Cross
- **Parameters**:
  - Fast MA Period: 20
  - Slow MA Period: 50
  - Take Profit: 60 pips
  - Stop Loss: 25 pips
- **Best For**: Trend following, identifying trend changes
- **Timeframe**: 15-minute candles

**Example**:
```python
from strategies.moving_average_strategy import MovingAverageStrategy

strategy = MovingAverageStrategy()
signal = strategy.generate_signal(ohlc_data)
tp, sl = strategy.get_exit_levels(entry_price, side)
```

---

### 3. **MACD Strategy** (Moving Average Convergence Divergence)
- **File**: `strategies/macd_strategy.py`
- **Logic**:
  - **BUY**: When MACD line crosses above Signal line
  - **SELL**: When MACD line crosses below Signal line
- **Parameters**:
  - Fast EMA: 12
  - Slow EMA: 26
  - Signal Line: 9
  - Take Profit: 55 pips
  - Stop Loss: 22 pips
- **Best For**: Momentum detection, identifying convergence/divergence
- **Timeframe**: 15-minute candles

**Example**:
```python
from strategies.macd_strategy import MACDStrategy

strategy = MACDStrategy()
signal = strategy.generate_signal(ohlc_data)
tp, sl = strategy.get_exit_levels(entry_price, side)
```

---

### 4. **Bollinger Bands Strategy**
- **File**: `strategies/bollinger_bands_strategy.py`
- **Logic**:
  - **BUY**: When price touches Lower Band (Mean reversion play)
  - **SELL**: When price touches Upper Band (Mean reversion play)
- **Parameters**:
  - Period: 20
  - Standard Deviations: 2
  - Take Profit: 70 pips
  - Stop Loss: 30 pips
- **Best For**: Range trading, volatility-based entries
- **Timeframe**: 15-minute candles

**Example**:
```python
from strategies.bollinger_bands_strategy import BollingerBandsStrategy

strategy = BollingerBandsStrategy()
signal = strategy.generate_signal(ohlc_data)
tp, sl = strategy.get_exit_levels(entry_price, side)
```

---

## 🔄 Strategy Manager

The **Strategy Manager** (`strategy_manager.py`) handles all strategy operations:

### Key Features

1. **Run All Strategies**: Get signals from all strategies simultaneously
2. **Track Performance**: Automatically track win/loss statistics
3. **Compare Results**: Compare win rates, P&L, profit factors across strategies
4. **Score Strategies**: Calculate overall strategy score based on performance
5. **Find Best Strategy**: Identify which strategy is currently winning

### Usage

```python
from strategy_manager import StrategyManager

# Initialize manager
manager = StrategyManager()

# Get signals from all strategies
signals = manager.get_all_signals(ohlc_data)
# Returns: {'rsi': {'signal': 1, ...}, 'moving_average': {...}, ...}

# Record trade result
manager.record_trade_result('rsi', entry_price=1.0850, exit_price=1.0860, side=1)

# Get performance comparison
comparison = manager.compare_strategies()
# Returns ranked list with win rates, P&L, scores, etc.

# Find best strategy
best = manager.get_winning_strategy()
print(f"Best strategy: {best['name']} with {best['win_rate']}% win rate")

# Save results
manager.save_results('strategy_results.json')
```

---

## 📊 Viewing Strategy Comparison

### Online Dashboard

**URL**: `http://localhost:5000/strategies`

The strategy comparison dashboard shows:
- **Rankings Table**: All strategies ranked by score
- **Strategy Cards**: Detailed metrics for each strategy
- **Charts**:
  - Win Rate Comparison
  - Total P&L Comparison
  - Profit Factor
  - Overall Strategy Score

### API Endpoints

#### Get Strategy Comparison
```bash
GET /api/strategies/comparison
```

**Response**:
```json
{
  "success": true,
  "rankings": [
    {
      "strategy": "moving_average",
      "name": "Moving Average Strategy",
      "trades": 5,
      "wins": 4,
      "losses": 1,
      "win_rate": 80.0,
      "total_pnl": 250.5,
      "avg_win": 62.625,
      "avg_loss": -50.0,
      "profit_factor": 1.25,
      "score": 100.0
    },
    ...
  ],
  "best_strategy": {
    "name": "moving_average",
    "full_name": "Moving Average Strategy",
    "win_rate": 80.0,
    "total_pnl": 250.5
  }
}
```

#### Get Strategy Signals
```bash
POST /api/strategies/signals
Content-Type: application/json

{
  "ohlc_data": [
    {"close": 1.0850},
    {"close": 1.0851},
    ...
  ]
}
```

#### Record Trade
```bash
POST /api/strategies/record-trade
Content-Type: application/json

{
  "strategy_name": "rsi",
  "entry_price": 1.0850,
  "exit_price": 1.0860,
  "side": 1
}
```

#### List Strategies
```bash
GET /api/strategies/list
```

---

## 🎯 Performance Metrics Explained

| Metric | Formula | What It Means |
|--------|---------|---------------|
| **Win Rate** | Wins / Total Trades × 100 | % of profitable trades |
| **Total P&L** | Sum of all trade profits/losses | Overall profitability |
| **Avg Win** | Sum of winning trades / Number of wins | Average profit per win |
| **Avg Loss** | Sum of losing trades / Number of losses | Average loss per loss |
| **Profit Factor** | Avg Win / Avg Loss | How much wins exceed losses |
| **Score** | Win Rate × Profit Factor | Overall strategy quality |

---

## 🏆 Strategy Selection Tips

1. **Win Rate > 50%**: Strategy is profitable more often than not
2. **Profit Factor > 1.0**: Wins are larger than losses
3. **Score > 50**: Strategy is considered strong
4. **Consistent Performance**: Avoid strategies with high variance

---

## 🔧 Creating Custom Strategies

To create a new strategy, follow this template:

```python
class MyStrategy:
    def __init__(self):
        self.name = "My Custom Strategy"
        # Set parameters here
        
    def generate_signal(self, ohlc_data):
        """
        Generate trading signal
        Returns: 1 (BUY), -1 (SELL), 0 (HOLD)
        """
        # Implement your logic
        return signal
    
    def get_exit_levels(self, entry_price, side):
        """Calculate TP and SL levels"""
        if side == 1:  # BUY
            tp = entry_price + self.take_profit * 0.0001
            sl = entry_price - self.stop_loss * 0.0001
        else:  # SELL
            tp = entry_price - self.take_profit * 0.0001
            sl = entry_price + self.stop_loss * 0.0001
        return tp, sl
```

Then add it to the Strategy Manager:

```python
# In strategy_manager.py
from strategies.my_strategy import MyStrategy

self.strategies = {
    'rsi': RSIStrategy(),
    'moving_average': MovingAverageStrategy(),
    'macd': MACDStrategy(),
    'bollinger_bands': BollingerBandsStrategy(),
    'my_strategy': MyStrategy(),  # Add here
}
```

---

## 📈 Running Strategies in Paper Trading

```python
from strategy_manager import StrategyManager
import MetaTrader5 as mt5

manager = StrategyManager()

# In your trading loop
while trading_enabled:
    # Get latest candles
    ohlc_data = get_latest_candles()
    
    # Get signals from all strategies
    signals = manager.get_all_signals(ohlc_data)
    
    # Execute trades based on best strategy
    best = manager.get_winning_strategy()
    if best and signals[best['name']]['signal'] == 1:
        # Place BUY order
        entry_price = ohlc_data[-1]['close']
        tp, sl = manager.strategies[best['name']].get_exit_levels(entry_price, 1)
        
        # Record the trade later when it closes
        exit_price = ...
        manager.record_trade_result(best['name'], entry_price, exit_price, 1)
```

---

## 🎓 Learning Resources

- **RSI**: https://www.investopedia.com/terms/r/rsi.asp
- **Moving Averages**: https://www.investopedia.com/terms/m/movingaverage.asp
- **MACD**: https://www.investopedia.com/terms/m/macd.asp
- **Bollinger Bands**: https://www.investopedia.com/terms/b/bollingerbands.asp

---

## 📌 Summary

| Strategy | Type | Best For | Difficulty |
|----------|------|----------|------------|
| **RSI** | Oscillator | Mean Reversion | Easy |
| **Moving Average** | Trend | Trend Following | Easy |
| **MACD** | Momentum | Momentum Trading | Medium |
| **Bollinger Bands** | Volatility | Range Trading | Medium |

**Start with RSI or Moving Average for best results!** 🚀
