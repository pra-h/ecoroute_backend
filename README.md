# EcoRoute AI – Backend

## 1. Overview
- FastAPI backend for last‑mile delivery optimization.
- Implements KMeans clustering, weather‑aware routing, failure prediction, green score leaderboard, SMS simulation, and area‑based delivery filtering.
- Deployed live on Render.

## 2. Live API
- Base URL: `https://ecoroute-backend-9h68.onrender.com`
- All endpoints support CORS (any frontend can call).

## 3. Tech Stack
- Framework: FastAPI
- ML & Clustering: scikit‑learn (KMeans, RandomForest)
- Database: SQLite (built‑in)
- Distance calculation: geopy
- Hosting: Render (free tier)

## 4. Available Endpoints

- `GET /health` – Health check
- `GET /optimize?scenario=rural` – Returns 8 hubs + routes (rural mode)
- `GET /optimize?scenario=urban` – Returns 4 hubs + routes (urban mode)
- `GET /baseline` – Naive routing metrics (for comparison)
- `GET /predict_failure?order_id=1` – Failure probability (0–1)
- `POST /send_sms?phone_number=...&message=...` – Mock SMS (real proof in deck)
- `GET /green_score` – Top 5 drivers by CO₂ saved
- `GET /metrics` – Before/after comparison table
- `GET /deliveries_by_area?country=&state=&district=&area_name=` – Filter deliveries by location (country, state, district, or free text)

### Example Response – `/optimize?scenario=rural`
```json
{
  "hubs": [{"lat": 12.34, "lon": 56.78, "order_ids": [1,2,3]}],
  "routes": [{"from": [12.34,56.78], "to": [12.35,56.79]}],
  "scenario": "rural"
}