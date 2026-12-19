from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Count, F, Q


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True)

    def __str__(self):
        return self.name


class EventQuerySet(models.QuerySet):
    def with_details(self):
        return self.select_related("category", "organizer").prefetch_related("attendees")

    def active(self):
        return self.filter(is_active=True)

    def affordable_or_web(self):
        return self.filter(Q(price__lt=Decimal("50.00")) | Q(category__slug="web-dev"))

    def over_capacity(self):
        return self.annotate(registered=Count("attendees")).filter(
            registered__gt=F("max_capacity")
        )


class Event(models.Model):
    title = models.CharField(max_length=180)
    description = models.TextField(blank=True)
    starts_at = models.DateTimeField(db_index=True)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="events")
    organizer = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="organized_events"
    )
    attendees = models.ManyToManyField(
        settings.AUTH_USER_MODEL, blank=True, related_name="attending_events"
    )
    price = models.DecimalField(max_digits=9, decimal_places=2, validators=[MinValueValidator(0)])
    max_capacity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    is_active = models.BooleanField(default=True)
    objects = EventQuerySet.as_manager()

    class Meta:
        ordering = ("starts_at", "pk")

    def __str__(self):
        return self.title
