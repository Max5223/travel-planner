from django.contrib import admin 
from .models import User, Destination, Booking, Review 
 
@admin.register(User) 
class UserAdmin(admin.ModelAdmin): 
    list_display = ('username', 'email', 'is_staff', 'is_active') 
 
@admin.register(Destination) 
class DestinationAdmin(admin.ModelAdmin): 
    list_display = ('name', 'country', 'price_per_day', 'rating') 
 
@admin.register(Booking) 
class BookingAdmin(admin.ModelAdmin): 
    list_display = ('user', 'destination', 'start_date', 'end_date', 'status') 
    list_editable = ('status',) 
 
@admin.register(Review) 
class ReviewAdmin(admin.ModelAdmin): 
    list_display = ('user', 'destination', 'rating') 
