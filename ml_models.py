import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.ensemble import RandomForestClassifier
import joblib
import os

class RouteOptimizer:
    def __init__(self, n_clusters=5):
        self.n_clusters = n_clusters
        self.kmeans = None
    
    def fit_clusters(self, orders_df):
        """orders_df has lat, lon columns"""
        coords = orders_df[['lat', 'lon']].values
        self.kmeans = KMeans(n_clusters=self.n_clusters, random_state=42)
        self.kmeans.fit(coords)
        orders_df['hub_id'] = self.kmeans.labels_
        return orders_df
    
    def get_hubs(self):
        """Return list of hub centroids"""
        return self.kmeans.cluster_centers_.tolist()

class FailurePredictor:
    def __init__(self):
        self.model = None
    
    def train(self, X, y):
        """Train a RandomForest on synthetic data"""
        self.model = RandomForestClassifier(n_estimators=50, random_state=42)
        self.model.fit(X, y)
    
    def predict(self, features):
        """features: list of [weather_encoded, rural_flag, hour_of_day]"""
        return self.model.predict_proba([features])[0][1]  # probability of failure

def create_synthetic_failure_data():
    """Generate fake training data for demo purposes"""
    np.random.seed(42)
    n = 1000
    weather = np.random.choice([0,1], n)  # 0=sunny,1=rain
    rural = np.random.choice([0,1], n)
    hour = np.random.randint(6, 22, n)
    # Failure probability: rain + rural + late hour
    prob = 0.1 + 0.3*weather + 0.2*rural + 0.02*(hour-14)**2/100
    y = (np.random.random(n) < prob).astype(int)
    X = np.column_stack([weather, rural, hour])
    return X, y

# Train a global failure predictor
def get_failure_predictor():
    X, y = create_synthetic_failure_data()
    fp = FailurePredictor()
    fp.train(X, y)
    return fp