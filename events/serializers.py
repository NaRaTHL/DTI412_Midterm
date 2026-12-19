from rest_framework import serializers

from .models import Category, Event


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ("id", "name", "slug")


class EventSerializer(serializers.ModelSerializer):
    category = serializers.SlugRelatedField(slug_field="slug", queryset=Category.objects.all())
    category_name = serializers.CharField(source="category.name", read_only=True)
    organizer_name = serializers.CharField(source="organizer.get_full_name", read_only=True)
    registered_count = serializers.IntegerField(source="attendees.count", read_only=True)

    class Meta:
        model = Event
        fields = (
            "id", "title", "description", "starts_at", "category", "category_name",
            "organizer", "organizer_name", "price", "max_capacity", "registered_count",
            "is_active",
        )
        read_only_fields = ("organizer",)
