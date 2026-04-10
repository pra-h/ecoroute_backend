import pandas as pd
import random

LAT_MIN, LAT_MAX = 6.0, 37.0
LON_MIN, LON_MAX = 68.0, 97.0

def random_coord():
    return random.uniform(LAT_MIN, LAT_MAX), random.uniform(LON_MIN, LON_MAX)

def is_rural(lat, lon):
    return lat < 20.0 or lon > 85.0

data = []
for order_id in range(1, 501):
    lat, lon = random_coord()
    rural = is_rural(lat, lon)
    weather = random.choice(["sunny", "rain"])
    time_window = f"{random.randint(8, 20)}:00-{random.randint(21, 23)}:00"
    driver_id = random.randint(1, 20)
    data.append({
        "order_id": order_id, "lat": lat, "lon": lon,
        "rural_flag": 1 if rural else 0, "weather_condition": weather,
        "time_window": time_window, "driver_id": driver_id
    })

df = pd.DataFrame(data)
df.to_csv("orders.csv", index=False)
print("✅ orders.csv created with 500 orders")