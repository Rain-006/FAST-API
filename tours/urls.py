from rest_framework.routers import DefaultRouter
from .views import CategoryViewSet, TourViewSet, BookingViewSet

router = DefaultRouter()
router.register("categories", CategoryViewSet)
router.register("tours", TourViewSet, basename="tour")
router.register("bookings", BookingViewSet)
urlpatterns = router.urls
