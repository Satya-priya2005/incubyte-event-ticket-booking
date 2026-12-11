from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Event, Booking
class RegisterSerializer(serializers.ModelSerializer):

    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password']

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password']
        )
        return user


class EventSerializer(serializers.ModelSerializer):

    class Meta:
        model = Event
        fields = '__all__'

class BookingSerializer(serializers.ModelSerializer):

    event = EventSerializer(read_only=True)

    class Meta:
        model = Booking
        fields = [
            'id',
            'event',
            'tickets',
            'total_price',
            'booking_date',
            'status'
        ]