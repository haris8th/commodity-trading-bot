"""
MACD (Moving Average Convergence Divergence) Strategy
- Entry: MACD line crosses above/below Signal line
- Exit: Take profit at 55 pips, Stop loss at 22 pips
- Timeframe: 15-min candles
"""

class MACDStrategy:
    def __init__(self):
        self.name = "MACD Strategy"
        self.fast_period = 12
        self.slow_period = 26
        self.signal_period = 9
        self.take_profit = 55
        self.stop_loss = 22

    def calculate_ema(self, prices, period):
        """Calculate Exponential Moving Average"""
        if len(prices) < period:
            return None

        # Simple calculation for EMA
        multiplier = 2 / (period + 1)
        ema = sum(prices[:period]) / period

        for price in prices[period:]:
            ema = price * multiplier + ema * (1 - multiplier)

        return ema

    def calculate_macd(self, prices):
        """Calculate MACD line, Signal line, and Histogram"""
        if len(prices) < self.slow_period:
            return None, None, None

        fast_ema = self.calculate_ema(prices, self.fast_period)
        slow_ema = self.calculate_ema(prices, self.slow_period)

        if fast_ema is None or slow_ema is None:
            return None, None, None

        macd_line = fast_ema - slow_ema
        signal_line = self.calculate_ema([macd_line], self.signal_period)

        if signal_line is None:
            return macd_line, None, None

        histogram = macd_line - signal_line
        return macd_line, signal_line, histogram

    def generate_signal(self, ohlc_data):
        """
        Generate trading signal based on MACD crossover
        Returns: 1 (BUY), -1 (SELL), 0 (HOLD)
        """
        if len(ohlc_data) < self.slow_period + self.signal_period:
            return 0

        closes = [candle['close'] for candle in ohlc_data]

        # Current MACD
        macd_curr, signal_curr, _ = self.calculate_macd(closes)

        # Previous MACD
        macd_prev, signal_prev, _ = self.calculate_macd(closes[:-1])

        if any(x is None for x in [macd_curr, signal_curr, macd_prev, signal_prev]):
            return 0

        # MACD crosses above Signal line = BUY
        if macd_prev <= signal_prev and macd_curr > signal_curr:
            return 1

        # MACD crosses below Signal line = SELL
        elif macd_prev >= signal_prev and macd_curr < signal_curr:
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
    strategy = MACDStrategy()

    # Mock OHLC data
    mock_data = [
        {'close': 1.0800 + (i * 0.0005)} for i in range(100)
    ]

    signal = strategy.generate_signal(mock_data)
    print(f"Signal: {signal} (1=BUY, -1=SELL, 0=HOLD)")
