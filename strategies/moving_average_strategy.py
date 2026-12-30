"""
Moving Average Crossover Strategy
- Entry: Fast MA (20) crosses above/below Slow MA (50)
- Exit: Take profit at 60 pips, Stop loss at 25 pips
- Timeframe: 15-min candles
"""

class MovingAverageStrategy:
    def __init__(self):
        self.name = "Moving Average Strategy"
        self.fast_period = 20
        self.slow_period = 50
        self.take_profit = 60
        self.stop_loss = 25

    def calculate_ma(self, prices, period):
        """Calculate Simple Moving Average"""
        if len(prices) < period:
            return None
        return sum(prices[-period:]) / period

    def generate_signal(self, ohlc_data):
        """
        Generate trading signal based on MA crossover
        Returns: 1 (BUY), -1 (SELL), 0 (HOLD)
        """
        if len(ohlc_data) < self.slow_period + 1:
            return 0

        closes = [candle['close'] for candle in ohlc_data]

        # Calculate current and previous MAs
        fast_ma_current = self.calculate_ma(closes, self.fast_period)
        slow_ma_current = self.calculate_ma(closes, self.slow_period)

        fast_ma_prev = self.calculate_ma(closes[:-1], self.fast_period)
        slow_ma_prev = self.calculate_ma(closes[:-1], self.slow_period)

        if fast_ma_current is None or slow_ma_current is None:
            return 0

        # Golden Cross (Fast MA crosses above Slow MA) = BUY
        if fast_ma_prev <= slow_ma_prev and fast_ma_current > slow_ma_current:
            return 1

        # Death Cross (Fast MA crosses below Slow MA) = SELL
        elif fast_ma_prev >= slow_ma_prev and fast_ma_current < slow_ma_current:
            return -1

        return 0

    def get_exit_levels(self, entry_price, side):
        """Calculate TP and SL levels"""
        if side == 1:  # BUY
            tp = entry_price + self.take_profit * 0.0001
            sl = entry_price - self.stop_loss * 0.0001
        else:  # SELL
            tp = entry_price - self.take_profit * 0.0001
            sl = entry_price + self.stop_loss * 0.0001
        return tp, sl


# Example usage
if __name__ == "__main__":
    strategy = MovingAverageStrategy()

    # Mock OHLC data showing uptrend
    mock_data = [
        {'close': 1.0800}, {'close': 1.0805}, {'close': 1.0810},
        {'close': 1.0815}, {'close': 1.0820}, {'close': 1.0825},
        {'close': 1.0830}, {'close': 1.0835}, {'close': 1.0840},
        {'close': 1.0845}, {'close': 1.0850}, {'close': 1.0855},
        {'close': 1.0860}, {'close': 1.0865}, {'close': 1.0870},
    ] * 4  # Repeat to have enough data

    signal = strategy.generate_signal(mock_data)
    print(f"Signal: {signal} (1=BUY, -1=SELL, 0=HOLD)")
