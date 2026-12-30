"""
Bollinger Bands Strategy
- Entry: Price touches Lower Band = BUY, Price touches Upper Band = SELL
- Exit: Take profit at 70 pips, Stop loss at 30 pips
- Timeframe: 15-min candles
"""

import math

class BollingerBandsStrategy:
    def __init__(self):
        self.name = "Bollinger Bands Strategy"
        self.period = 20
        self.std_dev = 2
        self.take_profit = 70
        self.stop_loss = 30

    def calculate_sma(self, prices, period):
        """Calculate Simple Moving Average"""
        if len(prices) < period:
            return None
        return sum(prices[-period:]) / period

    def calculate_std_dev(self, prices, period):
        """Calculate Standard Deviation"""
        if len(prices) < period:
            return None

        sma = self.calculate_sma(prices, period)
        variance = sum((p - sma) ** 2 for p in prices[-period:]) / period
        return math.sqrt(variance)

    def generate_signal(self, ohlc_data):
        """
        Generate trading signal based on Bollinger Bands
        Returns: 1 (BUY), -1 (SELL), 0 (HOLD)
        """
        if len(ohlc_data) < self.period:
            return 0

        closes = [candle['close'] for candle in ohlc_data]
        current_price = closes[-1]

        # Calculate middle band (SMA)
        middle_band = self.calculate_sma(closes, self.period)
        std_dev = self.calculate_std_dev(closes, self.period)

        if middle_band is None or std_dev is None:
            return 0

        # Calculate upper and lower bands
        upper_band = middle_band + (std_dev * self.std_dev)
        lower_band = middle_band - (std_dev * self.std_dev)

        # Tolerance for band touch (within 1%)
        tolerance = (upper_band - lower_band) * 0.01

        # Price touches Lower Band = BUY
        if abs(current_price - lower_band) < tolerance:
            return 1

        # Price touches Upper Band = SELL
        elif abs(current_price - upper_band) < tolerance:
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
    strategy = BollingerBandsStrategy()

    # Mock OHLC data
    mock_data = [
        {'close': 1.0850 + (0.0001 * math.sin(i/10))} for i in range(50)
    ]

    signal = strategy.generate_signal(mock_data)
    print(f"Signal: {signal} (1=BUY, -1=SELL, 0=HOLD)")
