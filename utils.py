from geopy.distance import geodesic

def distance_km(lat1, lon1, lat2, lon2):
    return geodesic((lat1, lon1), (lat2, lon2)).km

def adjusted_travel_time(origin, dest, weather, rural_flag):
    dist = distance_km(origin[0], origin[1], dest[0], dest[1])
    time_hr = dist / 30.0
    if weather == "rain":
        time_hr *= 1.2
    if rural_flag:
        time_hr *= 1.1
    if origin[0] < 12 and origin[1] > 90:
        time_hr *= 1.5
    if dest[0] < 12 and dest[1] > 90:
        time_hr *= 1.5
    return time_hr