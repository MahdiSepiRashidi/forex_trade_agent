import time
from datetime import datetime, timedelta
from app.market_data.data_handler import DataHandler
#from app.services.predictor import Predictor
#from app.services.decision_maker import DecisionMaker
#from app.services.broker import Broker
from app.common.logger import LOGGER

class Orchestrator:
    def __init__(self):
        self.data_handler = DataHandler()
        # self.predictor = Predictor()
        # self.decision_maker = DecisionMaker()
        # self.broker = Broker()
        pass
    
    def orchestrate(self):
        """Main trading loop. this version is hourly"""

        while True:
            data = self.data_handler.get_data()


            # Wait until the start of the next hourly candle.
            self.__wait_for_next_hour()
            
            
 

    def __wait_for_next_hour(self):
        """Wait until just after the start of the next hourly candle."""
        now = datetime.now()
        # Calculate next full hour plus a few seconds buffer to ensure the candle has formed.
        next_hour = (now + timedelta(hours=1)).replace(minute=0, second=5, microsecond=0)
        sleep_seconds = (next_hour - now).total_seconds()
        LOGGER.info(f"Waiting for {sleep_seconds:.2f} seconds until the next hourly candle...")
        time.sleep(sleep_seconds)
    



