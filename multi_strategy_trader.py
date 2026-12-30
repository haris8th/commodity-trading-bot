"""
Multi-Strategy Trading Bot
Runs all 4 strategies simultaneously and executes trades based on consensus or individual signals
"""

import MetaTrader5 as mt5
import time
from datetime import datetime
from strategy_manager import StrategyManager
import json


class MultiStrategyTrader:
    def __init__(self, account_number, password, server):
        """Initialize the multi-strategy trader"""
        self.account_number = account_number
        self.password = password
        self.server = server
        self.strategy_manager = StrategyManager()
        self.mt5_connected = False
        self.trading_enabled = False
        self.total_trades = 0
        self.winning_trades = 0
        self.losing_trades = 0
        self.total_pnl = 0
        self.active_trades = {}

        print("=" * 70)
        print("MULTI-STRATEGY TRADING BOT")
        print("=" * 70)
        print(f"Account: {account_number}")
        print(f"Server: {server}")
        print(f"Strategies: 4 (RSI, MA, MACD, Bollinger Bands)")
        print("=" * 70)

    def connect_mt5(self):
        """Connect to MetaTrader5"""
        try:
            if not mt5.initialize():
                print("❌ Failed to initialize MT5")
                return False

            if not mt5.login(self.account_number, self.password, self.server):
                print(f"❌ Login failed: {mt5.last_error()}")
                return False

            self.mt5_connected = True
            account_info = mt5.account_info()

            print(f"\n✅ Connected to MT5")
            print(f"   Account: {account_info.name}")
            print(f"   Balance: ${account_info.balance:.2f}")
            print(f"   Equity: ${account_info.equity:.2f}")
            print(f"   Leverage: 1:{account_info.leverage}")
            print()

            return True
        except Exception as e:
            print(f"❌ Connection error: {e}")
            return False

    def disconnect_mt5(self):
        """Disconnect from MetaTrader5"""
        if self.mt5_connected:
            mt5.shutdown()
            self.mt5_connected = False
            print("✅ Disconnected from MT5")

    def get_ohlc_data(self, symbol='EURUSD', timeframe=mt5.TIMEFRAME_M15, bars=100):
        """Get OHLC data from MT5"""
        try:
            rates = mt5.copy_rates_from_pos(symbol, timeframe, 0, bars)
            if rates is None:
                print(f"❌ Failed to get OHLC data: {mt5.last_error()}")
                return None

            ohlc_data = []
            for rate in rates:
                ohlc_data.append({
                    'time': rate['time'],
                    'open': rate['open'],
                    'high': rate['high'],
                    'low': rate['low'],
                    'close': rate['close'],
                    'volume': rate['tick_volume'],
                })

            return ohlc_data
        except Exception as e:
            print(f"❌ Error getting OHLC data: {e}")
            return None

    def get_consensus_signal(self, signals):
        """Get consensus signal from all strategies"""
        buy_count = sum(1 for s in signals.values() if s.get('signal') == 1)
        sell_count = sum(1 for s in signals.values() if s.get('signal') == -1)
        hold_count = sum(1 for s in signals.values() if s.get('signal') == 0)

        # Need at least 2 out of 4 for consensus
        if buy_count >= 2 and buy_count > sell_count:
            return 1  # BUY consensus
        elif sell_count >= 2 and sell_count > buy_count:
            return -1  # SELL consensus
        else:
            return 0  # NO consensus

    def place_order(self, symbol, signal, entry_price, strategy_name):
        """Place a trade order"""
        try:
            strategy = self.strategy_manager.strategies[strategy_name]
            tp, sl = strategy.get_exit_levels(entry_price, signal)

            # Get lot size (0.1 lot as default)
            lot = 0.1

            # Create order
            if signal == 1:  # BUY
                order = {
                    'action': mt5.TRADE_ACTION_DEAL,
                    'symbol': symbol,
                    'volume': lot,
                    'type': mt5.ORDER_TYPE_BUY,
                    'price': entry_price,
                    'sl': sl,
                    'tp': tp,
                    'comment': f'Signal from {strategy_name}',
                    'type_filling': mt5.ORDER_FILLING_IOC,
                }
            else:  # SELL
                order = {
                    'action': mt5.TRADE_ACTION_DEAL,
                    'symbol': symbol,
                    'volume': lot,
                    'type': mt5.ORDER_TYPE_SELL,
                    'price': entry_price,
                    'sl': sl,
                    'tp': tp,
                    'comment': f'Signal from {strategy_name}',
                    'type_filling': mt5.ORDER_FILLING_IOC,
                }

            # Send order
            result = mt5.order_send(order)

            if result.retcode != mt5.TRADE_RETCODE_DONE:
                print(f"❌ Order failed: {result.comment}")
                return None

            return result.order
        except Exception as e:
            print(f"❌ Error placing order: {e}")
            return None

    def close_order(self, ticket):
        """Close an open order"""
        try:
            position = mt5.positions_get(ticket=ticket)
            if not position:
                return False

            pos = position[0]

            if pos.type == mt5.ORDER_TYPE_BUY:
                order_type = mt5.ORDER_TYPE_SELL
            else:
                order_type = mt5.ORDER_TYPE_BUY

            order = {
                'action': mt5.TRADE_ACTION_DEAL,
                'symbol': pos.symbol,
                'volume': pos.volume,
                'type': order_type,
                'position': ticket,
                'price': mt5.symbol_info_tick(pos.symbol).bid if order_type == mt5.ORDER_TYPE_SELL else mt5.symbol_info_tick(pos.symbol).ask,
                'type_filling': mt5.ORDER_FILLING_IOC,
            }

            result = mt5.order_send(order)
            return result.retcode == mt5.TRADE_RETCODE_DONE
        except Exception as e:
            print(f"❌ Error closing order: {e}")
            return False

    def run_trading_loop(self, symbol='EURUSD', interval=60, max_trades=10):
        """Main trading loop"""
        self.trading_enabled = True
        iteration = 0

        print(f"\n{'='*70}")
        print(f"STARTING TRADING LOOP")
        print(f"Symbol: {symbol}")
        print(f"Update Interval: {interval} seconds")
        print(f"Max Trades: {max_trades}")
        print(f"{'='*70}\n")

        while self.trading_enabled and self.total_trades < max_trades:
            iteration += 1
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            print(f"\n[{timestamp}] Iteration #{iteration}")
            print("-" * 70)

            # Get OHLC data
            ohlc_data = self.get_ohlc_data(symbol)
            if not ohlc_data:
                print("⚠️  Could not get OHLC data, skipping this iteration")
                time.sleep(interval)
                continue

            current_price = ohlc_data[-1]['close']
            print(f"Current Price ({symbol}): ${current_price:.5f}")

            # Get signals from all strategies
            signals = self.strategy_manager.get_all_signals(ohlc_data)

            print("\n📊 STRATEGY SIGNALS:")
            for strategy_name, signal_info in signals.items():
                signal_text = "🟢 BUY" if signal_info['signal'] == 1 else "🔴 SELL" if signal_info['signal'] == -1 else "⚪ HOLD"
                print(f"  {self.strategy_manager.strategies[strategy_name].name}: {signal_text}")

            # Get consensus
            consensus = self.get_consensus_signal(signals)
            consensus_text = "🟢 BUY CONSENSUS" if consensus == 1 else "🔴 SELL CONSENSUS" if consensus == -1 else "⚪ NO CONSENSUS"
            print(f"\n🎯 CONSENSUS: {consensus_text}")

            # Place trade if consensus
            if consensus != 0 and self.total_trades < max_trades:
                side_text = "BUY" if consensus == 1 else "SELL"
                print(f"\n💹 PLACING {side_text} ORDER...")

                # Place order using the best strategy
                best_strategy = self.strategy_manager.get_winning_strategy()
                strategy_key = None
                for key, strat in self.strategy_manager.strategies.items():
                    if strat.name == best_strategy['full_name']:
                        strategy_key = key
                        break

                if not strategy_key:
                    strategy_key = list(signals.keys())[0]

                ticket = self.place_order(symbol, consensus, current_price, strategy_key)

                if ticket:
                    print(f"✅ Order placed: Ticket #{ticket}")
                    self.active_trades[ticket] = {
                        'entry_price': current_price,
                        'strategy': strategy_key,
                        'side': consensus,
                        'entry_time': datetime.now(),
                    }
                    self.total_trades += 1
                else:
                    print(f"❌ Order failed")

            # Check open positions
            if self.active_trades:
                print(f"\n📍 OPEN POSITIONS: {len(self.active_trades)}")
                positions = mt5.positions_get()

                if positions:
                    for pos in positions:
                        if pos.ticket in self.active_trades:
                            pnl = pos.profit
                            pnl_color = "🟢" if pnl >= 0 else "🔴"
                            print(f"  {pnl_color} Ticket #{pos.ticket}: {pos.symbol} P&L: ${pnl:.2f}")

            # Show statistics
            print(f"\n📈 SESSION STATS:")
            print(f"  Total Trades: {self.total_trades}")
            print(f"  Winning: {self.winning_trades}")
            print(f"  Losing: {self.losing_trades}")
            print(f"  Session P&L: ${self.total_pnl:.2f}")

            # Show strategy performance
            print(f"\n🏆 STRATEGY RANKINGS:")
            rankings = self.strategy_manager.compare_strategies()
            for i, rank in enumerate(rankings[:3], 1):
                medal = "🥇" if i == 1 else "🥈" if i == 2 else "🥉"
                print(f"  {medal} {rank['name']}: {rank['win_rate']}% win rate, Score: {rank['score']}")

            # Wait before next iteration
            print(f"\n⏳ Waiting {interval} seconds for next update...")
            time.sleep(interval)

        print("\n" + "=" * 70)
        print("TRADING LOOP ENDED")
        print("=" * 70)
        self.trading_enabled = False

    def get_account_info(self):
        """Get account information"""
        if not self.mt5_connected:
            return None

        try:
            account_info = mt5.account_info()
            if account_info:
                return {
                    'balance': account_info.balance,
                    'equity': account_info.equity,
                    'margin': account_info.margin,
                    'margin_free': account_info.margin_free,
                    'margin_level': account_info.margin_level,
                }
            return None
        except Exception as e:
            print(f"Error getting account info: {e}")
            return None


# Example usage
if __name__ == "__main__":
    # Initialize trader
    trader = MultiStrategyTrader(
        account_number=337519983,
        password="Harisahmad123@",
        server="XMGlobal-MT5 9"
    )

    # Connect to MT5
    if trader.connect_mt5():
        try:
            # Run trading loop
            trader.run_trading_loop(symbol='EURUSD', interval=60, max_trades=10)
        except KeyboardInterrupt:
            print("\n\n⏹️  Trading stopped by user")
        finally:
            # Disconnect
            trader.disconnect_mt5()
    else:
        print("❌ Failed to connect to MT5")
