from django.db.models import Q
from rest_framework import filters, permissions, viewsets
from rest_framework.exceptions import ValidationError

from .models import Category, Event
from .serializers import CategorySerializer, EventSerializer


class OrganizerOrReadOnly(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        return (
            request.method in permissions.SAFE_METHODS
            or request.user.is_staff
            or obj.organizer_id == request.user.pk
        )


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Category.objects.order_by("name")
    serializer_class = CategorySerializer


class EventViewSet(viewsets.ModelViewSet):
    serializer_class = EventSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly, OrganizerOrReadOnly]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["title", "description"]
    ordering_fields = ["starts_at", "price", "title"]

    def perform_create(self, serializer):
        serializer.save(organizer=self.request.user)

    def get_queryset(self):
        events = Event.objects.with_details()
        user = self.request.user
        if not user.is_authenticated:
            events = events.active()
        elif not user.is_staff:
            events = events.filter(Q(is_active=True) | Q(organizer=user))

        params = self.request.query_params
        if category := params.get("category"):
            events = events.filter(category__slug=category)
        if "is_active" in params:
            value = params["is_active"].lower()
            if value not in ("true", "false"):
                raise ValidationError({"is_active": "Use true or false."})
            events = events.filter(is_active=value == "true")

        report = params.get("report")
        if report == "affordable-or-web":
            return events.affordable_or_web()
        if report == "over-capacity":
            return events.over_capacity()
        if report:
            raise ValidationError({"report": "Use affordable-or-web or over-capacity."})
        return events
