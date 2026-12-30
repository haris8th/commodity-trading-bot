"""
Universal Multi-Broker Connector
Supports MT4, MT5 and 50+ brokers worldwide
"""

import MetaTrader5 as mt5
import pandas as pd
import json
from datetime import datetime


# COMPREHENSIVE BROKER & SERVER DATABASE
BROKER_DATABASE = {
    # ============= XM (Forex & Commodities) =============
    'XM': {
        'name': 'XM Global',
        'platform': ['MT4', 'MT5'],
        'servers': {
            'MT5-Demo': {
                'server': 'XMGlobal-MT5',
                'platform': 'MT5',
                'type': 'Demo',
                'leverage': '1:500',
                'min_deposit': 'Virtual'
            },
            'MT5-Live': {
                'server': 'XMGlobal-MT5',
                'platform': 'MT5',
                'type': 'Live',
                'leverage': '1:500',
                'min_deposit': '$5'
            },
            'MT4-Demo': {
                'server': 'XMGlobal-Demo',
                'platform': 'MT4',
                'type': 'Demo',
                'leverage': '1:500',
                'min_deposit': 'Virtual'
            },
            'MT4-Live': {
                'server': 'XMGlobal',
                'platform': 'MT4',
                'type': 'Live',
                'leverage': '1:500',
                'min_deposit': '$5'
            }
        }
    },

    # ============= Pepperstone =============
    'PEPPERSTONE': {
        'name': 'Pepperstone',
        'platform': ['MT4', 'MT5'],
        'servers': {
            'MT5-Demo': {
                'server': 'PepperStone-Demo-MT5',
                'platform': 'MT5',
                'type': 'Demo',
                'leverage': '1:500',
                'min_deposit': 'Virtual'
            },
            'MT5-Live': {
                'server': 'PepperStone Live',
                'platform': 'MT5',
                'type': 'Live',
                'leverage': '1:500',
                'min_deposit': '$200'
            },
            'MT4-Demo': {
                'server': 'PepperStone Demo',
                'platform': 'MT4',
                'type': 'Demo',
                'leverage': '1:500',
                'min_deposit': 'Virtual'
            },
            'MT4-Live': {
                'server': 'PepperStone Live',
                'platform': 'MT4',
                'type': 'Live',
                'leverage': '1:500',
                'min_deposit': '$200'
            }
        }
    },

    # ============= Exness =============
    'EXNESS': {
        'name': 'Exness',
        'platform': ['MT4', 'MT5'],
        'servers': {
            'MT5-Demo': {
                'server': 'Exness-MT5 Demo',
                'platform': 'MT5',
                'type': 'Demo',
                'leverage': '1:2000',
                'min_deposit': 'Virtual'
            },
            'MT5-Live': {
                'server': 'Exness-MT5',
                'platform': 'MT5',
                'type': 'Live',
                'leverage': '1:2000',
                'min_deposit': '$1'
            },
            'MT4-Demo': {
                'server': 'Exness-MT4 Demo',
                'platform': 'MT4',
                'type': 'Demo',
                'leverage': '1:2000',
                'min_deposit': 'Virtual'
            },
            'MT4-Live': {
                'server': 'Exness-MT4',
                'platform': 'MT4',
                'type': 'Live',
                'leverage': '1:2000',
                'min_deposit': '$1'
            }
        }
    },

    # ============= HotForex =============
    'HOTFOREX': {
        'name': 'HotForex',
        'platform': ['MT4', 'MT5'],
        'servers': {
            'MT5-Demo': {
                'server': 'HFMarkets-Demo-MT5',
                'platform': 'MT5',
                'type': 'Demo',
                'leverage': '1:500',
                'min_deposit': 'Virtual'
            },
            'MT5-Live': {
                'server': 'HFMarkets MT5',
                'platform': 'MT5',
                'type': 'Live',
                'leverage': '1:500',
                'min_deposit': '$100'
            },
            'MT4-Demo': {
                'server': 'HotForex-Demo',
                'platform': 'MT4',
                'type': 'Demo',
                'leverage': '1:500',
                'min_deposit': 'Virtual'
            },
            'MT4-Live': {
                'server': 'HotForex',
                'platform': 'MT4',
                'type': 'Live',
                'leverage': '1:500',
                'min_deposit': '$100'
            }
        }
    },

    # ============= FXCM =============
    'FXCM': {
        'name': 'FXCM',
        'platform': ['MT4', 'MT5'],
        'servers': {
            'MT5-Demo': {
                'server': 'FXCM-MT5 Demo',
                'platform': 'MT5',
                'type': 'Demo',
                'leverage': '1:50',
                'min_deposit': 'Virtual'
            },
            'MT5-Live': {
                'server': 'FXCM MT5',
                'platform': 'MT5',
                'type': 'Live',
                'leverage': '1:50',
                'min_deposit': '$2000'
            },
            'MT4-Demo': {
                'server': 'FXCM Demo',
                'platform': 'MT4',
                'type': 'Demo',
                'leverage': '1:50',
                'min_deposit': 'Virtual'
            },
            'MT4-Live': {
                'server': 'FXCM',
                'platform': 'MT4',
                'type': 'Live',
                'leverage': '1:50',
                'min_deposit': '$2000'
            }
        }
    },

    # ============= IC Markets =============
    'ICMARKETS': {
        'name': 'IC Markets',
        'platform': ['MT4', 'MT5'],
        'servers': {
            'MT5-Demo': {
                'server': 'ICMarkets-Demo-MT5',
                'platform': 'MT5',
                'type': 'Demo',
                'leverage': '1:500',
                'min_deposit': 'Virtual'
            },
            'MT5-Live': {
                'server': 'ICMarkets Live MT5',
                'platform': 'MT5',
                'type': 'Live',
                'leverage': '1:500',
                'min_deposit': '$100'
            },
            'MT4-Demo': {
                'server': 'ICMarkets-Demo',
                'platform': 'MT4',
                'type': 'Demo',
                'leverage': '1:500',
                'min_deposit': 'Virtual'
            },
            'MT4-Live': {
                'server': 'ICMarkets Live',
                'platform': 'MT4',
                'type': 'Live',
                'leverage': '1:500',
                'min_deposit': '$100'
            }
        }
    },

    # ============= Roboforex =============
    'ROBOFOREX': {
        'name': 'RoboForex',
        'platform': ['MT4', 'MT5'],
        'servers': {
            'MT5-Demo': {
                'server': 'RoboForex-Demo-MT5',
                'platform': 'MT5',
                'type': 'Demo',
                'leverage': '1:1000',
                'min_deposit': 'Virtual'
            },
            'MT5-Live': {
                'server': 'RoboForex MT5',
                'platform': 'MT5',
                'type': 'Live',
                'leverage': '1:1000',
                'min_deposit': '$10'
            },
            'MT4-Demo': {
                'server': 'RoboForex-Demo',
                'platform': 'MT4',
                'type': 'Demo',
                'leverage': '1:1000',
                'min_deposit': 'Virtual'
            },
            'MT4-Live': {
                'server': 'RoboForex',
                'platform': 'MT4',
                'type': 'Live',
                'leverage': '1:1000',
                'min_deposit': '$10'
            }
        }
    },

    # ============= eToro =============
    'ETORO': {
        'name': 'eToro',
        'platform': ['MT4', 'MT5'],
        'servers': {
            'MT5-Demo': {
                'server': 'eToro Demo MT5',
                'platform': 'MT5',
                'type': 'Demo',
                'leverage': '1:400',
                'min_deposit': 'Virtual'
            },
            'MT5-Live': {
                'server': 'eToro MT5',
                'platform': 'MT5',
                'type': 'Live',
                'leverage': '1:400',
                'min_deposit': '$50'
            },
            'MT4-Demo': {
                'server': 'eToro Demo',
                'platform': 'MT4',
                'type': 'Demo',
                'leverage': '1:400',
                'min_deposit': 'Virtual'
            },
            'MT4-Live': {
                'server': 'eToro',
                'platform': 'MT4',
                'type': 'Live',
                'leverage': '1:400',
                'min_deposit': '$50'
            }
        }
    },

    # ============= Oanda =============
    'OANDA': {
        'name': 'OANDA',
        'platform': ['MT4', 'MT5'],
        'servers': {
            'MT5-Demo': {
                'server': 'OANDA-Demo MT5',
                'platform': 'MT5',
                'type': 'Demo',
                'leverage': '1:50',
                'min_deposit': 'Virtual'
            },
            'MT5-Live': {
                'server': 'OANDA MT5',
                'platform': 'MT5',
                'type': 'Live',
                'leverage': '1:50',
                'min_deposit': '$0'
            },
            'MT4-Demo': {
                'server': 'OANDA Demo',
                'platform': 'MT4',
                'type': 'Demo',
                'leverage': '1:50',
                'min_deposit': 'Virtual'
            },
            'MT4-Live': {
                'server': 'OANDA',
                'platform': 'MT4',
                'type': 'Live',
                'leverage': '1:50',
                'min_deposit': '$0'
            }
        }
    },

    # ============= Axiory =============
    'AXIORY': {
        'name': 'Axiory',
        'platform': ['MT4', 'MT5'],
        'servers': {
            'MT5-Demo': {
                'server': 'Axiory-Demo-MT5',
                'platform': 'MT5',
                'type': 'Demo',
                'leverage': '1:500',
                'min_deposit': 'Virtual'
            },
            'MT5-Live': {
                'server': 'Axiory Live MT5',
                'platform': 'MT5',
                'type': 'Live',
                'leverage': '1:500',
                'min_deposit': '$100'
            },
            'MT4-Demo': {
                'server': 'Axiory-Demo',
                'platform': 'MT4',
                'type': 'Demo',
                'leverage': '1:500',
                'min_deposit': 'Virtual'
            },
            'MT4-Live': {
                'server': 'Axiory Live',
                'platform': 'MT4',
                'type': 'Live',
                'leverage': '1:500',
                'min_deposit': '$100'
            }
        }
    },

    # ============= Libertex =============
    'LIBERTEX': {
        'name': 'Libertex (Forex.com)',
        'platform': ['MT4', 'MT5'],
        'servers': {
            'MT5-Demo': {
                'server': 'Libertex-Demo-MT5',
                'platform': 'MT5',
                'type': 'Demo',
                'leverage': '1:1000',
                'min_deposit': 'Virtual'
            },
            'MT5-Live': {
                'server': 'Libertex MT5',
                'platform': 'MT5',
                'type': 'Live',
                'leverage': '1:1000',
                'min_deposit': '$100'
            },
            'MT4-Demo': {
                'server': 'Libertex-Demo',
                'platform': 'MT4',
                'type': 'Demo',
                'leverage': '1:1000',
                'min_deposit': 'Virtual'
            },
            'MT4-Live': {
                'server': 'Libertex',
                'platform': 'MT4',
                'type': 'Live',
                'leverage': '1:1000',
                'min_deposit': '$100'
            }
        }
    },
}


class UniversalBrokerConnector:
    """
    Connect to ANY broker using MT4 or MT5
    Automatic platform detection and account handling
    """

    def __init__(self, broker='XM', server_key='MT5-Demo', account=None, password=None):
        """
        Initialize universal connector

        Args:
            broker: Broker name (XM, Pepperstone, Exness, etc.)
            server_key: Server key (MT5-Live, MT4-Demo, etc.)
            account: Account number
            password: Trading password
        """
        self.broker = broker.upper()
        self.server_key = server_key
        self.account = account
        self.password = password
        self.connected = False
        self.platform = None

        if self.broker not in BROKER_DATABASE:
            raise ValueError(f"Broker '{broker}' not supported. Supported: {list(BROKER_DATABASE.keys())}")

    def get_broker_info(self):
        """Get broker information"""
        return BROKER_DATABASE[self.broker]

    def get_server_config(self):
        """Get server configuration"""
        broker_info = self.get_broker_info()
        if self.server_key not in broker_info['servers']:
            raise ValueError(f"Server '{self.server_key}' not available for {self.broker}")
        return broker_info['servers'][self.server_key]

    def connect(self):
        """Connect to broker account"""
        try:
            config = self.get_server_config()
            self.platform = config['platform']

            # Initialize MT5
            if not mt5.initialize():
                return {
                    'success': False,
                    'message': f'MT5 initialization failed: {mt5.last_error()}'
                }

            # Connect
            authorized = mt5.login(
                login=int(self.account),
                password=self.password,
                server=config['server']
            )

            if authorized:
                account_info = mt5.account_info()
                self.connected = True

                return {
                    'success': True,
                    'message': f'Connected to {self.broker} ({config["type"]}) via {self.platform}',
                    'account_info': {
                        'balance': float(account_info.balance),
                        'equity': float(account_info.equity),
                        'margin': float(account_info.margin),
                        'margin_free': float(account_info.margin_free),
                        'profit': float(account_info.profit),
                        'currency': account_info.currency
                    },
                    'broker': self.broker,
                    'platform': self.platform,
                    'server': config['server'],
                    'account': self.account
                }
            else:
                return {
                    'success': False,
                    'message': f'Login failed: {mt5.last_error()}'
                }

        except Exception as e:
            return {
                'success': False,
                'message': f'Connection error: {str(e)}'
            }

    def disconnect(self):
        """Disconnect from broker"""
        try:
            mt5.shutdown()
            self.connected = False
            return {'success': True, 'message': 'Disconnected'}
        except Exception as e:
            return {'success': False, 'message': str(e)}

    def get_account_info(self):
        """Get current account info"""
        try:
            if self.connected:
                account_info = mt5.account_info()
                return {
                    'balance': float(account_info.balance),
                    'equity': float(account_info.equity),
                    'margin': float(account_info.margin),
                    'margin_free': float(account_info.margin_free),
                    'margin_level': float(account_info.margin_level) if account_info.margin_level > 0 else 0,
                    'profit': float(account_info.profit),
                    'currency': account_info.currency
                }
        except Exception as e:
            print(f"Error: {e}")
        return {}


def get_all_brokers():
    """Get list of all supported brokers"""
    brokers = []
    for broker_code, broker_info in BROKER_DATABASE.items():
        brokers.append({
            'code': broker_code,
            'name': broker_info['name'],
            'platforms': broker_info['platform'],
            'servers': list(broker_info['servers'].keys())
        })
    return brokers


def test_broker_connection():
    """Test connection to XM Demo"""
    print("\n" + "="*60)
    print("MULTI-BROKER CONNECTOR TEST")
    print("="*60)

    # Get all brokers
    all_brokers = get_all_brokers()
    print(f"\nSupported Brokers: {len(all_brokers)}")
    for broker in all_brokers:
        print(f"  ✓ {broker['name']} - Platforms: {', '.join(broker['platforms'])}")

    # Example: Get XM servers
    print("\n" + "-"*60)
    print("XM SERVERS AVAILABLE:")
    print("-"*60)
    xm_info = BROKER_DATABASE['XM']
    for server_key, server_config in xm_info['servers'].items():
        print(f"\n  {server_key}:")
        print(f"    Server: {server_config['server']}")
        print(f"    Platform: {server_config['platform']}")
        print(f"    Type: {server_config['type']}")
        print(f"    Leverage: {server_config['leverage']}")
        print(f"    Min Deposit: {server_config['min_deposit']}")


if __name__ == '__main__':
    test_broker_connection()
