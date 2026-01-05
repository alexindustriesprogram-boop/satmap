import requests
import base64
import json
from datetime import datetime, timedelta

# =====================================================
# 🔑 ВСТАВЬ СЮДА СВОИ КЛЮЧИ (НОВЫЕ!)
# =====================================================

CLIENT_ID = "11fb15aa-ff4a-458c-b2f3-696d3a14b3b9"
CLIENT_SECRET = "VZPi2faohR1XPer0HbywwOpXTwDeWnsP"

# =====================================================
# 📍 ЛОКАЦИИ
# =====================================================

LOCATIONS = {
    "1": ("Москва", 55.7558, 37.6173),
    "2": ("Нью-Йорк", 40.7128, -74.0060),
    "3": ("Лондон", 51.5074, -0.1278),
    "4": ("Токио", 35.6895, 139.6917),
    "5": ("Дубай", 25.2048, 55.2708),
}

# =====================================================
# 🔍 МАСШТАБ
# =====================================================

SCALES = {
    "1": ("Очень близко (5 км)", 5),
    "2": ("Средне (10 км)", 10),
    "3": ("Далеко (25 км)", 25),
}

# =====================================================
# 🔐 ПОЛУЧЕНИЕ ACCESS TOKEN
# =====================================================

def get_access_token():
    auth = base64.b64encode(
        f"{CLIENT_ID}:{CLIENT_SECRET}".encode()
    ).decode()

    r = requests.post(
        "https://services.sentinel-hub.com/oauth/token",
        headers={
            "Authorization": f"Basic {auth}",
            "Content-Type": "application/x-www-form-urlencoded",
        },
        data="grant_type=client_credentials",
        timeout=30,
    )

    r.raise_for_status()
    return r.json()["access_token"]

# =====================================================
# 🛰 ЗАПРОС СПУТНИКОВОГО ИЗОБРАЖЕНИЯ
# =====================================================

def fetch_image(token, lat, lon, size_km):
    resolution = 10  # метров на пиксель (Sentinel-2)
    deg = size_km / 111.0

    bbox = [
        lon - deg,
        lat - deg,
        lon + deg,
        lat + deg,
    ]

    width = int((size_km * 1000) / resolution)
    height = width

    payload = {
        "input": {
            "bounds": {
                "bbox": bbox,
                "properties": {
                    "crs": "http://www.opengis.net/def/crs/EPSG/0/4326"
                }
            },
            "data": [{
                "type": "sentinel-2-l2a",
                "dataFilter": {
                    "timeRange": {
                        "from": "2024-01-01T00:00:00Z",
                        "to": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
                    },
                    "maxCloudCoverage": 30
                }
            }]
        },
        "output": {
            "width": width,
            "height": height,
            "responses": [{
                "identifier": "default",
                "format": { "type": "image/png" }
            }]
        },
        "evalscript": """
        //VERSION=3
        function setup() {
          return {
            input: ["B04", "B03", "B02"],
            output: { bands: 3 }
          };
        }

        function evaluatePixel(s) {
          return [s.B04, s.B03, s.B02];
        }
        """
    }

    r = requests.post(
        "https://services.sentinel-hub.com/api/v1/process",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
        data=json.dumps(payload),
        timeout=120,
    )

    r.raise_for_status()
    return r.content

# =====================================================
# 🚀 MAIN
# =====================================================

def main():
    print("\nВыбери локацию:")
    for k, v in LOCATIONS.items():
        print(f"{k}. {v[0]}")

    loc_key = input("> ").strip()
    name, lat, lon = LOCATIONS.get(loc_key, LOCATIONS["1"])

    print("\nВыбери масштаб:")
    for k, v in SCALES.items():
        print(f"{k}. {v[0]}")

    scale_key = input("> ").strip()
    size_km = SCALES.get(scale_key, SCALES["2"])[1]

    print("\nПолучаем access token...")
    token = get_access_token()
    print("✅ Token получен")

    print("Запрашиваем спутниковый снимок...")
    image_bytes = fetch_image(token, lat, lon, size_km)

    filename = f"{name}_satellite.png"
    with open(filename, "wb") as f:
        f.write(image_bytes)

    print(f"\n📸 ГОТОВО: {filename}")

if __name__ == "__main__":
    main()
