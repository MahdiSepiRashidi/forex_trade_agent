"""module to predict the market data"""
import tensorflow as tf
from tensorflow.keras.losses import MeanSquaredError
import pandas as pd
from sklearn.preprocessing import MinMaxScaler
import numpy as np



class Predictor:
    def __init__(self):
        #Loading the prediction model
        self.model = tf.keras.models.load_model(r"app\static\trained_model_prototype.h5", 
                                   compile=False)  # Skip loading compilation info if it's causing issues
        self.model.compile(optimizer='adam', loss=MeanSquaredError(), metrics=['mse'])

        #Loading the scaler. scalar is used to scale the input data of the model for the better performance
        self.scaler = self.__get_scaler_strategy_a()

    
    def predict(self, data: np.ndarray): 
        """shape of input data: ndarray(10, 4)"""
        #preprocess the data, scaling and flattening
        data = self.preprocess(data)
        prediction = self.model.predict(data)
        unscaled_prediction = self.unscale(prediction)
        return unscaled_prediction
    
    def preprocess(self, data):

        scaled_features = self.scaler.transform(data).flatten()
        scaled_features = scaled_features.astype(np.float32)
        input_data = scaled_features.reshape(1, -1)
        return input_data
    
    def unscale(self, prediction):
        min_close = self.scaler.data_min_[1]
        max_close = self.scaler.data_max_[1]
        unscaled_prediction = prediction * (max_close - min_close) + min_close
        return unscaled_prediction


    def __get_scaler_strategy_a(self):
        #using the original dataset for the trained model to calculate the scaler
        data = pd.read_csv('Prototypes\EURUSD_Candlestick_1_Hour_BID_01.01.2019-22.02.2025.csv', parse_dates=['Date'])
        #sort the data
        data.sort_values('Date', inplace=True)

        data.reset_index(drop=True, inplace=True)

        # Reorder columns as: Date, Open, Close, Low, High 
        data = data[['Date', 'Open', 'Close', 'Low', 'High']]

        # Scale the features for better DNN performance.
        scaler = MinMaxScaler()
        scaled_features = scaler.fit_transform(data[['Open', 'Close', 'Low', 'High']])
        return scaler