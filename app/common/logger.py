"""The entity helping us to log messages during the process in a log file. the logs are in logs/app.log folder
to use it import LOGGER object from here"""
import logging
from app.common.config import CONFIG

from app.common.singleton import Singleton


class Logger(metaclass=Singleton):
    """The entity helping us to log messages during the process in a log file."""
    def __init__(self, log_file_path=CONFIG.LOG_FILE) -> None:
        CONFIG.LOG_DIR.mkdir(parents=True, exist_ok=True)
        logging.basicConfig(level=logging.INFO,
                            format='%(asctime)s - %(levelname)s - %(name)s - %(message)s',
                            filename=log_file_path)
        self.__logger = logging.getLogger(__name__)
        self.__logger.info("logger loaded successfully!")

    def get(self):
        return self.__logger


LOGGER = Logger().get()