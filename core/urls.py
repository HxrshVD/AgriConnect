from django.urls import path
from . import views

app_name = 'core'

urlpatterns = [
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('farmer-profile/', views.farmer_profile, name='farmer_profile'),
    path('auth/', views.auth_page, name='auth'),
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
]
