"""This module is in charge of loading the configuration from the config.ini file and instanciate the CONFIG object.
to access a config value, import CONFIG from here and use CONFIG.<config_name>"""
import configparser


class Config:
    def __init__(self):
        config = configparser.ConfigParser()
        config.read(r'config.ini')
        print(config)

        #Software configuration
        self.LOG_FILE = "logs/app.log"


        #Strategy configuration
        self.SYMBOL = config["USER"]["trade_symbol"]
        self.STRATEGY = config["USER"]["strategy_name"]
        #TODO choose time frame
        #self.TIME_FRAME = mt5.TIMEFRAME_M1

CONFIG = Config()