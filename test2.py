import MetaTrader5 as mt5
import numpy as np
import time
from datetime import datetime, timedelta
import tensorflow as tf
from tensorflow.keras.losses import MeanSquaredError
from sklearn.preprocessing import MinMaxScaler
import joblib

# Load the fitted scaler


model = tf.keras.models.load_model(r"trained_model_prototype.h5", 
                                   compile=False)  # Skip loading compilation info if it's causing issues
model.compile(optimizer='adam', loss=MeanSquaredError(), metrics=['mse'])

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

def main():
    # Initialize MetaTrader 5 connection.
    if not mt5.initialize():
        print("initialize() failed, error code =", mt5.last_error())
        return

    symbol = "EURUSD"  # Change to your trading symbol if needed.
    print(f"[{datetime.now()}] Connected to MetaTrader 5. Starting the trading loop for {symbol}.")

    # Retrieve OHLC data of the previous 10 candles.
    prev_data = get_previous_candles_data(symbol, count=10)
    if prev_data is None:
        return
    print(f"[{datetime.now()}] Previous 10 candles data (OHLC):\n{prev_data}")

    # Feed the data into your model for a prediction.
    prediction = predict(prev_data)
    print(f"[{datetime.now()}] Model prediction: {prediction}")

main()