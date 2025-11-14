from accounts.models import Farmer
from django.conf import settings
import requests

def weather_context(request):
    weather = None
    farmer = None

    if request.user.is_authenticated:
        farmer = Farmer.objects.filter(user=request.user).first()
        region = farmer.region if farmer else None

        if region:
            try:
                api_key = settings.OPENWEATHER_API_KEY
                base_url = "https://api.openweathermap.org/data/2.5/weather"
                response = requests.get(f"{base_url}?q={region}&appid={api_key}&units=metric")
                data = response.json()
                if response.status_code == 200:
                    weather = {
                        "temp": data["main"]["temp"],
                        "description": data["weather"][0]["description"],
                        "icon": data["weather"][0]["icon"],
                        "humidity": data["main"]["humidity"],
                        "wind_speed": data["wind"]["speed"],
                    }
            except Exception as e:
                print("Weather fetch error:", e)

    return {
        "weather": weather,
        "farmer": farmer,
    }
