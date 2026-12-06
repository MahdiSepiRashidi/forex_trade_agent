"""This module is in charge of loading the configuration from the config.ini file and instanciate the CONFIG object.
to access a config value, import CONFIG from here and use CONFIG.<config_name>"""
import configparser
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[2]


class Config:
    def __init__(self):
        config = configparser.ConfigParser()
        config.read(BASE_DIR / "config.ini")

        #Software configuration
        self.LOG_DIR = BASE_DIR / "logs"
        self.LOG_FILE = self.LOG_DIR / "app.log"
        self.MODEL_PATH = BASE_DIR / "app" / "static" / "trained_model_prototype.h5"
        self.DATASET_PATH = (BASE_DIR / "Prototypes" /
                             "EURUSD_Candlestick_1_Hour_BID_01.01.2019-22.02.2025.csv")

        #Strategy configuration
        self.SYMBOL = config["USER"]["trade_symbol"]
        self.STRATEGY = config["USER"]["strategy_name"]
        #TODO choose time frame
        #self.TIME_FRAME = mt5.TIMEFRAME_M1

CONFIG = Config()