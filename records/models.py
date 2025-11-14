from django.db import models
from accounts.models import Farmer
from crops.models import Crop 

class FarmerCropRecord(models.Model):
    SEASONS = [
        ('Rabi', 'Rabi'),
        ('Kharif', 'Kharif'),
        ('Zaid', 'Zaid'),
    ]

    farmer = models.ForeignKey(Farmer, on_delete=models.CASCADE)
    crop = models.ForeignKey(Crop, on_delete=models.SET_NULL, null=True, blank=True)
    year = models.IntegerField(null=True, blank=True)
    season = models.CharField(max_length=20, choices=SEASONS)
    yield_per_acre = models.FloatField(null=True, blank=True)
    fertilizer_used = models.FloatField(null=True, blank=True)
    water_used = models.FloatField(null=True, blank=True)
    profit = models.FloatField(null=True, blank=True)

    class Meta:
        unique_together = ('farmer', 'year', 'season')  # ✅ prevents duplicates

    def __str__(self):
        crop_name = self.crop.name if self.crop else "Unknown Crop"
        return f"{self.farmer.full_name} - {crop_name} ({self.year}, {self.season})"


class SoilData(models.Model):
    SEASONS = [
        ('Rabi', 'Rabi'),
        ('Kharif', 'Kharif'),
        ('Zaid', 'Zaid'),
    ]

    farmer = models.ForeignKey(Farmer, on_delete=models.CASCADE)
    year = models.IntegerField(null=True, blank=True)
    season = models.CharField(max_length=20, choices=SEASONS)
    ph = models.FloatField(null=True, blank=True)
    nitrogen = models.FloatField(null=True, blank=True)
    phosphorus = models.FloatField(null=True, blank=True)
    potassium = models.FloatField(null=True, blank=True)
    organic_carbon = models.FloatField(null=True, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('farmer', 'year', 'season')

    def __str__(self):
        return f"Soil Data - {self.farmer.full_name} ({self.year}, {self.season})"
