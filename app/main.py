import sys
import os
# Add the project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.common.utils import initiate_MetaTrader5
from app.common.config import CONFIG
from app.common.logger import LOGGER
from app.strategy.strategy_factory import get_strategy


def main():
    LOGGER.info("Robot started")
    print("Starting Up the Robot...")
    # initiating the strategy
    initiate_MetaTrader5()

    #CONFIG.STRATEGY is the name of the strategy user choosed in config.ini file
    strategy = get_strategy(CONFIG.STRATEGY)
    strategy.execute()


if __name__ == "__main__":
    main()
