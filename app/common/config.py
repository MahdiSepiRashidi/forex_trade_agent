class Config:
    def __init__(self):
        #Software configuration
        self.LOG_FILE = "logs/app.log"


        #Strategy configuration
        self.SYMBOL = "EURUSD"
        self.STRATEGY = "A"
        #TODO choose time frame
        #self.TIME_FRAME = mt5.TIMEFRAME_M1

CONFIG = Config()