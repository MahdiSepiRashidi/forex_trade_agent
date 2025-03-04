"""This module is in charge of getting market data from MetaTrader5"""
from app.common.config import CONFIG
import MetaTrader5 as mt5
import numpy as np
from app.common.logger import LOGGER



class DataHandler:
    def __init__(self):
        pass
    def get_recent_rates(self, timeframe, symbol=CONFIG.SYMBOL, start_position=0, count_back = 1) -> np.ndarray:
        """Retrieves the recent rates for the specified symbol and timeframe.
                Args: 
                    symbol (str): The symbol to retrieve rates for.
                    timeframe (str): The timeframe to retrieve rates for. 
                    The format is the one MetaTrader5 uses. so import them from .venv\Lib\site-packages\MetaTrader5\__init__.py
                    start_position (int): The position to start retrieving rates from.
                    count_back (int): The number of rates to retrieve.
                Returns:
                    list: A list of rates data (time, open, high, low, close) for the specified symbol and timeframe.
                """
        rates = mt5.copy_rates_from_pos(symbol, timeframe, start_position, count_back)
        if rates is None or len(rates) < 1:
            LOGGER.error(f"Failed to get current candle for {symbol}. Error code: {mt5.last_error()}")
            return mt5.last_error()




        # Convert the rates data to a numpy array
        if rates.ndim == 1 and len(rates) > 0 :
            rates = np.array([list(row) for row in rates])
  
        #convert the order to (time, open, close, low, high)
        rates[:, [2, 4]] = rates[:, [4, 2]]

        #extract the first 5 columns(time, open, close, low, high)
        rates = rates[:,:5]
        return rates

    
    def get_current_open_price(self, symbol=CONFIG.SYMBOL, timeframe=mt5.TIMEFRAME_H1) -> float:
        """Retrieves the current open price for the specified symbol and timeframe"""
        rates = self.get_recent_rates(timeframe=timeframe, symbol=symbol, start_position=0, count_back=1)
        return rates[0][4]
    
    def get_historical_rates_strategyA(self, symbol=CONFIG.SYMBOL, timeframe=mt5.TIMEFRAME_H1, start_position=0, count_back=10) -> np.ndarray:
        """Retrieves the historical rates for the specified symbol and timeframe compatible with the strategyA"""
        rates = self.get_recent_rates(timeframe=timeframe, symbol=symbol, start_position=start_position, count_back=count_back)

        #removing the time column which is the first column
        rates =rates[:, 1:]
        return rates
    
    def get_current_price(self, symbol=CONFIG.SYMBOL):
        """retrieves the tick price (real time price) for the specified symbol"""
        return mt5.symbol_info_tick(symbol).ask
    
    def openned_positions(self, symbol=CONFIG.SYMBOL):
        """Retrieves the openned positions for the specified symbol in the moment"""
        return mt5.positions_get()

