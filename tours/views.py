from rest_framework import viewsets, mixins
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Category, Tour, Booking
from .serializers import CategorySerializer, TourSerializer, BookingSerializer
from .services import fetch_weather, WeatherServiceError
from .errors import BadGateway


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


class TourViewSet(viewsets.ReadOnlyModelViewSet):
    """LIST: GET /api/tours/ (?category=<id>) · DETAIL: GET /api/tours/<id>/"""
    serializer_class = TourSerializer

    def get_queryset(self):
        qs = Tour.objects.select_related("category")
        category = self.request.query_params.get("category")
        return qs.filter(category_id=category) if category else qs

    @action(detail=True, methods=["get"])
    def weather(self, request, pk=None):
        self.get_object()
        try:
            return Response(fetch_weather())
        except WeatherServiceError as exc:
            raise BadGateway(f"Сервис погоды недоступен: {exc}")


class BookingViewSet(mixins.CreateModelMixin, mixins.ListModelMixin,
                     mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    queryset = Booking.objects.select_related("tour")
    serializer_class = BookingSerializer
