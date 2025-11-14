from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout
from .models import Farmer
from django.contrib.auth.models import User
import requests
from django.conf import settings
from .forms import FarmerForm

@login_required
def farmer_profile(request):
    farmer, created = Farmer.objects.get_or_create(user=request.user)
    return render(request, 'accounts/profile.html', {'farmer': farmer})

@login_required
def update_profile(request):
    farmer, created = Farmer.objects.get_or_create(user=request.user)

    if request.method == 'POST':
        form = FarmerForm(request.POST, request.FILES, instance=farmer)
        if form.is_valid():
            form.save()
            return redirect('accounts:profile')
    else:
        form = FarmerForm(instance=farmer)

    return render(request, 'accounts/update_profile.html', {'form': form, 'farmer': farmer})

@login_required
def logout_view(request):
    logout(request)
    return redirect('core:home')
  # adjust if your model is elsewhere

@login_required
def weather_view(request):
    # Get farmer and region
    farmer = Farmer.objects.filter(user=request.user).first()
    region = farmer.region if farmer else None

    weather = None
    forecast = None

    if region:
        api_key = settings.OPENWEATHER_API_KEY
        base_url = "https://api.openweathermap.org/data/2.5/"
        
        try:
            # Current weather
            weather_url = f"{base_url}weather?q={region}&appid={api_key}&units=metric"
            response = requests.get(weather_url)
            data = response.json()

            if response.status_code == 200:
                weather = {
                    "temp": data["main"]["temp"],
                    "description": data["weather"][0]["description"],
                    "icon": data["weather"][0]["icon"],
                    "humidity": data["main"]["humidity"],
                    "wind_speed": data["wind"]["speed"],
                }

            # Forecast (5 days, 3-hour intervals)
            forecast_url = f"{base_url}forecast?q={region}&appid={api_key}&units=metric"
            forecast_res = requests.get(forecast_url)
            forecast_data = forecast_res.json()

            if forecast_res.status_code == 200:
                forecast = []
                seen_dates = set()
                for item in forecast_data["list"]:
                    date = item["dt_txt"].split(" ")[0]
                    if date not in seen_dates:  # one entry per day
                        seen_dates.add(date)
                        forecast.append({
                            "date": date,
                            "temp_min": item["main"]["temp_min"],
                            "temp_max": item["main"]["temp_max"],
                            "description": item["weather"][0]["description"],
                            "icon": item["weather"][0]["icon"],
                        })
                        if len(forecast) == 5:
                            break
        except Exception as e:
            print("Error fetching weather:", e)

    return render(request, "accounts/weather.html", {
        "farmer": farmer,
        "weather": weather,
        "forecast": forecast,
    })
