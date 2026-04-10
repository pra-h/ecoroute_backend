import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.ensemble import RandomForestClassifier

class RouteOptimizer:
    def __init__(self, n_clusters=5):
        self.n_clusters = n_clusters
        self.kmeans = None
    def fit_clusters(self, orders_df):
        coords = orders_df[['lat', 'lon']].values
        self.kmeans = KMeans(n_clusters=self.n_clusters, random_state=42)
        self.kmeans.fit(coords)
        orders_df['hub_id'] = self.kmeans.labels_
        return orders_df
    def get_hubs(self):
        return self.kmeans.cluster_centers_.tolist()

class FailurePredictor:
    def __init__(self):
        self.model = None
    def train(self, X, y):
        self.model = RandomForestClassifier(n_estimators=50, random_state=42)
        self.model.fit(X, y)
    def predict(self, features):
        return self.model.predict_proba([features])[0][1]

def create_synthetic_failure_data():
    np.random.seed(42)
    n = 1000
    weather = np.random.choice([0,1], n)
    rural = np.random.choice([0,1], n)
    hour = np.random.randint(6, 22, n)
    prob = 0.1 + 0.3*weather + 0.2*rural + 0.02*(hour-14)**2/100
    y = (np.random.random(n) < prob).astype(int)
    X = np.column_stack([weather, rural, hour])
    return X, y

def get_failure_predictor():
    X, y = create_synthetic_failure_data()
    fp = FailurePredictor()
    fp.train(X, y)
    return fp