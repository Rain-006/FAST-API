from django.contrib import admin
from .models import Category, Tour, Booking
admin.site.register([Category, Tour, Booking])
