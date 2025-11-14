from django.urls import path
from . import views

app_name = 'crops'

urlpatterns = [
    path('', views.crop_list, name='crop_list'),
    path('<int:pk>/', views.crop_detail, name='crop_detail'),
    path('add/', views.add_crop, name='add_crop'),
    path('<int:pk>/edit/', views.edit_crop, name='edit_crop'),
    path('<int:pk>/delete/', views.delete_crop, name='delete_crop'),
    path('get-recommendation/', views.get_recommendation, name='get_recommendation'),
    path('advisory-result/', views.advisory_result, name='advisory_result'),
    path('advisory-pdf/', views.advisory_pdf, name='advisory_pdf'),
    path('advisory-email/', views.advisory_email, name='advisory_email'),
    path('sustainable-crops/', views.sustainable_crops, name='sustainable_crops'),
    path('sustainable/pdf/', views.sustainable_pdf, name='sustainable_pdf'),
    path('sustainable/email/', views.sustainable_email, name='sustainable_email'),
]
