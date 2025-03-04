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
        """Main trading loop of strategy 1. this version is hourly."""
        LOGGER.info("Strategy A in progress, this strategy trades hourly...")

        while True:
            #main loop starts, it will run until the program is closed, and after each iteration it will wait for the next hourly candle to create.

            # Get the current open price of the current hourly candle
            self.current_open_price = self.data_handler.get_current_open_price(symbol=self.market_symbol,
                                                                               timeframe=mt5.TIMEFRAME_H1)
            LOGGER.info(f"Current open price of the candle: {self.current_open_price}")

            #export the last 10 candles Open, High, Low, Close price for the predictor module
            self.historical_rates = self.data_handler.get_historical_rates_strategyA(symbol=self.market_symbol, 
                                                                                     timeframe=mt5.TIMEFRAME_H1, 
                                                                                     start_position=0, 
                                                                                     count_back=10)
            
            #using historical data exported to predict the close price of the current open candle
            self.close_prediction_price = self.predictor.predict(self.historical_rates)
            LOGGER.info(f"predicted close price of the next candle: {self.close_prediction_price}")

            #decide whether to buy or sell.
            self.action = self.__decide_action(current_open_price=self.current_open_price, 
                                             close_prediction_price=self.close_prediction_price)
            LOGGER.info(f"strategy decided to {self.action}")

            #if it decides to buy, buys 10% of the assets available in meta trader. otherwise sells all oppened positions
            self.__act(self.action)

            #waits till next hour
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
        """decide whether to buy or sell., 
        if current open price of the candle is higher than the predicted close price, it will decide to buy 10% of the assets. 
        otherwise it will decide to sell all openned positions"""
        if current_open_price < close_prediction_price:
            return "BUY"
        else:
            return "SELL"
        
    def __act(self, action):
        """if action is to buy, it will buy 10% of the assets. 
        if action is to sell, it will sell all openned positions"""
        if action == "BUY":
            self.current_price = self.data_handler.get_current_price()
            self.broker.buy_meta_trader(
                volume=0.1, price=self.current_price, sl=0.0, tp=0.0)
        
        elif self.action == "SELL":
            # close all positions
            self.broker.close_all_positions(self.current_price)
    
