import secrets
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from accounts.models import User
from events.models import Category, Event


class Command(BaseCommand):
    help = "Create local example events and print the organizer password once."

    @transaction.atomic
    def handle(self, *args, **options):
        email = "organizer@example.test"
        organizer = User.objects.filter(email=email).first()
        if organizer is None:
            password = secrets.token_urlsafe(18)
            organizer = User.objects.create_user(email, password, first_name="Demo", last_name="Host")
            self.stdout.write(f"Local login: {email}  Password: {password}")

        web, _ = Category.objects.get_or_create(slug="web-dev", defaults={"name": "Web Development"})
        data, _ = Category.objects.get_or_create(slug="data", defaults={"name": "Data Science"})
        guests = []
        for number in (1, 2):
            guest_email = f"guest{number}@example.test"
            guest = User.objects.filter(email=guest_email).first() or User.objects.create_user(guest_email)
            guests.append(guest)

        for day, (title, category, price, capacity) in enumerate([
            ("Django APIs", web, "80.00", 1),
            ("SQL Basics", data, "49.99", 2),
            ("Data Pipelines", data, "50.00", 10),
        ], start=1):
            event, created = Event.objects.get_or_create(
                title=title, organizer=organizer,
                defaults=dict(category=category, price=price, max_capacity=capacity,
                              starts_at=timezone.now() + timedelta(days=day)),
            )
            if created:
                event.attendees.set(guests)
        self.stdout.write("Demo events ready.")
