from django import forms
from .models import Crop, Advisory


class CropRecommendationForm(forms.Form):
    soil_type = forms.ChoiceField(choices=Crop.SOIL_TYPES, required=False)
    rainfall = forms.ChoiceField(choices=Crop.RAINFALL_LEVELS, required=False)
    season = forms.ChoiceField(choices=Crop.SEASONS, required=False)


class CropForm(forms.ModelForm):
    class Meta:
        model = Crop
        fields = [
            'name',
            'ideal_soil',
            'ideal_rainfall',
            'season',
            'fertilizer_recommendation',
            'sustainability_score',
            'pest_disease_alerts',
        ]
        widgets = {
            'pest_disease_alerts': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Enter any pest or disease alerts for this crop...'
            }),
        }


class AdvisoryForm(forms.ModelForm):
    class Meta:
        model = Advisory
        fields = [
            'farmer',
            'crop',
            'soil_type',
            'rainfall',
            'season',
            'recommendation_text',
        ]
