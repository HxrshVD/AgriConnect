from django import forms
from .models import Farmer

class FarmerForm(forms.ModelForm):
    class Meta:
        model = Farmer
        fields = ['full_name', 'region', 'land_size', 'soil_type', 'irrigation_type', 'phone_number', 'profile_image']
