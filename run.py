#!/usr/bin/env python
"""Main entry point for the trading bot"""

import sys
from backtester import Backtester
from demo_trader import DemoTrader


def print_menu():
    print(f'\n{"="*60}')
    print('COMMODITY TRADING BOT')
    print(f'{"="*60}')
    print('\nSelect mode:')
    print('1. Backtest Strategy (Historical Data)')
    print('2. Demo Trading (Paper Simulation)')
    print('3. Live Trading (Interactive Brokers)')
    print('4. Exit')
    print(f'{"="*60}')


def run_backtester():
    print('\nStarting backtester...')
    backtester = Backtester()
    backtester.run_all_backtests()


def run_demo_trader():
    print('\nStarting demo trader (5 minutes)...')
    print('Note: This simulates real-time trading without real money')
    trader = DemoTrader()
    trader.run_demo(duration_minutes=5)


def run_live_trader():
    print('\n' + '='*60)
    print('⚠️  LIVE TRADING WARNING')
    print('='*60)
    print('''
This mode will execute REAL trades with REAL MONEY on your
Interactive Brokers account.

BEFORE PROCEEDING:
1. ✅ Have you completed backtesting?
2. ✅ Have you run demo trading for 1-2 weeks?
3. ✅ Have you tested on paper trading (port 7496)?
4. ✅ Is IB Gateway/TWS running and API enabled?
5. ✅ Do you understand the risks?

Trading commodities involves substantial risk of loss.
Only risk capital you can afford to lose.
    ''')

    confirm = input('Type "LIVE TRADING" to proceed (or press Enter to cancel): ').strip()

    if confirm != 'LIVE TRADING':
        print('Live trading cancelled.')
        return

    port = input('Enter port (7496=paper, 7497=live): ').strip()

    if port not in ['7496', '7497']:
        print('Invalid port')
        return

    mode = 'PAPER TRADING' if port == '7496' else 'LIVE TRADING'
    print(f'\nConnecting to {mode} on port {port}...')

    try:
        from live_trader import LiveTrader

        trader = LiveTrader(port=int(port))

        if trader.connect():
            info = trader.get_account_info()
            if info:
                print(f'\nConnected! Account Info:')
                print(f'  Cash: ${info["cash"]:.2f}')
                print(f'  Buying Power: ${info["buying_power"]:.2f}')
                print(f'  Portfolio: ${info["portfolio_value"]:.2f}')

                run = input('\nStart monitoring for signals? (yes/no): ').strip()
                if run.lower() == 'yes':
                    trader.run_live(check_interval=60)
            else:
                print('Failed to get account info')

            trader.disconnect()
        else:
            print('Connection failed. Make sure IB Gateway/TWS is running.')

    except ImportError:
        print('Error: ib-insync not installed. Run: pip install -r requirements.txt')
    except Exception as e:
        print(f'Error: {e}')


def main():
    while True:
        print_menu()
        choice = input('Enter choice (1-4): ').strip()

        if choice == '1':
            run_backtester()
        elif choice == '2':
            run_demo_trader()
        elif choice == '3':
            run_live_trader()
        elif choice == '4':
            print('Exiting...')
            sys.exit(0)
        else:
            print('Invalid choice. Please try again.')


if __name__ == '__main__':
    main()
