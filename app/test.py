import sys
import os

# Add the project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
import MetaTrader5 as mt5
from app.broker.broker import Broker



from app.market_data.data_handler import DataHandler

d = DataHandler()
broker = Broker()

if not mt5.initialize():
    print("initialize() failed, error code =", mt5.last_error())

broker.close_all_positions(d.get_current_price())

print("")