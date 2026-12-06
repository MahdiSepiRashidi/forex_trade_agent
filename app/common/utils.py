"""this module contains any utility function that is commonly used across all modules of project"""
import MetaTrader5 as mt5

from app.common.logger import LOGGER

def initiate_MetaTrader5():
    """initializes the MetaTrader5 application and raises if it fails."""
    if not mt5.initialize():
        error = mt5.last_error()
        print("initialize() failed, error code =", error)
        LOGGER.error(f"failed to run MetaTrader5 application, error code = {error}")
        raise RuntimeError(f"Failed to initialize MetaTrader5: {error}")

    LOGGER.info("MetaTrader 5 initiated successfully!")
