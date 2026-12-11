from django.urls import path
from .views import MyBookingsView
from .views import CancelBookingView
from .views import (
    RegisterView,
    EventListView,
    EventSearchView,
    EventDetailView,
    AddSeatsView,
    TicketBookingView
)
from rest_framework_simplejwt.views import TokenObtainPairView

urlpatterns = [
    path('auth/register', RegisterView.as_view(), name='register'),
    path('auth/login', TokenObtainPairView.as_view(), name='login'),
    path('events/<int:pk>/add-seats', AddSeatsView.as_view(), name='add-seats'),
    path('bookings/me', MyBookingsView.as_view(), name='my-bookings'),

    path('bookings/<int:pk>/cancel', CancelBookingView.as_view(), name='cancel-booking'),
    path('events/<int:pk>/book', TicketBookingView.as_view(), name='ticket-booking'),
    path('events', EventListView.as_view(), name='event-list'),
    path('events/search', EventSearchView.as_view(), name='event-search'),
    path('events/<int:pk>', EventDetailView.as_view(), name='event-detail'),
]