from django.db import models
from accounts.models import Farmer


class Crop(models.Model):
    SOIL_TYPES = [
        ('Alluvial', 'Alluvial'),
        ('Black', 'Black'),
        ('Red', 'Red'),
        ('Laterite', 'Laterite'),
        ('Arid', 'Arid'),
        ('Mountain', 'Mountain'),
    ]

    RAINFALL_LEVELS = [
        ('Low', 'Low'),
        ('Moderate', 'Moderate'),
        ('High', 'High'),
    ]

    SEASONS = [
        ('Rabi', 'Rabi'),
        ('Kharif', 'Kharif'),
        ('Zaid', 'Zaid'),
    ]

    name = models.CharField(max_length=100, null=True, blank=True)
    ideal_soil = models.CharField(max_length=100, choices=SOIL_TYPES, null=True, blank=True)
    ideal_rainfall = models.CharField(max_length=50, choices=RAINFALL_LEVELS, null=True, blank=True)
    season = models.CharField(max_length=50, choices=SEASONS, null=True, blank=True)
    fertilizer_recommendation = models.TextField(null=True, blank=True)
    sustainability_score = models.FloatField(default=0.0, null=True, blank=True)
    pest_disease_alerts = models.TextField(null=True, blank=True)

    def __str__(self):
        return self.name if self.name else "Unnamed Crop"


class Advisory(models.Model):
    SOIL_TYPES = Crop.SOIL_TYPES
    RAINFALL_LEVELS = Crop.RAINFALL_LEVELS
    SEASONS = Crop.SEASONS

    farmer = models.ForeignKey(Farmer, on_delete=models.CASCADE)
    crop = models.ForeignKey(Crop, on_delete=models.SET_NULL, null=True, blank=True)
    soil_type = models.CharField(max_length=100, choices=SOIL_TYPES, null=True, blank=True)
    rainfall = models.CharField(max_length=50, choices=RAINFALL_LEVELS, null=True, blank=True)
    season = models.CharField(max_length=50, choices=SEASONS, null=True, blank=True)
    recommendation_text = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Advisory for {self.farmer.full_name} - {self.crop}"
