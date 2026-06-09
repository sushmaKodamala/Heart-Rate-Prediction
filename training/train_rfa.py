import pandas as pd
from sklearn.ensemble import RandomForestRegressor
import joblib

data = pd.read_csv('dataset/heart_rate.csv')

X = data[['feature1','feature2','feature3']]
y = data['heart_rate']

model = RandomForestRegressor()

model.fit(X, y)

joblib.dump(model, 'models/rfa_model.pkl')

print("Random Forest Model Trained Successfully")