# strategy_factory.py
from app.strategy.strategy_a import StrategyA


def get_strategy(strategy_name):
    if strategy_name == "A":
        return StrategyA()

    else:
        raise ValueError("Unknown strategy")