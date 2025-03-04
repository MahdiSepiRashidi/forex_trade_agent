"""The strategy interface, to be completed during the development process. any concrete strategy will inherit from BaseStrategy"""
from abc import ABC, abstractmethod

class BaseStrategy(ABC):
    @abstractmethod
    def execute(self, market_symbol):
        pass