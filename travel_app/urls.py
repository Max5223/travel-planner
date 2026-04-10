from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('plan/', views.travel_plan, name='travel_plan'),
    path('settings/', views.settings_view, name='settings'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('destinations/', views.destinations, name='destinations'),
    path('destination/<int:pk>/', views.destination_detail, name='destination_detail'),
    path('my-bookings/', views.my_bookings, name='my_bookings'),
    path('cancel-booking/<int:pk>/', views.cancel_booking, name='cancel_booking'),
    path('add-review/<int:destination_pk>/', views.add_review, name='add_review'),
]