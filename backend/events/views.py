
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.permissions import (
    AllowAny,
    IsAdminUser,
    IsAuthenticated
)
from rest_framework.views import APIView

from django.utils import timezone
from django.utils.dateparse import parse_date
from django.shortcuts import get_object_or_404
from django.db import transaction

from decimal import Decimal, InvalidOperation

from .models import Event, Booking
from .serializers import (
    EventSerializer,
    RegisterSerializer,
    BookingSerializer
)


# USER REGISTRATION
class RegisterView(generics.CreateAPIView):

    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]

    def create(self, request, *args, **kwargs):

        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        return Response(
            {
                "message": "User registered successfully",
                "username": user.username,
                "email": user.email
            },
            status=status.HTTP_201_CREATED
        )


# LIST AND CREATE EVENTS
class EventListView(generics.ListCreateAPIView):

    queryset = Event.objects.filter(
        date_time__gte=timezone.now()
    ).order_by('date_time')

    serializer_class = EventSerializer

    def get_permissions(self):

        if self.request.method == 'POST':
            return [IsAdminUser()]

        return [AllowAny()]


# SEARCH AND FILTER EVENTS
class EventSearchView(generics.ListAPIView):

    serializer_class = EventSerializer
    permission_classes = [AllowAny]

    def list(self, request, *args, **kwargs):
        params = request.query_params
        start_date = params.get('start_date') or params.get('date_from')
        end_date = params.get('end_date') or params.get('date_to')

        parsed_start_date = None
        parsed_end_date = None

        if start_date:
            parsed_start_date = parse_date(start_date)

            if parsed_start_date is None:
                return Response(
                    {"error": "Invalid start date. Use YYYY-MM-DD."},
                    status=status.HTTP_400_BAD_REQUEST
                )

        if end_date:
            parsed_end_date = parse_date(end_date)

            if parsed_end_date is None:
                return Response(
                    {"error": "Invalid end date. Use YYYY-MM-DD."},
                    status=status.HTTP_400_BAD_REQUEST
                )

        if start_date and end_date:
            if parsed_start_date > parsed_end_date:
                return Response(
                    {"error": "Start date cannot be after end date."},
                    status=status.HTTP_400_BAD_REQUEST
                )

        return super().list(request, *args, **kwargs)

    def get_queryset(self):

        queryset = Event.objects.filter(
            date_time__gte=timezone.now()
        ).order_by('date_time')

        params = self.request.query_params

        name = params.get('name')
        venue = params.get('venue')
        category = params.get('category')

        search_date = params.get('date')

        start_date = (
            params.get('start_date')
            or params.get('date_from')
        )

        end_date = (
            params.get('end_date')
            or params.get('date_to')
        )

        min_price = params.get('min_price')
        max_price = params.get('max_price')

        # Search by event name
        if name:
            queryset = queryset.filter(
                name__icontains=name
            )

        # Search by venue
        if venue:
            queryset = queryset.filter(
                venue__icontains=venue
            )

        # Search by category
        if category:
            queryset = queryset.filter(
                category__icontains=category
            )

        # Search by exact date
        if search_date:

            parsed_date = parse_date(search_date)

            if parsed_date is None:
                return queryset.none()

            queryset = queryset.filter(
                date_time__date=parsed_date
            )

        # Search from a starting date
        if start_date:

            parsed_start_date = parse_date(start_date)

            if parsed_start_date is None:
                return queryset.none()

            queryset = queryset.filter(
                date_time__date__gte=parsed_start_date
            )

        # Search until an ending date (inclusive)
        if end_date:

            parsed_end_date = parse_date(end_date)

            if parsed_end_date is None:
                return queryset.none()

            queryset = queryset.filter(
                date_time__date__lte=parsed_end_date
            )

        # Search by minimum ticket price
        if min_price:

            try:
                minimum = Decimal(min_price)

                if not minimum.is_finite() or minimum < 0:
                    return queryset.none()

                queryset = queryset.filter(
                    ticket_price__gte=minimum
                )

            except InvalidOperation:
                return queryset.none()

        # Search by maximum ticket price
        if max_price:

            try:
                maximum = Decimal(max_price)

                if not maximum.is_finite() or maximum < 0:
                    return queryset.none()

                queryset = queryset.filter(
                    ticket_price__lte=maximum
                )

            except InvalidOperation:
                return queryset.none()

        # Reject minimum price greater than maximum price
        if min_price and max_price:

            if minimum > maximum:
                return queryset.none()

        return queryset


# UPDATE AND DELETE EVENTS
class EventDetailView(generics.RetrieveUpdateDestroyAPIView):

    queryset = Event.objects.all()
    serializer_class = EventSerializer
    permission_classes = [IsAdminUser]


# ADD SEATS TO AN EVENT
class AddSeatsView(APIView):

    permission_classes = [IsAdminUser]

    def post(self, request, pk):

        event = get_object_or_404(Event, pk=pk)

        seats = request.data.get('seats')

        if (
            not isinstance(seats, int)
            or isinstance(seats, bool)
            or seats < 1
        ):
            return Response(
                {"error": "Seats must be a positive integer"},
                status=status.HTTP_400_BAD_REQUEST
            )

        event.available_seats += seats
        event.save()

        return Response(
            {
                "message": "Seats added successfully",
                "available_seats": event.available_seats
            },
            status=status.HTTP_200_OK
        )


# BOOK EVENT TICKETS
class TicketBookingView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request, pk):

        tickets = request.data.get('tickets')

        if (
            not isinstance(tickets, int)
            or isinstance(tickets, bool)
            or tickets < 1
        ):
            return Response(
                {"error": "Tickets must be a positive integer"},
                status=status.HTTP_400_BAD_REQUEST
            )

        with transaction.atomic():

            event = get_object_or_404(
                Event.objects.select_for_update(),
                pk=pk
            )

            if event.date_time <= timezone.now():

                return Response(
                    {"error": "Cannot book past events"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            if tickets > event.available_seats:

                return Response(
                    {"error": "Not enough seats available"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            total_price = event.ticket_price * tickets

            booking = Booking.objects.create(
                user=request.user,
                event=event,
                tickets=tickets,
                total_price=total_price
            )

            event.available_seats -= tickets
            event.save()

        return Response(
            {
                "message": "Tickets booked successfully",
                "booking_id": booking.id,
                "tickets": booking.tickets,
                "total_price": str(booking.total_price),
                "status": booking.status
            },
            status=status.HTTP_201_CREATED
        )


# VIEW MY BOOKINGS
class MyBookingsView(generics.ListAPIView):

    serializer_class = BookingSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):

        return Booking.objects.filter(
            user=self.request.user
        ).order_by('-booking_date')


# CANCEL A BOOKING
class CancelBookingView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request, pk):

        with transaction.atomic():

            booking = get_object_or_404(
                Booking.objects.select_for_update(),
                pk=pk,
                user=request.user
            )

            if booking.status == 'cancelled':

                return Response(
                    {"error": "Booking already cancelled"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            if booking.event.date_time <= timezone.now():

                return Response(
                    {"error": "Cannot cancel after event has started"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            booking.status = 'cancelled'
            booking.save()

            event = Event.objects.select_for_update().get(
                pk=booking.event_id
            )

            event.available_seats += booking.tickets
            event.save()

        return Response(
            {"message": "Booking cancelled successfully"},
            status=status.HTTP_200_OK
        )
