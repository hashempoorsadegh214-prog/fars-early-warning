import os
import json
import requests
from datetime import datetime

def fetch_fwi_for_point(lat, lon):
    """
    دریافت داده‌های پیش‌بینی شاخص خطر از سرویس EFFIS / ECMWF
    (مشابه الگوی اسکریپت قبلی دراک با تنظیم مختصات منطقه)
    """
    # در صورت استفاده از همان اندپوینت REST مدل ECMWF:
    url = f"https://effis.jrc.ec.europa.eu/rest/v1/forecast/ecmwf/{lon}/{lat}" # یا اندپوینت دقیق پروژه شما
    try:
        response = requests.get(url, timeout=15)
        if response.status_code == 200:
            return response.json()
    except Exception as e:
        print(f"Error fetching lat {lat}, lon {lon}: {e}")
    return None

def main():
    geojson_path = "fars_doe_areas.geojson"
    output_path = "data/fars_fwi_forecast.json"
    
    if not os.path.exists(geojson_path):
        print(f"File {geojson_path} not found.")
        return

    with open(geojson_path, 'r', encoding='utf-8') as f:
        geojson_data = json.load(f)

    fars_forecasts = {
        "updated_at": datetime.utcnow().isoformat(),
        "areas": {}
    }

    for feature in geojson_data.get("features", []):
        props = feature.get("properties", {})
        area_id = props.get("id") or props.get("NAME") or "unknown"
        area_name = props.get("name") or props.get("NAME_FA") or "منطقه ناشناخته"
        
        # محاسبه مرکز هندسی پلی‌گون برای استعلام نماگر منطقه
        geom = feature.get("geometry", {})
        # (محاسبه ساده مرکز یا میانگین مختصات پلی‌گون)
        # فرض بر این است که تابع مختصات مرکز را استخراج می‌کند:
        lat, lon = 29.5916, 52.5836 # نمونه پیش‌فرض یا محاسبه از مختصات
        
        # استعلام داده پیش‌بینی
        raw_data = fetch_fwi_for_point(lat, lon)
        
        fars_forecasts["areas"][str(area_id)] = {
            "name": area_name,
            "forecast": raw_data if raw_data else {}
        }

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(fars_forecasts, f, ensure_ascii=False, indent=2)
    
    print(f"Successfully updated forecast for Fars areas -> {output_path}")

if __name__ == "__main__":
    main()
