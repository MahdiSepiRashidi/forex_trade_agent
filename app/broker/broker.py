import MetaTrader5 as mt5
from app.common.config import CONFIG
from app.common.logger import LOGGER
class Broker:
    def __init__(self):
        pass

    def buy_meta_trader(self, price, volume, sl, tp):

        return self.__send_order_meta_trader(symbol=CONFIG.SYMBOL, volume=volume, 
                                             order_type=mt5.ORDER_TYPE_BUY, price=price, 
                                             sl=sl, tp=tp)
    def sell_meta_trader(self, price, volume, sl, tp, ticket):

        return self.__send_order_meta_trader(symbol=CONFIG.SYMBOL, volume=volume, 
                                             order_type=mt5.ORDER_TYPE_SELL, price=price, 
                                             sl=sl, tp=tp, ticket=ticket)
    def close_all_positions(self, current_price):
        positions = mt5.positions_get(symbol=CONFIG.SYMBOL)
        if not positions:
            LOGGER.info(f"No open {CONFIG.SYMBOL} positions to close")
            return

        for position in positions:
            symbol = position.symbol
            ticket = position.ticket
            volume = position.volume
            order_type = mt5.ORDER_TYPE_BUY if position.type == mt5.POSITION_TYPE_SELL else mt5.ORDER_TYPE_SELL

            response = self.__send_order_meta_trader(symbol=symbol, volume=volume,
                                                    order_type=order_type,
                                                    price=current_price, sl=0.0, tp=0.0,
                                                    ticket=ticket)

            LOGGER.info(f"position closed {response}")

        
    def __send_order_meta_trader(self, symbol, volume, order_type, price, sl, tp,ticket = None):
        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": symbol,
            "volume": volume,
            "type": order_type,
            "price": price,
            #"position": ticket,
            "sl": sl,
            "tp": tp,
            "deviation": 20,
            "magic": 234000,         # your unique identifier
            "comment": "Python automated trade",
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_IOC,
        }
        if ticket is not None:
            request["position"] = ticket
        
        result = mt5.order_send(request)
        LOGGER.info(f"order stablished {result}")
        return result
