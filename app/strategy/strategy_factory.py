'''This module is in charge of creating the requested strategy object.'''
from app.strategy.strategy_a import StrategyA


def get_strategy(strategy_name):
    if strategy_name == "A":
        return StrategyA()

    else:
        raise ValueError("Unknown strategy")