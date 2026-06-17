import requests
from datetime import datetime, timedelta

def get_3day_forecast(city_name: str, api_key: str):
    """
    Mengambil ramalan cuaca 3 hari (hari ini + 2 hari ke depan) dari OpenWeatherMap.
    
    Args:
        city_name: Nama kota
        api_key: API key OpenWeatherMap
    
    Returns:
        List of dict dengan format:
        [
            {
                "date": "2025-10-28",
                "day_name": "Selasa",
                "temp_day": 30.5,
                "temp_night": 24.3
            },
            ...
        ]
    """
    # Menggunakan API forecast 5 day / 3 hour dari OpenWeatherMap
    url = f"http://api.openweathermap.org/data/2.5/forecast"
    params = {
        'q': city_name,
        'appid': api_key,
        'units': 'metric',  # Celsius
        'lang': 'id'
    }
    
    response = requests.get(url, params=params)
    
    if response.status_code != 200:
        raise Exception(f"Error dari API: {response.status_code} - {response.text}")
    
    data = response.json()
    
    # Mapping nama hari dalam bahasa Indonesia
    day_names = {
        0: "Senin",
        1: "Selasa",
        2: "Rabu",
        3: "Kamis",
        4: "Jumat",
        5: "Sabtu",
        6: "Minggu"
    }
    
    # Proses data untuk 3 hari
    forecast_dict = {}
    
    for item in data['list']:
        dt = datetime.fromtimestamp(item['dt'])
        date_str = dt.strftime('%Y-%m-%d')
        hour = dt.hour
        temp = item['main']['temp']
        
        if date_str not in forecast_dict:
            forecast_dict[date_str] = {
                'day_temps': [],
                'night_temps': []
            }
        
        # Suhu siang (12:00 - 18:00)
        if 12 <= hour <= 18:
            forecast_dict[date_str]['day_temps'].append(temp)
        # Suhu malam (21:00 - 03:00)
        elif hour >= 21 or hour <= 3:
            forecast_dict[date_str]['night_temps'].append(temp)
    
    # Ambil 3 hari pertama dan hitung rata-rata
    result = []
    today = datetime.now().date()
    
    for i in range(3):
        target_date = today + timedelta(days=i)
        date_str = target_date.strftime('%Y-%m-%d')
        
        if date_str in forecast_dict:
            day_temps = forecast_dict[date_str]['day_temps']
            night_temps = forecast_dict[date_str]['night_temps']
            
            avg_day = sum(day_temps) / len(day_temps) if day_temps else None
            avg_night = sum(night_temps) / len(night_temps) if night_temps else None
            
            # Jika tidak ada data, gunakan suhu rata-rata yang tersedia
            if avg_day is None:
                all_temps = day_temps + night_temps
                avg_day = sum(all_temps) / len(all_temps) if all_temps else 0
            if avg_night is None:
                all_temps = day_temps + night_temps
                avg_night = sum(all_temps) / len(all_temps) if all_temps else 0
            
            result.append({
                'date': date_str,
                'day_name': day_names[target_date.weekday()],
                'temp_day': round(avg_day, 1) if avg_day else 0,
                'temp_night': round(avg_night, 1) if avg_night else 0
            })
    
    return result