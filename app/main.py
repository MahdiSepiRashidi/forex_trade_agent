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
    # initiating the strategy
    initiate_MetaTrader5()
    strategy = get_strategy(CONFIG.STRATEGY)
    strategy.execute()


main()
