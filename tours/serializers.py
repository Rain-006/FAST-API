from django.utils import timezone
from rest_framework import serializers
from .models import Category, Tour, Booking


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name"]


class TourSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)

    class Meta:
        model = Tour
        fields = ["id", "title", "category", "category_name", "price", "starts_at", "seats"]


class BookingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Booking
        fields = ["id", "tour", "customer", "created_at"]
        read_only_fields = ["created_at"]
        validators = []  # свои сообщения ниже

    def validate_customer(self, value):
        value = value.strip()
        if len(value) < 2:
            raise serializers.ValidationError("Имя слишком короткое")
        return value

    def validate(self, attrs):
        tour = attrs["tour"]
        if tour.starts_at <= timezone.now():
            raise serializers.ValidationError("Тур уже начался или прошёл")
        if Booking.objects.filter(tour=tour, customer=attrs["customer"]).exists():
            raise serializers.ValidationError("Вы уже купили этот тур на эту дату и время")
        if tour.bookings.count() >= tour.seats:
            raise serializers.ValidationError("Нет свободных мест")
        return attrs
