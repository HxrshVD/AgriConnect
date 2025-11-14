from django import forms
from .models import FarmerCropRecord, SoilData
from crops.models import Crop

class FarmerCropRecordForm(forms.ModelForm):
    crop = forms.ModelChoiceField(
        queryset=Crop.objects.all(),
        empty_label="-- Not selected --",
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    SEASON_CHOICES = [
        ('Rabi', 'Rabi'),
        ('Kharif', 'Kharif'),
        ('Zaid', 'Zaid'),
    ]

    season = forms.ChoiceField(
        choices=[('', '-- Not selected --')] + SEASON_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    class Meta:
        model = FarmerCropRecord
        fields = ['crop', 'year', 'season', 'yield_per_acre', 'fertilizer_used', 'water_used', 'profit']

from django import forms
from .models import SoilData

class SoilDataForm(forms.ModelForm):
    SEASON_CHOICES = [
        ('Rabi', 'Rabi'),
        ('Kharif', 'Kharif'),
        ('Zaid', 'Zaid'),
    ]

    # Override the season field with a placeholder
    season = forms.ChoiceField(
        choices=[('', '-- Not selected --')] + SEASON_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'})
    )

    class Meta:
        model = SoilData
        fields = ['ph', 'year', 'nitrogen', 'season', 'phosphorus', 'potassium', 'organic_carbon']
