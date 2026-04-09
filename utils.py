from geopy.distance import geodesic

def distance_km(lat1, lon1, lat2, lon2):
    """Return distance in km between two points"""
    return geodesic((lat1, lon1), (lat2, lon2)).km

def adjusted_travel_time(origin, dest, weather, rural_flag):
    """
    Base travel time = distance / 30 km/h (average speed)
    Rain: +20% time
    Rural: +10% (worse roads)
    Flood-prone zones: if lat<12 and lon>90, add 50% (simulate avoidance)
    """
    dist = distance_km(origin[0], origin[1], dest[0], dest[1])
    time_hr = dist / 30.0   # hours
    
    if weather == "rain":
        time_hr *= 1.2
    if rural_flag:
        time_hr *= 1.1
    
    # Simulate flood-prone zone (south-east India)
    if origin[0] < 12 and origin[1] > 90:
        time_hr *= 1.5
    if dest[0] < 12 and dest[1] > 90:
        time_hr *= 1.5
        
    return time_hr