from django.db import models


class Category(models.Model):
    name = models.CharField("Название", max_length=100, unique=True)  # конный, пеший, мото

    def __str__(self):
        return self.name


class Tour(models.Model):
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="tours")
    title = models.CharField(max_length=200)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    starts_at = models.DateTimeField()
    seats = models.PositiveIntegerField(default=10)

    class Meta:
        ordering = ["starts_at"]

    def __str__(self):
        return self.title


class Booking(models.Model):
    tour = models.ForeignKey(Tour, on_delete=models.CASCADE, related_name="bookings")
    customer = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [models.UniqueConstraint(fields=["tour", "customer"], name="one_booking_per_tour")]

    def __str__(self):
        return f"{self.customer} → {self.tour}"
