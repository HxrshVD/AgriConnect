from django.urls import path
from . import views

app_name = 'records'

urlpatterns = [
    path('crop-record/', views.crop_record_detail, name='crop_record_detail'),
    path('update-crop-record/<int:pk>/', views.update_crop_record, name='update_crop_record'),
    path('update-soil-data/<int:pk>/', views.update_soil_data, name='update_soil_data'),
    path('add-crop-record/', views.add_crop_record, name='add_crop_record'),
    path('add-soil-data/', views.add_soil_data, name='add_soil_data'),
    path('compare-farmers/', views.compare_farmers, name='compare_farmers'),
]
