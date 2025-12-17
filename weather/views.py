import json
import requests
from datetime import datetime
from django.shortcuts import render
from django.conf import settings

API_KEY = getattr(settings, 'OPENWEATHER_API_KEY', '3d69e31131bee4b92ad2af2ba346e17d')


def index(request):
    weather = None
    forecast = []
    hourly_data = []

    hourly_temps = {
        "labels": [],
        "temps": [],
        "humidity": [],
        "wind": [],
        "pop": []
    }

    error = None

    if request.method == "POST":
        city = request.POST.get("city")

        current = requests.get(
            "https://api.openweathermap.org/data/2.5/weather",
            params={"q": city, "appid": API_KEY, "units": "metric"}
        ).json()

        if current.get("cod") != 200:
            error = "City not found"
        else:
            weather = {
                "city": current["name"],
                "temp": round(current["main"]["temp"]),
                "description": current["weather"][0]["description"],
                "icon": current["weather"][0]["icon"],
                "humidity": current["main"]["humidity"],
                "wind_m_s": current["wind"]["speed"]
            }

            forecast_api = requests.get(
                "https://api.openweathermap.org/data/2.5/forecast",
                params={"q": city, "appid": API_KEY, "units": "metric"}
            ).json()

            for item in forecast_api.get("list", [])[:8]:
                time = datetime.fromtimestamp(item["dt"])

                hourly_data.append({
                    "time": time.strftime("%I %p"),
                    "temp": round(item["main"]["temp"]),
                    "icon": item["weather"][0]["icon"]
                })

                hourly_temps["labels"].append(time.strftime("%I%p"))
                hourly_temps["temps"].append(round(item["main"]["temp"]))
                hourly_temps["humidity"].append(item["main"].get("humidity", 0))
                hourly_temps["wind"].append(item.get("wind", {}).get("speed", 0))
                hourly_temps["pop"].append(int(item.get("pop", 0) * 100))

            dates = set()

            for item in forecast_api.get("list", []):
                day = datetime.fromtimestamp(item["dt"]).date()

                if day not in dates:
                    dates.add(day)
                    forecast.append({
                        "day": day.strftime("%A"),
                        "temp_max": round(item["main"]["temp_max"]),
                        "temp_min": round(item["main"]["temp_min"]),
                        "icon": item["weather"][0]["icon"]
                    })

                if len(forecast) == 7:
                    break

    context = {
        'weather': weather,
        'forecast': forecast,
        'hourly_data': hourly_data,
        'hourly_temps_json': json.dumps(hourly_temps),
        'error': error
    }

    return render(request, 'index.html', context)


def about(request):
    return render(request, 'about.html')
