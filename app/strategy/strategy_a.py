import time
from datetime import datetime, timedelta

import MetaTrader5 as mt5

from app.strategy.base_strategy import BaseStrategy
from app.common.logger import LOGGER
from app.market_data.data_handler import DataHandler
from app.market_predictor.predictor import Predictor
from app.broker.broker import Broker
from app.common.config import CONFIG


class StrategyA(BaseStrategy):
    def __init__(self):
        self.market_symbol = CONFIG.SYMBOL
        self.data_handler = DataHandler()
        self.predictor = Predictor()
        self.broker = Broker()

    def execute(self):
        """Main trading loop. this version is hourly"""
        LOGGER.info("Strategy A in progress, this strategy trades hourly...")

        while True:
            self.current_open_price = self.data_handler.get_current_open_price(symbol=self.market_symbol,
                                                                               timeframe=mt5.TIMEFRAME_H1)
            LOGGER.info(f"Current open price of the candle: {self.current_open_price}")
            self.historical_rates = self.data_handler.get_historical_rates_strategyA(symbol=self.market_symbol, 
                                                                                     timeframe=mt5.TIMEFRAME_H1, 
                                                                                     start_position=0, 
                                                                                     count_back=10)
            self.close_prediction_price = self.predictor.predict(self.historical_rates)
            LOGGER.info(f"predicted close price of the next candle: {self.close_prediction_price}")
            self.action = self.__decide_action(current_open_price=self.current_open_price, 
                                             close_prediction_price=self.close_prediction_price)
            LOGGER.info(f"strategy decided to {self.action}")
            self.__act(self.action)

            self.__wait_for_next_hour()

    def __wait_for_next_hour(self):
        """Wait until just after the start of the next hourly candle."""
        now = datetime.now()
        # Calculate next full hour plus a few seconds buffer to ensure the candle has formed.
        next_hour = (now + timedelta(hours=1)).replace(minute=0,
                                                       second=5, microsecond=0)
        sleep_seconds = (next_hour - now).total_seconds()
        LOGGER.info(
            f"Waiting for {sleep_seconds:.2f} seconds until the next hourly candle...")
        time.sleep(sleep_seconds)

    def __decide_action(self, current_open_price, close_prediction_price):
        if current_open_price < close_prediction_price:
            return "BUY"
        else:
            return "SELL"
        
    def __act(self, action):
        if action == "BUY":
            self.current_price = self.data_handler.get_current_price()
            self.broker.buy_meta_trader(
                volume=0.1, price=self.current_price, sl=0.0, tp=0.0)
        
        elif self.action == "SELL":
            # close all positions
            self.broker.close_all_positions(self.current_price)
    
