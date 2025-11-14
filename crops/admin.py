# Register your models here.
from django.contrib import admin
from .models import Crop, Advisory

admin.site.register(Crop)
admin.site.register(Advisory)
