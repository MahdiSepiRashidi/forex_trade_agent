"""this module contains any utility function that is commonly used across all modules of project"""
import MetaTrader5 as mt5

from app.common.logger import LOGGER

def initiate_MetaTrader5():
    """initializes the MetaTrader5 application and returns the last error code if any."""
    if not mt5.initialize():
        print("initialize() failed, error code =", mt5.last_error())
        LOGGER.error("failed to run MetaTrader5 application, error code =", mt5.last_error())
        return mt5.last_error()
    
    LOGGER.info(f"MetaTrader 5 initiated successfully!")