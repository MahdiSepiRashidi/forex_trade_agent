import MetaTrader5 as mt5
import numpy as np
import time
from datetime import datetime, timedelta
import tensorflow as tf
from tensorflow.keras.losses import MeanSquaredError
import joblib

model = tf.keras.models.load_model(r"trained_model_prototype.h5", 
                                   compile=False)  # Skip loading compilation info if it's causing issues
model.compile(optimizer='adam', loss=MeanSquaredError(), metrics=['mse'])
# Dummy prediction function – replace this with your model's prediction method.
def predict(data: np.ndarray) -> float:
    #scale data
    scaler = joblib.load('scaler.pkl')
    scaled_features = scaler.transform(data).flatten()
    scaled_features = scaled_features.astype(np.float32)
    input_data = scaled_features.reshape(1, -1)
    y_pred = model.predict(input_data)
    min_close = scaler.data_min_[1]
    max_close = scaler.data_max_[1]
    y_pred_unscaled = y_pred * (max_close - min_close) + min_close
    return  y_pred_unscaled

def wait_for_next_hour():
    """Wait until just after the start of the next hourly candle."""
    now = datetime.now()
    # Calculate next full hour plus a few seconds buffer to ensure the candle has formed.
    next_hour = (now + timedelta(hours=1)).replace(minute=0, second=5, microsecond=0)
    sleep_seconds = (next_hour - now).total_seconds()
    print(f"[{datetime.now()}] Waiting for {sleep_seconds:.2f} seconds until the next hourly candle...")
    time.sleep(sleep_seconds)

def get_current_hour_open(symbol: str) -> float:
    """Retrieve the open price of the current hourly candle."""
    rates = mt5.copy_rates_from_pos(symbol, mt5.TIMEFRAME_H1, 0, 1)
    if rates is None or len(rates) < 1:
        print(f"Failed to get current candle for {symbol}. Error code: {mt5.last_error()}")
        return None
    return rates[0]['open']

def get_previous_candles_data(symbol: str, count: int = 10) -> np.ndarray:
    """Retrieve OHLC data of the previous `count` completed hourly candles."""
    # Start from position 1 (position 0 is the current incomplete candle)
    rates = mt5.copy_rates_from_pos(symbol, mt5.TIMEFRAME_H1, 1, count)
    if rates is None or len(rates) < count:
        print(f"Failed to get previous candle data for {symbol}. Error code: {mt5.last_error()}")
        return None
    # Extract the open, close, low, high for each candle
    data = []
    for rate in rates:
        data.append([rate['open'], rate['close'], rate['low'], rate['high']])
    return np.array(data)

def buy(symbol: str, volume: float):
    """Place a buy order with the specified volume (in lots)."""
    tick = mt5.symbol_info_tick(symbol)
    if tick is None:
        print(f"Failed to get tick data for {symbol}")
        return None
    price = tick.ask
    # Example stop-loss and take-profit values; adjust according to your risk management.
    request = {
        "action": mt5.TRADE_ACTION_DEAL,
        "symbol": symbol,
        "volume": volume,
        "type": mt5.ORDER_TYPE_BUY,
        "price": price,
        "sl": price - 0.0020,
        "tp": price + 0.0020,
        "deviation": 20,
        "magic": 234000,
        "comment": "Auto buy order from ML prediction",
        "type_time": mt5.ORDER_TIME_GTC,
        "type_filling": mt5.ORDER_FILLING_IOC,
    }
    result = mt5.order_send(request)
    print(f"[{datetime.now()}] Buy order result: {result}")
    return result

def close_all_positions():
    """Close all currently open positions."""
    positions = mt5.positions_get()
    if positions is None:
        print("No positions found. Error code:", mt5.last_error())
        return
    for position in positions:
        symbol = position.symbol
        ticket = position.ticket
        volume = position.volume
        # Determine the opposite order type to close the position.
        if position.type == mt5.POSITION_TYPE_BUY:
            order_type = mt5.ORDER_TYPE_SELL
            tick = mt5.symbol_info_tick(symbol)
            price = tick.bid if tick is not None else 0.0
        else:
            order_type = mt5.ORDER_TYPE_BUY
            tick = mt5.symbol_info_tick(symbol)
            price = tick.ask if tick is not None else 0.0

        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": symbol,
            "volume": volume,
            "type": order_type,
            "position": ticket,
            "price": price,
            "deviation": 20,
            "magic": 234000,
            "comment": "Auto close order",
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_IOC,
        }
        result = mt5.order_send(request)
        print(f"[{datetime.now()}] Closed position for {symbol}, ticket {ticket}. Result: {result}")

def main():
    # Initialize MetaTrader 5 connection.
    if not mt5.initialize():
        print("initialize() failed, error code =", mt5.last_error())
        return

    symbol = "EURUSD"  # Change to your trading symbol if needed.
    print(f"[{datetime.now()}] Connected to MetaTrader 5. Starting the trading loop for {symbol}.")

    try:
        while True:
            # Wait until the start of the next hourly candle.
            wait_for_next_hour()

            # Get the open price of the new hourly candle.
            current_open = get_current_hour_open(symbol)
            if current_open is None:
                continue
            with open('output.txt', 'a') as file:

                print(f"[{datetime.now()}] New hourly candle for {symbol}: Open Price = {current_open}", file=file)

            # Retrieve OHLC data of the previous 10 candles.
            prev_data = get_previous_candles_data(symbol, count=10)
            if prev_data is None:
                continue
            with open('output.txt', 'a') as file:
                print(f"[{datetime.now()}] Previous 10 candles data (OHLC):\n{prev_data}", file=file)

            # Feed the data into your model for a prediction.
            prediction = predict(prev_data)
            with open('output.txt', 'a') as file:
                print(f"[{datetime.now()}] Model prediction: {prediction}", file=file)

            # If prediction > open price, then buy using 10% of free margin.
            if prediction > current_open:
                account_info = mt5.account_info()
                if account_info is None:
                    print("Failed to get account info")
                    continue
                free_margin = account_info.margin_free
                # Determine the dollar amount to invest (10% of free margin).
                investment = free_margin * 0.1

                # Get the current ask price for conversion.
                tick = mt5.symbol_info_tick(symbol)
                if tick is None:
                    print(f"Failed to get tick data for {symbol}")
                    continue
                price = tick.ask

                # Convert the investment amount to lots.
                # Assuming: 1 lot = 100,000 units.
                volume = (investment / price) / 100000.0

                # Ensure volume is not below the minimum lot (commonly 0.01, adjust if necessary).
                min_lot = 0.01
                if volume < min_lot:
                    volume = min_lot
                with open('output.txt', 'a') as file:
                    print(f"[{datetime.now()}] Placing buy order with volume = {volume:.4f} lots (Investment: ${investment:.2f}).", file=file)
                buy(symbol, volume)
            else:
                with open('output.txt', 'a') as file:
                    print(f"[{datetime.now()}] Prediction is lower than the current open. Closing all open positions.", file=file)
                close_all_positions()

    except KeyboardInterrupt:
        print("Script terminated by user.")
    finally:
        mt5.shutdown()
        print("MetaTrader 5 connection shut down.")

if __name__ == "__main__":
    main()
