# Trading Bot Configuration

# Commodities to trade
COMMODITIES = {
    'GC=F': 'Gold (COMEX)',      # Gold futures
    'CL=F': 'Crude Oil (WTI)',   # Crude oil futures
}

# Strategy parameters
STRATEGY = {
    'short_ma_period': 20,          # Short moving average period
    'long_ma_period': 50,           # Long moving average period
    'rsi_period': 14,               # RSI period
    'rsi_oversold': 30,             # RSI oversold threshold
    'rsi_overbought': 70,           # RSI overbought threshold
}

# Risk management
RISK_MANAGEMENT = {
    'position_size': 100,           # Dollars per trade
    'stop_loss_pct': 2.0,          # Stop loss percentage
    'take_profit_pct': 5.0,        # Take profit percentage
    'max_positions': 2,             # Max concurrent positions
}

# Backtesting
BACKTEST = {
    'initial_cash': 10000,          # Starting capital
    'start_date': '2022-01-01',
    'end_date': '2024-12-31',
    'commission': 0.001,            # Commission per trade (0.1%)
}

# Demo trading (paper trading)
DEMO = {
    'initial_cash': 10000,
    'update_interval': 60,          # Seconds between updates
}
