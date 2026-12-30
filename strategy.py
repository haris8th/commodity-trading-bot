import backtrader as bt
import numpy as np
from config import STRATEGY, RISK_MANAGEMENT


class CommodityTradingStrategy(bt.Strategy):
    """
    MA Crossover Strategy with RSI Confirmation

    Rules:
    - BUY: Short MA crosses above Long MA + RSI < 50 (momentum confirmation)
    - SELL: Short MA crosses below Long MA + RSI > 50
    - Risk: Stop loss at STOP_LOSS_PCT below entry
    - Profit: Take profit at TAKE_PROFIT_PCT above entry
    """

    params = (
        ('short_ma', STRATEGY['short_ma_period']),
        ('long_ma', STRATEGY['long_ma_period']),
        ('rsi_period', STRATEGY['rsi_period']),
        ('stop_loss_pct', RISK_MANAGEMENT['stop_loss_pct']),
        ('take_profit_pct', RISK_MANAGEMENT['take_profit_pct']),
    )

    def __init__(self):
        self.short_ma = bt.indicators.SMA(self.data.close, period=self.params.short_ma)
        self.long_ma = bt.indicators.SMA(self.data.close, period=self.params.long_ma)
        self.rsi = bt.indicators.RSI(self.data.close, period=self.params.rsi_period)

        self.crossover = bt.indicators.CrossOver(self.short_ma, self.long_ma)

        self.entry_price = None
        self.position_type = None  # 'long' or 'short'

    def next(self):
        if not self.position:
            if self.crossover > 0 and self.rsi < 50:
                self.buy()
                self.entry_price = self.data.close[0]
                self.position_type = 'long'

            elif self.crossover < 0 and self.rsi > 50:
                self.sell()
                self.entry_price = self.data.close[0]
                self.position_type = 'short'
        else:
            if self.position_type == 'long':
                stop_price = self.entry_price * (1 - self.params.stop_loss_pct / 100)
                target_price = self.entry_price * (1 + self.params.take_profit_pct / 100)

                if self.data.close[0] <= stop_price or self.data.close[0] >= target_price:
                    self.close()

            elif self.position_type == 'short':
                stop_price = self.entry_price * (1 + self.params.stop_loss_pct / 100)
                target_price = self.entry_price * (1 - self.params.take_profit_pct / 100)

                if self.data.close[0] >= stop_price or self.data.close[0] <= target_price:
                    self.close()

    def log(self, txt):
        dt = self.datas[0].datetime.date(0)
        print(f'{dt.isoformat()} {txt}')

    def notify_trade(self, trade):
        if trade.isclosed:
            pnl_pct = (trade.pnl / trade.comm) * 100 if trade.comm else 0
            self.log(f'CLOSED | PnL: {trade.pnl:.2f} | PnL%: {pnl_pct:.2f}%')
        elif trade.isopen:
            self.log(f'OPENED @ {trade.price:.2f}')
