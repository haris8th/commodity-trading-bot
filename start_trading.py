"""
Multi-Strategy Trading Bot Launcher
Simple interface to start trading with all strategies
"""

import sys
from multi_strategy_trader import MultiStrategyTrader
from colorama import Fore, Back, Style, init

# Initialize colorama
init(autoreset=True)


def print_header():
    """Print application header"""
    print(f"\n{Back.BLUE}{Fore.WHITE}")
    print("=" * 70)
    print("🤖 MULTI-STRATEGY TRADING BOT 🤖")
    print("=" * 70)
    print(f"{Style.RESET_ALL}\n")


def get_user_input():
    """Get user input for trading parameters"""
    print(f"{Fore.CYAN}📋 TRADING CONFIGURATION{Style.RESET_ALL}\n")

    # Account details
    account = input(f"{Fore.YELLOW}Account Number (default 337519983): {Style.RESET_ALL}") or "337519983"
    password = input(f"{Fore.YELLOW}Password (default Harisahmad123@): {Style.RESET_ALL}") or "Harisahmad123@"
    server = input(f"{Fore.YELLOW}Server (default XMGlobal-MT5 9): {Style.RESET_ALL}") or "XMGlobal-MT5 9"

    # Trading parameters
    symbol = input(f"\n{Fore.YELLOW}Symbol to trade (default EURUSD): {Style.RESET_ALL}") or "EURUSD"
    interval = input(f"{Fore.YELLOW}Update interval in seconds (default 60): {Style.RESET_ALL}") or "60"
    max_trades = input(f"{Fore.YELLOW}Maximum trades per session (default 10): {Style.RESET_ALL}") or "10"

    return {
        'account': int(account),
        'password': password,
        'server': server,
        'symbol': symbol,
        'interval': int(interval),
        'max_trades': int(max_trades),
    }


def print_strategy_info():
    """Print information about strategies"""
    print(f"\n{Fore.CYAN}📊 AVAILABLE STRATEGIES{Style.RESET_ALL}\n")

    strategies = [
        ("1️⃣  RSI Strategy", "Oscillator", "Mean Reversion", "RSI < 30 = BUY, RSI > 70 = SELL"),
        ("2️⃣  Moving Average", "Trend", "Trend Following", "Golden Cross = BUY, Death Cross = SELL"),
        ("3️⃣  MACD Strategy", "Momentum", "Momentum Trading", "MACD > Signal = BUY, MACD < Signal = SELL"),
        ("4️⃣  Bollinger Bands", "Volatility", "Range Trading", "Touch Lower = BUY, Touch Upper = SELL"),
    ]

    for name, type_, best_for, signal in strategies:
        print(f"{Fore.GREEN}{name}{Style.RESET_ALL}")
        print(f"   Type: {type_}")
        print(f"   Best For: {best_for}")
        print(f"   Signal: {signal}")
        print()


def confirm_start(config):
    """Confirm trading configuration"""
    print(f"\n{Fore.CYAN}🔍 REVIEW CONFIGURATION{Style.RESET_ALL}\n")

    print(f"{Fore.WHITE}Account Number: {Fore.YELLOW}{config['account']}")
    print(f"{Fore.WHITE}Server: {Fore.YELLOW}{config['server']}")
    print(f"{Fore.WHITE}Symbol: {Fore.YELLOW}{config['symbol']}")
    print(f"{Fore.WHITE}Update Interval: {Fore.YELLOW}{config['interval']} seconds")
    print(f"{Fore.WHITE}Max Trades: {Fore.YELLOW}{config['max_trades']}")
    print()

    confirm = input(f"{Fore.GREEN}Start trading? (yes/no): {Style.RESET_ALL}").lower()
    return confirm in ['yes', 'y', '']


def main():
    """Main function"""
    print_header()
    print_strategy_info()

    config = get_user_input()

    if not confirm_start(config):
        print(f"\n{Fore.RED}❌ Trading cancelled{Style.RESET_ALL}\n")
        return

    # Create trader
    trader = MultiStrategyTrader(
        account_number=config['account'],
        password=config['password'],
        server=config['server']
    )

    # Connect to MT5
    if not trader.connect_mt5():
        print(f"\n{Fore.RED}❌ Failed to connect to MT5. Make sure MetaTrader5 is running and configured.{Style.RESET_ALL}\n")
        return

    # Get account info
    account_info = trader.get_account_info()
    if account_info:
        print(f"\n{Fore.GREEN}✅ Account Information:{Style.RESET_ALL}")
        print(f"   Balance: ${account_info['balance']:.2f}")
        print(f"   Equity: ${account_info['equity']:.2f}")
        print(f"   Margin: ${account_info['margin']:.2f}")
        print(f"   Margin Free: ${account_info['margin_free']:.2f}")
        print()

    # Start trading
    try:
        print(f"\n{Fore.CYAN}🚀 STARTING TRADING LOOP...{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}Press Ctrl+C to stop trading{Style.RESET_ALL}\n")

        trader.run_trading_loop(
            symbol=config['symbol'],
            interval=config['interval'],
            max_trades=config['max_trades']
        )
    except KeyboardInterrupt:
        print(f"\n\n{Fore.YELLOW}⏹️  Trading stopped by user{Style.RESET_ALL}")
    finally:
        trader.disconnect_mt5()
        print(f"\n{Fore.GREEN}✅ All trades closed and account disconnected{Style.RESET_ALL}\n")


if __name__ == "__main__":
    main()
