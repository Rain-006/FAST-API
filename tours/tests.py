"""Позитивные и негативные тесты. Отчёт: pytest → docs/test_report.html"""
from datetime import timedelta
from unittest import mock
import pytest
from django.utils import timezone
from rest_framework.test import APIClient
from tours.models import Category, Tour, Booking
from tours.services import WeatherServiceError

pytestmark = pytest.mark.django_db


@pytest.fixture
def client():
    return APIClient(raise_request_exception=False)


@pytest.fixture
def category():
    return Category.objects.create(name="конный")


@pytest.fixture
def tour(category):
    return Tour.objects.create(category=category, title="Джайлоо Сон-Куль", price="5000",
                               starts_at=timezone.now() + timedelta(days=3), seats=2)


# ---------- ПОЗИТИВНЫЕ ----------
def test_categories_list_200(client, category):
    r = client.get("/api/categories/")
    assert r.status_code == 200 and len(r.json()) == 1


def test_tours_list_200(client, tour):
    r = client.get("/api/tours/")
    assert r.status_code == 200
    assert r.json()[0]["title"] == "Джайлоо Сон-Куль"


def test_tours_list_filter_by_category(client, tour):
    other = Category.objects.create(name="пеший")
    Tour.objects.create(category=other, title="Ала-Арча", price="1000",
                        starts_at=timezone.now() + timedelta(days=1))
    r = client.get(f"/api/tours/?category={tour.category_id}")
    assert [t["title"] for t in r.json()] == ["Джайлоо Сон-Куль"]


def test_tour_detail_200(client, tour):
    r = client.get(f"/api/tours/{tour.id}/")
    assert r.status_code == 200 and r.json()["category_name"] == "конный"


def test_booking_create_201(client, tour):
    r = client.post("/api/bookings/", {"tour": tour.id, "customer": "Азамат"}, format="json")
    assert r.status_code == 201 and Booking.objects.count() == 1


def test_booking_list_and_detail_200(client, tour):
    b = Booking.objects.create(tour=tour, customer="Айдай")
    assert client.get("/api/bookings/").status_code == 200
    assert client.get(f"/api/bookings/{b.id}/").json()["customer"] == "Айдай"


def test_weather_200(client, tour):
    with mock.patch("tours.views.fetch_weather", return_value={"city": "Bishkek", "temp_c": "12"}):
        r = client.get(f"/api/tours/{tour.id}/weather/")
    assert r.status_code == 200 and r.json()["temp_c"] == "12"


# ---------- НЕГАТИВНЫЕ ----------
def test_tour_detail_404(client):
    r = client.get("/api/tours/9999/")
    assert r.status_code == 404 and r.json()["error"] == "http_404"


def test_unknown_url_404(client):
    r = client.get("/api/nope/")
    assert r.status_code == 404 and r.json()["error"] == "http_404"


def test_booking_detail_404(client):
    assert client.get("/api/bookings/9999/").status_code == 404


def test_booking_duplicate_400(client, tour):
    Booking.objects.create(tour=tour, customer="Азамат")
    r = client.post("/api/bookings/", {"tour": tour.id, "customer": "Азамат"}, format="json")
    assert r.status_code == 400 and Booking.objects.count() == 1


def test_booking_unknown_tour_400(client):
    r = client.post("/api/bookings/", {"tour": 999, "customer": "Азамат"}, format="json")
    assert r.status_code == 400


def test_booking_empty_body_400(client):
    r = client.post("/api/bookings/", {}, format="json")
    assert r.status_code == 400 and "customer" in r.json()["detail"]


def test_booking_short_name_400(client, tour):
    r = client.post("/api/bookings/", {"tour": tour.id, "customer": " A "}, format="json")
    assert r.status_code == 400


def test_booking_past_tour_400(client, category):
    old = Tour.objects.create(category=category, title="Старый", price="1",
                              starts_at=timezone.now() - timedelta(days=1))
    r = client.post("/api/bookings/", {"tour": old.id, "customer": "Азамат"}, format="json")
    assert r.status_code == 400


def test_booking_no_seats_400(client, tour):
    Booking.objects.create(tour=tour, customer="Один")
    Booking.objects.create(tour=tour, customer="Два")
    r = client.post("/api/bookings/", {"tour": tour.id, "customer": "Три"}, format="json")
    assert r.status_code == 400


def test_booking_put_not_allowed_405(client, tour):
    b = Booking.objects.create(tour=tour, customer="Айдай")
    assert client.put(f"/api/bookings/{b.id}/", {}, format="json").status_code == 405


def test_weather_502_when_external_service_down(client, tour):
    with mock.patch("tours.views.fetch_weather", side_effect=WeatherServiceError("timeout")):
        r = client.get(f"/api/tours/{tour.id}/weather/")
    assert r.status_code == 502 and r.json()["error"] == "bad_gateway"


def test_weather_404_unknown_tour(client):
    assert client.get("/api/tours/9999/weather/").status_code == 404


def test_unexpected_exception_500(client, tour):
    with mock.patch("tours.views.fetch_weather", side_effect=RuntimeError("boom")):
        r = client.get(f"/api/tours/{tour.id}/weather/")
    assert r.status_code == 500 and r.json()["error"] == "server_error"
