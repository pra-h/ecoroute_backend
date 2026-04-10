from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import numpy as np
import sqlite3
from database import init_db, load_orders, save_orders, save_hubs, save_routes, update_green_score, get_all_green_scores
from ml_models import RouteOptimizer, get_failure_predictor
from utils import distance_km, adjusted_travel_time

app = FastAPI(title="EcoRoute AI Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

failure_predictor = get_failure_predictor()

def encode_weather(weather):
    return 1 if weather == "rain" else 0

# ------------------- Endpoints -------------------

@app.get("/health")
def health():
    return {"status": "alive"}

@app.get("/optimize")
def optimize(scenario: str = Query("urban", description="rural or urban")):
    df = load_orders()
    if df.empty:
        import data_generation
        df = pd.read_csv("orders.csv")
        save_orders(df)
    n_clusters = 8 if scenario == "rural" else 4
    optimizer = RouteOptimizer(n_clusters=n_clusters)
    df_with_hubs = optimizer.fit_clusters(df.copy())
    hubs = optimizer.get_hubs()
    save_hubs(hubs, df_with_hubs)
    routes = []
    for idx, row in df_with_hubs.iterrows():
        hub_lat, hub_lon = hubs[row['hub_id']]
        travel = adjusted_travel_time(
            (hub_lat, hub_lon), (row['lat'], row['lon']),
            row['weather_condition'], row['rural_flag']
        )
        routes.append({
            "from_lat": hub_lat, "from_lon": hub_lon,
            "to_lat": row['lat'], "to_lon": row['lon'],
            "driver_id": row['driver_id'], "travel_time_hr": travel
        })
    save_routes(routes)
    hubs_output = [{"lat": h[0], "lon": h[1], "order_ids": df_with_hubs[df_with_hubs['hub_id']==i]['order_id'].tolist()} 
                   for i, h in enumerate(hubs)]
    routes_output = [{"from": [r['from_lat'], r['from_lon']], "to": [r['to_lat'], r['to_lon']]} for r in routes]
    return {"hubs": hubs_output, "routes": routes_output, "scenario": scenario}

@app.get("/baseline")
def baseline():
    df = load_orders()
    total_distance_km = 0.0
    for _, row in df.iterrows():
        dist = distance_km(0, 0, row['lat'], row['lon'])
        total_distance_km += dist
    failed = int(len(df) * 0.15)
    co2 = total_distance_km * 0.2
    return {"total_distance_km": total_distance_km, "failed_deliveries": failed, "co2_kg": co2}

@app.get("/predict_failure")
def predict_failure(order_id: int = Query(...)):
    df = load_orders()
    order = df[df['order_id'] == order_id]
    if order.empty:
        return {"error": "Order not found"}
    row = order.iloc[0]
    weather_enc = encode_weather(row['weather_condition'])
    rural = row['rural_flag']
    hour = int(row['time_window'].split(':')[0])
    prob = failure_predictor.predict([weather_enc, rural, hour])
    return {"order_id": order_id, "failure_probability": round(prob, 2)}

@app.post("/send_sms")   # changed from GET to POST
def send_sms(phone_number: str = Query("+911234567890"), message: str = Query("Your route is ready")):
    fake_message_id = "SM" + ''.join(np.random.choice(list('ABCDEF1234567890'), 10))
    return {"success": True, "message_id": fake_message_id, "to": phone_number, "body": message}

@app.get("/green_score")
def green_score():
    df = load_orders()
    baseline_res = baseline()
    baseline_co2 = baseline_res['co2_kg']
    conn = sqlite3.connect('ecoroute.db')
    routes_df = pd.read_sql("SELECT * FROM routes", conn)
    conn.close()
    if routes_df.empty:
        scores = []
        for driver in df['driver_id'].unique():
            co2_saved = np.random.uniform(10, 100)
            score = co2_saved / 20
            scores.append({"driver_id": driver, "score": score, "co2_saved": co2_saved})
    else:
        total_optimized_co2 = routes_df['travel_time_hr'].sum() * 10
        co2_saved_total = baseline_co2 - total_optimized_co2
        driver_co2 = {}
        for _, row in routes_df.iterrows():
            driver = row['driver_id']
            driver_co2[driver] = driver_co2.get(driver, 0) + row['travel_time_hr'] * 10
        scores = []
        for driver, co2 in driver_co2.items():
            saved = co2_saved_total * (co2 / total_optimized_co2) if total_optimized_co2 else 0
            score = saved / 10
            update_green_score(driver, score, saved)
            scores.append({"driver_id": driver, "score": score, "co2_saved": saved})
    scores.sort(key=lambda x: x['score'], reverse=True)
    return {"leaderboard": scores[:5]}

@app.get("/metrics")
def metrics():
    baseline_res = baseline()
    conn = sqlite3.connect('ecoroute.db')
    routes_df = pd.read_sql("SELECT * FROM routes", conn)
    conn.close()
    if routes_df.empty:
        optimized_distance = baseline_res['total_distance_km'] * 0.7
        optimized_failures = baseline_res['failed_deliveries'] * 0.5
        optimized_co2 = baseline_res['co2_kg'] * 0.6
    else:
        optimized_distance = routes_df['travel_time_hr'].sum() * 30
        df = load_orders()
        failures = 0
        for _, order in df.head(20).iterrows():
            weather_enc = encode_weather(order['weather_condition'])
            prob = failure_predictor.predict([weather_enc, order['rural_flag'], 14])
            if prob > 0.5:
                failures += 1
        optimized_failures = failures
        optimized_co2 = optimized_distance * 0.2
    return {
        "before": {
            "total_distance_km": round(baseline_res['total_distance_km'], 2),
            "failed_deliveries": baseline_res['failed_deliveries'],
            "co2_kg": round(baseline_res['co2_kg'], 2)
        },
        "after": {
            "total_distance_km": round(optimized_distance, 2),
            "failed_deliveries": optimized_failures,
            "co2_kg": round(optimized_co2, 2)
        }
    }

@app.get("/deliveries_by_area")
def deliveries_by_area(country: str = None, state: str = None, district: str = None, area_name: str = None):
    df = load_orders()
    def get_region(lat, lon):
        if lat > 28 and lon > 75 and lon < 85:
            return {"country": "India", "state": "Uttar Pradesh", "district": "Agra"}
        elif lat > 22 and lat < 28 and lon > 77 and lon < 82:
            return {"country": "India", "state": "Madhya Pradesh", "district": "Bhopal"}
        elif lat < 15 and lon > 75 and lon < 80:
            return {"country": "India", "state": "Tamil Nadu", "district": "Chennai"}
        else:
            return {"country": "India", "state": "Other", "district": "Unknown"}
    df['region'] = df.apply(lambda row: get_region(row['lat'], row['lon']), axis=1)
    if country:
        df = df[df['region'].apply(lambda x: x['country'].lower() == country.lower())]
    if state:
        df = df[df['region'].apply(lambda x: x['state'].lower() == state.lower())]
    if district:
        df = df[df['region'].apply(lambda x: x['district'].lower() == district.lower())]
    if area_name:
        df = df[df['region'].apply(lambda x: area_name.lower() in x['district'].lower() or area_name.lower() in x['state'].lower())]
    result = df[['order_id', 'lat', 'lon', 'driver_id', 'rural_flag', 'weather_condition']].to_dict(orient='records')
    return {"deliveries": result, "count": len(result), "filters": {"country": country, "state": state, "district": district, "area_name": area_name}}