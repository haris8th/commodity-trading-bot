"""
Three Winning Strategies for Commodities

Commodity markets have strong trends, so we need strategies that:
1. Capture trends quickly
2. Generate 20-50+ trades per year
3. Achieve 55%+ win rate
4. Maximize risk/reward ratio
"""

import pandas as pd
import numpy as np
from config import BACKTEST


class Strategy1_FastMAMomentum:
    """
    Strategy #1: Fast MA + Momentum Filter

    - Uses 10/20 day MAs (instead of 20/50) for faster signals
    - Adds MACD for momentum confirmation
    - Better entry timing, more trades
    """

    def __init__(self):
        self.name = "Fast MA + MACD Momentum"

    def calculate_indicators(self, data):
        df = data[['Close']].copy()
        df.columns = ['close']

        # Fast moving averages
        df['ma_fast'] = df['close'].rolling(10).mean()
        df['ma_slow'] = df['close'].rolling(20).mean()

        # MACD for momentum
        ema_12 = df['close'].ewm(span=12).mean()
        ema_26 = df['close'].ewm(span=26).mean()
        df['macd'] = ema_12 - ema_26
        df['macd_signal'] = df['macd'].ewm(span=9).mean()
        df['macd_hist'] = df['macd'] - df['macd_signal']

        # ATR for volatility-based stops
        df['tr'] = np.maximum(
            df['close'].diff().abs(),
            np.maximum(
                abs(df['close'] - df['close'].shift(1)),
                abs(df['close'] - df['close'].shift(1))
            )
        )
        df['atr'] = df['tr'].rolling(14).mean()

        return df

    def generate_signals(self, df):
        df['signal'] = 0

        for i in range(1, len(df)):
            if pd.isna(df['ma_fast'].iloc[i]) or pd.isna(df['macd_hist'].iloc[i]):
                continue

            prev_ma_fast = df['ma_fast'].iloc[i-1]
            curr_ma_fast = df['ma_fast'].iloc[i]
            prev_ma_slow = df['ma_slow'].iloc[i-1]
            curr_ma_slow = df['ma_slow'].iloc[i]

            prev_macd_hist = df['macd_hist'].iloc[i-1]
            curr_macd_hist = df['macd_hist'].iloc[i]

            # BUY: Fast MA > Slow MA AND MACD histogram crosses positive
            if (curr_ma_fast > curr_ma_slow and
                prev_macd_hist <= 0 and curr_macd_hist > 0):
                df.loc[df.index[i], 'signal'] = 1

            # SELL: Fast MA < Slow MA AND MACD histogram crosses negative
            elif (curr_ma_fast < curr_ma_slow and
                  prev_macd_hist >= 0 and curr_macd_hist < 0):
                df.loc[df.index[i], 'signal'] = -1

        return df

    def run_backtest(self, data):
        df = self.calculate_indicators(data)
        df = self.generate_signals(df)

        cash = BACKTEST['initial_cash']
        position = None
        trades = []

        for i in range(len(df)):
            price = df['close'].iloc[i]
            signal = df['signal'].iloc[i]
            atr = df['atr'].iloc[i]

            if position is None and signal == 1:
                position = {
                    'entry_price': price,
                    'entry_idx': i,
                    'type': 'long',
                    'atr': atr if not pd.isna(atr) else price * 0.02
                }

            elif position is not None and position['type'] == 'long':
                # ATR-based stop (2x ATR)
                stop_price = position['entry_price'] - (position['atr'] * 2)
                # Profit target (5x ATR)
                target_price = position['entry_price'] + (position['atr'] * 5)

                if price <= stop_price or price >= target_price or signal == -1:
                    pnl = price - position['entry_price']
                    trades.append({
                        'entry_price': position['entry_price'],
                        'exit_price': price,
                        'pnl': pnl,
                        'return_pct': (pnl / position['entry_price']) * 100
                    })
                    position = None

        return self.calculate_results(trades)

    def calculate_results(self, trades):
        if not trades:
            return {
                'trades': 0, 'winning': 0, 'losing': 0, 'win_rate': 0,
                'total_pnl': 0, 'final_value': BACKTEST['initial_cash'],
                'total_return': 0, 'avg_win': 0, 'avg_loss': 0
            }

        total_pnl = sum(t['pnl'] for t in trades)
        winning = sum(1 for t in trades if t['pnl'] > 0)
        losing = sum(1 for t in trades if t['pnl'] < 0)

        return {
            'trades': len(trades),
            'winning': winning,
            'losing': losing,
            'win_rate': (winning / len(trades) * 100) if trades else 0,
            'total_pnl': total_pnl,
            'final_value': BACKTEST['initial_cash'] + total_pnl,
            'total_return': (total_pnl / BACKTEST['initial_cash'] * 100),
            'avg_win': sum(t['pnl'] for t in trades if t['pnl'] > 0) / max(winning, 1),
            'avg_loss': sum(t['pnl'] for t in trades if t['pnl'] < 0) / max(losing, 1),
        }


class Strategy2_VolatilityBreakout:
    """
    Strategy #2: Volatility Breakout (Best for Trending Markets)

    - Enters on breakout above 20-day high
    - Uses ATR for stop placement (volatility-adjusted)
    - Exits on breakout below 20-day low OR profit target
    - Very effective for commodity trends
    """

    def __init__(self, lookback=20, atr_multiplier_stop=1.5, atr_multiplier_target=3.0):
        self.name = "Volatility Breakout"
        self.lookback = lookback
        self.atr_mult_stop = atr_multiplier_stop
        self.atr_mult_target = atr_multiplier_target

    def calculate_indicators(self, data):
        df = data[['Close', 'High', 'Low']].copy()
        df.columns = ['close', 'high', 'low']

        # Support/Resistance
        df['high_20'] = df['high'].rolling(self.lookback).max()
        df['low_20'] = df['low'].rolling(self.lookback).min()

        # ATR for volatility
        df['tr'] = np.maximum(
            df['high'] - df['low'],
            np.maximum(
                abs(df['high'] - df['close'].shift(1)),
                abs(df['low'] - df['close'].shift(1))
            )
        )
        df['atr'] = df['tr'].rolling(14).mean()

        return df

    def generate_signals(self, df):
        df['signal'] = 0

        for i in range(1, len(df)):
            if pd.isna(df['high_20'].iloc[i]) or pd.isna(df['atr'].iloc[i]):
                continue

            curr_close = df['close'].iloc[i]
            curr_high = df['high'].iloc[i]
            curr_low = df['low'].iloc[i]

            prev_close = df['close'].iloc[i-1]
            prev_high_20 = df['high_20'].iloc[i-1]
            prev_low_20 = df['low_20'].iloc[i-1]

            # BUY: Break above 20-day high
            if prev_close <= prev_high_20 and curr_high > prev_high_20:
                df.loc[df.index[i], 'signal'] = 1

            # SELL: Break below 20-day low
            elif prev_close >= prev_low_20 and curr_low < prev_low_20:
                df.loc[df.index[i], 'signal'] = -1

        return df

    def run_backtest(self, data):
        df = self.calculate_indicators(data)
        df = self.generate_signals(df)

        position = None
        trades = []

        for i in range(len(df)):
            price = df['close'].iloc[i]
            signal = df['signal'].iloc[i]
            atr = df['atr'].iloc[i]

            if position is None and signal == 1:
                position = {
                    'entry_price': price,
                    'atr': atr if not pd.isna(atr) else price * 0.02,
                    'type': 'long'
                }

            elif position is not None and position['type'] == 'long':
                stop = position['entry_price'] - (position['atr'] * self.atr_mult_stop)
                target = position['entry_price'] + (position['atr'] * self.atr_mult_target)

                if price <= stop or price >= target or signal == -1:
                    pnl = price - position['entry_price']
                    trades.append({
                        'entry_price': position['entry_price'],
                        'exit_price': price,
                        'pnl': pnl,
                        'return_pct': (pnl / position['entry_price']) * 100
                    })
                    position = None

        return self.calculate_results(trades)

    def calculate_results(self, trades):
        if not trades:
            return {
                'trades': 0, 'winning': 0, 'losing': 0, 'win_rate': 0,
                'total_pnl': 0, 'final_value': BACKTEST['initial_cash'],
                'total_return': 0, 'avg_win': 0, 'avg_loss': 0
            }

        total_pnl = sum(t['pnl'] for t in trades)
        winning = sum(1 for t in trades if t['pnl'] > 0)
        losing = sum(1 for t in trades if t['pnl'] < 0)

        return {
            'trades': len(trades),
            'winning': winning,
            'losing': losing,
            'win_rate': (winning / len(trades) * 100) if trades else 0,
            'total_pnl': total_pnl,
            'final_value': BACKTEST['initial_cash'] + total_pnl,
            'total_return': (total_pnl / BACKTEST['initial_cash'] * 100),
            'avg_win': sum(t['pnl'] for t in trades if t['pnl'] > 0) / max(winning, 1),
            'avg_loss': sum(t['pnl'] for t in trades if t['pnl'] < 0) / max(losing, 1),
        }


class Strategy3_TrendFollowerWithATR:
    """
    Strategy #3: Pure Trend Follower with ATR Management

    - Simple: Buy when price > 50-day MA
    - Hold: Until price < 50-day MA
    - Exit: ATR-based trailing stop
    - Best for strong trends
    """

    def __init__(self, ma_period=50, atr_multiple=2.0):
        self.name = "Trend Follower + ATR Stop"
        self.ma_period = ma_period
        self.atr_mult = atr_multiple

    def calculate_indicators(self, data):
        df = data[['Close', 'High', 'Low']].copy()
        df.columns = ['close', 'high', 'low']

        df['ma'] = df['close'].rolling(self.ma_period).mean()

        # ATR
        df['tr'] = np.maximum(
            df['high'] - df['low'],
            np.maximum(
                abs(df['high'] - df['close'].shift(1)),
                abs(df['low'] - df['close'].shift(1))
            )
        )
        df['atr'] = df['tr'].rolling(14).mean()

        return df

    def run_backtest(self, data):
        df = self.calculate_indicators(data)

        position = None
        trades = []
        highest = 0

        for i in range(len(df)):
            price = df['close'].iloc[i]
            ma = df['ma'].iloc[i]
            atr = df['atr'].iloc[i] if not pd.isna(df['atr'].iloc[i]) else price * 0.02

            if pd.isna(ma):
                continue

            if position is None and price > ma:
                # BUY: Price above MA
                position = {
                    'entry_price': price,
                    'highest': price,
                    'atr': atr,
                    'type': 'long'
                }
                highest = price

            elif position is not None and position['type'] == 'long':
                highest = max(highest, price)

                # ATR-based trailing stop
                stop_price = highest - (atr * self.atr_mult)

                if price < ma or price <= stop_price:
                    pnl = price - position['entry_price']
                    trades.append({
                        'entry_price': position['entry_price'],
                        'exit_price': price,
                        'pnl': pnl,
                        'return_pct': (pnl / position['entry_price']) * 100
                    })
                    position = None
                    highest = 0

        return self.calculate_results(trades)

    def calculate_results(self, trades):
        if not trades:
            return {
                'trades': 0, 'winning': 0, 'losing': 0, 'win_rate': 0,
                'total_pnl': 0, 'final_value': BACKTEST['initial_cash'],
                'total_return': 0, 'avg_win': 0, 'avg_loss': 0
            }

        total_pnl = sum(t['pnl'] for t in trades)
        winning = sum(1 for t in trades if t['pnl'] > 0)
        losing = sum(1 for t in trades if t['pnl'] < 0)

        return {
            'trades': len(trades),
            'winning': winning,
            'losing': losing,
            'win_rate': (winning / len(trades) * 100) if trades else 0,
            'total_pnl': total_pnl,
            'final_value': BACKTEST['initial_cash'] + total_pnl,
            'total_return': (total_pnl / BACKTEST['initial_cash'] * 100),
            'avg_win': sum(t['pnl'] for t in trades if t['pnl'] > 0) / max(winning, 1),
            'avg_loss': sum(t['pnl'] for t in trades if t['pnl'] < 0) / max(losing, 1),
        }
