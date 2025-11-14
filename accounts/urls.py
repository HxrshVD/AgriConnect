from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('profile/', views.farmer_profile, name='profile'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/update/', views.update_profile, name='update_profile'),
    path("weather/", views.weather_view, name="weather"),
]
