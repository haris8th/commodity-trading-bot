"""
RSI (Relative Strength Index) Strategy
- Entry: RSI < 30 (Oversold) = BUY, RSI > 70 (Overbought) = SELL
- Exit: Take profit at 50 pips, Stop loss at 20 pips
- Timeframe: 15-min candles
"""

class RSIStrategy:
    def __init__(self):
        self.name = "RSI Strategy"
        self.rsi_period = 14
        self.oversold = 30
        self.overbought = 70
        self.take_profit = 50
        self.stop_loss = 20

    def calculate_rsi(self, prices, period=14):
        """Calculate RSI indicator"""
        deltas = [prices[i] - prices[i-1] for i in range(1, len(prices))]
        gains = [d if d > 0 else 0 for d in deltas]
        losses = [-d if d < 0 else 0 for d in deltas]

        avg_gain = sum(gains[-period:]) / period
        avg_loss = sum(losses[-period:]) / period

        if avg_loss == 0:
            return 100
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        return rsi

    def generate_signal(self, ohlc_data):
        """
        Generate trading signal
        Returns: 1 (BUY), -1 (SELL), 0 (HOLD)
        """
        if len(ohlc_data) < self.rsi_period:
            return 0

        closes = [candle['close'] for candle in ohlc_data]
        rsi = self.calculate_rsi(closes, self.rsi_period)

        if rsi < self.oversold:
            return 1  # BUY signal
        elif rsi > self.overbought:
            return -1  # SELL signal
        else:
            return 0  # HOLD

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
    strategy = RSIStrategy()

    # Mock OHLC data
    mock_data = [
        {'close': 1.0850}, {'close': 1.0851}, {'close': 1.0849},
        {'close': 1.0848}, {'close': 1.0847}, {'close': 1.0846},
        {'close': 1.0845}, {'close': 1.0844}, {'close': 1.0843},
        {'close': 1.0842}, {'close': 1.0841}, {'close': 1.0840},
        {'close': 1.0839}, {'close': 1.0838}, {'close': 1.0837},
    ]

    signal = strategy.generate_signal(mock_data)
    print(f"Signal: {signal} (1=BUY, -1=SELL, 0=HOLD)")
