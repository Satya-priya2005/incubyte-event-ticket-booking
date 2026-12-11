
from django.test import TestCase
from django.apps import apps
from django.utils import timezone
from datetime import timedelta
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken


class EventModelTests(TestCase):

    def test_event_code_must_be_unique(self):
        models = list(apps.get_app_config("events").get_models())

        event_model = next(
            (model for model in models if model.__name__ == "Event"),
            None
        )

        self.assertIsNotNone(event_model)

        if event_model:
            self.assertTrue(
                event_model._meta.get_field("event_code").unique
            )


class RegistrationAPITests(APITestCase):

    def test_user_can_register(self):
        response = self.client.post(
            "/api/auth/register",
            {
                "username": "testuser",
                "email": "test@example.com",
                "password": "TestPass123!",
            },
            format="json"
        )

        self.assertEqual(response.status_code, 201)

        User = get_user_model()
        self.assertTrue(
            User.objects.filter(username="testuser").exists()
        )

    def test_user_can_login(self):
        User = get_user_model()

        User.objects.create_user(
            username="loginuser",
            email="login@example.com",
            password="TestPass123!"
        )

        response = self.client.post(
            "/api/auth/login",
            {
                "username": "loginuser",
                "password": "TestPass123!",
            },
            format="json"
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)


class BookingModelTests(TestCase):

    def test_booking_model_exists(self):
        models = list(apps.get_app_config("events").get_models())

        booking_model = next(
            (model for model in models if model.__name__ == "Booking"),
            None
        )

        self.assertIsNotNone(booking_model)


class EventListAPITests(APITestCase):

    def test_user_can_view_upcoming_events(self):
        Event = apps.get_model("events", "Event")

        Event.objects.create(
            event_code="EVT001",
            name="Python Workshop",
            venue="Guntur",
            category="Technology",
            date_time=timezone.now() + timedelta(days=5),
            ticket_price=500,
            available_seats=100
        )

        response = self.client.get("/api/events")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)


class EventSearchAPITests(APITestCase):

    def setUp(self):
        Event = apps.get_model("events", "Event")

        self.event_date = timezone.now().date() + timedelta(days=5)

        Event.objects.create(
            event_code="EVT002",
            name="Python Workshop",
            venue="Guntur",
            category="Technology",
            date_time=timezone.now() + timedelta(days=5),
            ticket_price=500,
            available_seats=100
        )

        Event.objects.create(
            event_code="EVT003",
            name="Music Concert",
            venue="Hyderabad",
            category="Music",
            date_time=timezone.now() + timedelta(days=10),
            ticket_price=1000,
            available_seats=200
        )

    def test_user_can_search_events_by_name(self):
        response = self.client.get(
            "/api/events/search?name=Python"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["name"], "Python Workshop")

    def test_user_can_search_events_by_venue(self):
        response = self.client.get(
            "/api/events/search?venue=Guntur"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["venue"], "Guntur")

    def test_user_can_search_events_by_category(self):
        response = self.client.get(
            "/api/events/search?category=Technology"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["category"], "Technology")

    def test_user_can_search_events_by_date(self):
        response = self.client.get(
            f"/api/events/search?date={self.event_date}"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["name"], "Python Workshop")

    def test_user_can_search_events_by_minimum_price(self):
        response = self.client.get(
            "/api/events/search?min_price=800"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["name"], "Music Concert")

    def test_user_can_search_events_by_maximum_price(self):
        response = self.client.get(
            "/api/events/search?max_price=600"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["name"], "Python Workshop")

    # DATE-RANGE TESTS

    def test_user_can_search_events_by_start_date(self):
        start_date = self.event_date + timedelta(days=1)

        response = self.client.get(
            f"/api/events/search?start_date={start_date}"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["name"], "Music Concert")

    def test_user_can_search_events_by_end_date(self):
        response = self.client.get(
            f"/api/events/search?end_date={self.event_date}"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]["name"], "Python Workshop")

    def test_user_can_search_events_between_two_dates(self):
        end_date = self.event_date + timedelta(days=5)

        response = self.client.get(
            f"/api/events/search?start_date={self.event_date}&end_date={end_date}"
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 2)

    def test_search_rejects_invalid_date_range(self):
        start_date = self.event_date + timedelta(days=6)

        response = self.client.get(
            f"/api/events/search?start_date={start_date}&end_date={self.event_date}"
        )

        self.assertEqual(response.status_code, 400)
   

     
    def test_search_rejects_invalid_start_date(self):
        response = self.client.get(
            "/api/events/search?start_date=invalid-date"
        )

        self.assertEqual(response.status_code, 400)


class EventCreateAPITests(APITestCase):

    def test_admin_can_create_event(self):
        User = get_user_model()

        admin = User.objects.create_user(
            username="adminuser",
            password="AdminPass123!",
            is_staff=True
        )

        token = RefreshToken.for_user(admin).access_token

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {token}"
        )

        response = self.client.post(
            "/api/events",
            {
                "event_code": "EVT004",
                "name": "Python Conference",
                "venue": "Guntur",
                "category": "Technology",
                "date_time": (
                    timezone.now() + timedelta(days=10)
                ).isoformat(),
                "ticket_price": "500.00",
                "available_seats": 100
            },
            format="json"
        )

        self.assertEqual(response.status_code, 201)


class EventUpdateAPITests(APITestCase):

    def test_admin_can_update_event(self):
        User = get_user_model()
        Event = apps.get_model("events", "Event")

        admin = User.objects.create_user(
            username="updateadmin",
            password="AdminPass123!",
            is_staff=True
        )

        event = Event.objects.create(
            event_code="EVT005",
            name="Old Workshop",
            venue="Guntur",
            category="Technology",
            date_time=timezone.now() + timedelta(days=10),
            ticket_price=500,
            available_seats=100
        )

        token = RefreshToken.for_user(admin).access_token

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {token}"
        )

        response = self.client.put(
            f"/api/events/{event.id}",
            {
                "event_code": "EVT005",
                "name": "New Workshop",
                "venue": "Hyderabad",
                "category": "Technology",
                "date_time": (
                    timezone.now() + timedelta(days=10)
                ).isoformat(),
                "ticket_price": "600.00",
                "available_seats": 100
            },
            format="json"
        )

        self.assertEqual(response.status_code, 200)


class EventDeleteAPITests(APITestCase):

    def test_admin_can_delete_event(self):
        User = get_user_model()
        Event = apps.get_model("events", "Event")

        admin = User.objects.create_user(
            username="deleteadmin",
            password="AdminPass123!",
            is_staff=True
        )

        event = Event.objects.create(
            event_code="EVT006",
            name="Delete Workshop",
            venue="Guntur",
            category="Technology",
            date_time=timezone.now() + timedelta(days=10),
            ticket_price=500,
            available_seats=100
        )

        token = RefreshToken.for_user(admin).access_token

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {token}"
        )

        response = self.client.delete(
            f"/api/events/{event.id}"
        )

        self.assertEqual(response.status_code, 204)
        self.assertFalse(
            Event.objects.filter(id=event.id).exists()
        )


class AddSeatsAPITests(APITestCase):

    def test_admin_can_add_seats(self):
        User = get_user_model()
        Event = apps.get_model("events", "Event")

        admin = User.objects.create_user(
            username="seatsadmin",
            password="AdminPass123!",
            is_staff=True
        )

        event = Event.objects.create(
            event_code="EVT007",
            name="Python Seminar",
            venue="Guntur",
            category="Technology",
            date_time=timezone.now() + timedelta(days=10),
            ticket_price=500,
            available_seats=100
        )

        token = RefreshToken.for_user(admin).access_token

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {token}"
        )

        response = self.client.post(
            f"/api/events/{event.id}/add-seats",
            {"seats": 50},
            format="json"
        )

        self.assertEqual(response.status_code, 200)

        event.refresh_from_db()
        self.assertEqual(event.available_seats, 150)


class TicketBookingAPITests(APITestCase):

    def setUp(self):
        User = get_user_model()
        Event = apps.get_model("events", "Event")

        self.user = User.objects.create_user(
            username="bookinguser",
            password="TestPass123!"
        )

        self.event = Event.objects.create(
            event_code="EVT008",
            name="Python Training",
            venue="Guntur",
            category="Technology",
            date_time=timezone.now() + timedelta(days=10),
            ticket_price=500,
            available_seats=100
        )

        token = RefreshToken.for_user(self.user).access_token

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {token}"
        )

    def test_user_can_book_tickets(self):

        response = self.client.post(
            f"/api/events/{self.event.id}/book",
            {"tickets": 2},
            format="json"
        )

        self.assertEqual(response.status_code, 201)

        self.event.refresh_from_db()
        self.assertEqual(self.event.available_seats, 98)

    # NEW BOOKING RESTRICTION TESTS

    def test_user_cannot_book_sold_out_event(self):
        self.event.available_seats = 0
        self.event.save()

        response = self.client.post(
            f"/api/events/{self.event.id}/book",
            {"tickets": 1},
            format="json"
        )

        self.assertEqual(response.status_code, 400)

        self.event.refresh_from_db()
        self.assertEqual(self.event.available_seats, 0)

    def test_user_cannot_book_past_event(self):
        self.event.date_time = timezone.now() - timedelta(days=1)
        self.event.save()

        response = self.client.post(
            f"/api/events/{self.event.id}/book",
            {"tickets": 1},
            format="json"
        )

        self.assertEqual(response.status_code, 400)

        self.event.refresh_from_db()
        self.assertEqual(self.event.available_seats, 100)

    def test_user_cannot_book_more_tickets_than_available(self):
        self.event.available_seats = 1
        self.event.save()

        response = self.client.post(
            f"/api/events/{self.event.id}/book",
            {"tickets": 2},
            format="json"
        )

        self.assertEqual(response.status_code, 400)

        self.event.refresh_from_db()
        self.assertEqual(self.event.available_seats, 1)


class MyBookingsAPITests(APITestCase):

    def test_user_can_view_own_bookings(self):
        User = get_user_model()
        Event = apps.get_model("events", "Event")
        Booking = apps.get_model("events", "Booking")

        user = User.objects.create_user(
            username="mybookinguser",
            password="TestPass123!"
        )

        event = Event.objects.create(
            event_code="EVT009",
            name="Python Workshop",
            venue="Guntur",
            category="Technology",
            date_time=timezone.now() + timedelta(days=10),
            ticket_price=500,
            available_seats=100
        )

        Booking.objects.create(
            user=user,
            event=event,
            tickets=2,
            total_price=1000
        )

        token = RefreshToken.for_user(user).access_token

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {token}"
        )

        response = self.client.get("/api/bookings/me")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data), 1)


class CancelBookingAPITests(APITestCase):

    def test_user_can_cancel_own_booking(self):
        User = get_user_model()
        Event = apps.get_model("events", "Event")
        Booking = apps.get_model("events", "Booking")

        user = User.objects.create_user(
            username="canceluser",
            password="TestPass123!"
        )

        event = Event.objects.create(
            event_code="EVT010",
            name="Python Bootcamp",
            venue="Guntur",
            category="Technology",
            date_time=timezone.now() + timedelta(days=10),
            ticket_price=500,
            available_seats=98
        )

        booking = Booking.objects.create(
            user=user,
            event=event,
            tickets=2,
            total_price=1000,
            status="confirmed"
        )

        token = RefreshToken.for_user(user).access_token

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {token}"
        )

        response = self.client.post(
            f"/api/bookings/{booking.id}/cancel"
        )

        self.assertEqual(response.status_code, 200)

        booking.refresh_from_db()
        event.refresh_from_db()

        self.assertEqual(booking.status, "cancelled")
        self.assertEqual(event.available_seats, 100)
