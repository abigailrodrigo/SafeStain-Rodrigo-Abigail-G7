import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from accounts.models import DiaryEntry, Product


class Command(BaseCommand):
    help = "Create or verify the environment-configured demo accounts and sample data."

    def _required(self, key):
        value = os.getenv(key, "").strip()
        if not value:
            raise CommandError(f"Set {key} in the hosting environment before seeding demo data.")
        return value

    @transaction.atomic
    def handle(self, *args, **options):
        User = get_user_model()
        admin_username = self._required("DEMO_ADMIN_USERNAME")
        admin_email = self._required("DEMO_ADMIN_EMAIL")
        admin_password = self._required("DEMO_ADMIN_PASSWORD")
        user_username = self._required("DEMO_USER_USERNAME")
        user_email = self._required("DEMO_USER_EMAIL")
        user_password = self._required("DEMO_USER_PASSWORD")

        demo_accounts = [
            {
                "username": admin_username,
                "email": admin_email,
                "password": admin_password,
                "role": User.Role.ADMIN,
                "skin_type": "Combination",
                "skin_triggers": "fragrance",
            },
            {
                "username": user_username,
                "email": user_email,
                "password": user_password,
                "role": User.Role.USER,
                "skin_type": "Combination",
                "skin_triggers": "fragrance",
            },
        ]

        created_accounts = []
        for account in demo_accounts:
            username = account.pop("username")
            password = account.pop("password")
            account_user, created = User.objects.get_or_create(
                username=username,
                defaults=account,
            )
            if created:
                account_user.set_password(password)
                account_user.save(update_fields=["password"])
                created_accounts.append(username)
            elif account_user.role != account["role"]:
                raise CommandError(
                    f"The configured demo username {username!r} already exists with a different role."
                )

        demo_user = User.objects.get(username=user_username)
        for rating in ("Happy", "Okay", "Sad"):
            if not DiaryEntry.objects.filter(user=demo_user, skin_rating=rating).exists():
                DiaryEntry.objects.create(user=demo_user, skin_rating=rating)

        sample_products = [
            {
                "name": "Daily Hydration Cream",
                "brand": "SafeStain Sample",
                "ingredients": "Water, glycerin, caprylic/capric triglyceride",
                "safety_result": "Green",
            },
            {
                "name": "Soft Cleanser",
                "brand": "SafeStain Sample",
                "ingredients": "Water, cocamidopropyl betaine, fragrance",
                "safety_result": "Yellow",
            },
            {
                "name": "Citrus Face Wash",
                "brand": "SafeStain Sample",
                "ingredients": "Water, limonene, fragrance",
                "safety_result": "Red",
            },
        ]
        for product in sample_products:
            Product.objects.get_or_create(
                name=product["name"],
                brand=product["brand"],
                defaults={
                    "ingredients": product["ingredients"],
                    "safety_result": product["safety_result"],
                },
            )

        if created_accounts:
            self.stdout.write(
                self.style.SUCCESS(
                    f"Created {len(created_accounts)} environment-configured demo account(s); sample records are ready."
                )
            )
        else:
            self.stdout.write(self.style.SUCCESS("Demo accounts and sample records are ready."))
