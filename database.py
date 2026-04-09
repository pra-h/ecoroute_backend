import sqlite3
import pandas as pd

DB_NAME = "ecoroute.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS orders (
                    order_id INTEGER PRIMARY KEY,
                    lat REAL, lon REAL, rural_flag INTEGER,
                    weather TEXT, time_window TEXT, driver_id INTEGER)''')
    c.execute('''CREATE TABLE IF NOT EXISTS hubs (
                    hub_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    lat REAL, lon REAL, order_ids TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS routes (
                    route_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    from_lat REAL, from_lon REAL, to_lat REAL, to_lon REAL,
                    driver_id INTEGER, travel_time_hr REAL)''')
    c.execute('''CREATE TABLE IF NOT EXISTS green_scores (
                    driver_id INTEGER PRIMARY KEY,
                    score REAL, co2_saved REAL)''')
    conn.commit()
    conn.close()

def save_orders(df):
    df.to_sql('orders', sqlite3.connect(DB_NAME), if_exists='replace', index=False)

def load_orders():
    return pd.read_sql("SELECT * FROM orders", sqlite3.connect(DB_NAME))

def save_hubs(hubs_list, orders_df):
    conn = sqlite3.connect(DB_NAME)
    for i, (lat, lon) in enumerate(hubs_list):
        order_ids = orders_df[orders_df['hub_id']==i]['order_id'].tolist()
        ids_str = ','.join(map(str, order_ids))
        conn.execute("INSERT OR REPLACE INTO hubs (hub_id, lat, lon, order_ids) VALUES (?,?,?,?)",
                     (i, lat, lon, ids_str))
    conn.commit()
    conn.close()

def save_routes(routes):
    conn = sqlite3.connect(DB_NAME)
    conn.execute("DELETE FROM routes")
    for r in routes:
        conn.execute("INSERT INTO routes (from_lat, from_lon, to_lat, to_lon, driver_id, travel_time_hr) VALUES (?,?,?,?,?,?)",
                     (r['from_lat'], r['from_lon'], r['to_lat'], r['to_lon'], r['driver_id'], r['travel_time_hr']))
    conn.commit()
    conn.close()

def update_green_score(driver_id, score, co2_saved):
    conn = sqlite3.connect(DB_NAME)
    conn.execute("INSERT OR REPLACE INTO green_scores (driver_id, score, co2_saved) VALUES (?,?,?)",
                 (driver_id, score, co2_saved))
    conn.commit()
    conn.close()

def get_all_green_scores():
    return pd.read_sql("SELECT * FROM green_scores ORDER BY score DESC", sqlite3.connect(DB_NAME))