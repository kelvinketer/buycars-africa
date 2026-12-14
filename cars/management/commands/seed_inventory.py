from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from cars.models import Car
from users.models import DealerProfile


User = get_user_model()

DEMO_USERNAME = "buycars_demo_inventory"

# These are illustrative records for interface and workflow testing only.
# They are not genuine vehicles, dealer stock, or market-price quotations.
DEMO_CARS = [
    {
        "make": "Toyota", "model": "Vitz", "year": 2019,
        "price": Decimal("950000"), "mileage": 42000, "engine_cc": 1000,
        "body_type": "Hatchback", "color": "Silver", "fuel_type": "Petrol",
    },
    {
        "make": "Mazda", "model": "Demio", "year": 2020,
        "price": Decimal("1050000"), "mileage": 36500, "engine_cc": 1300,
        "body_type": "Hatchback", "color": "Red", "fuel_type": "Petrol",
    },
    {
        "make": "Honda", "model": "Fit", "year": 2018,
        "price": Decimal("980000"), "mileage": 58000, "engine_cc": 1300,
        "body_type": "Hatchback", "color": "Blue", "fuel_type": "Hybrid",
    },
    {
        "make": "Toyota", "model": "Fielder", "year": 2019,
        "price": Decimal("1750000"), "mileage": 61000, "engine_cc": 1500,
        "body_type": "Wagon", "color": "White", "fuel_type": "Petrol",
    },
    {
        "make": "Subaru", "model": "Forester", "year": 2018,
        "price": Decimal("2650000"), "mileage": 72000, "engine_cc": 2000,
        "body_type": "SUV", "color": "Grey", "fuel_type": "Petrol",
    },
    {
        "make": "Toyota", "model": "Harrier", "year": 2019,
        "price": Decimal("3400000"), "mileage": 64000, "engine_cc": 2000,
        "body_type": "SUV", "color": "Black", "fuel_type": "Petrol",
    },
    {
        "make": "Nissan", "model": "X-Trail", "year": 2018,
        "price": Decimal("2350000"), "mileage": 79000, "engine_cc": 2000,
        "body_type": "SUV", "color": "Pearl White", "fuel_type": "Petrol",
    },
    {
        "make": "Toyota", "model": "Prado TX", "year": 2020,
        "price": Decimal("7500000"), "mileage": 48000, "engine_cc": 2800,
        "body_type": "SUV", "color": "Black", "fuel_type": "Diesel",
    },
    {
        "make": "Isuzu", "model": "D-Max", "year": 2021,
        "price": Decimal("4500000"), "mileage": 39000, "engine_cc": 3000,
        "body_type": "Pickup", "color": "White", "fuel_type": "Diesel",
    },
    {
        "make": "Mercedes-Benz", "model": "C200", "year": 2018,
        "price": Decimal("3500000"), "mileage": 55000, "engine_cc": 1800,
        "body_type": "Sedan", "color": "Silver", "fuel_type": "Petrol",
    },
]


class Command(BaseCommand):
    help = (
        "Create clearly labelled BuyCars Africa demonstration inventory. "
        "Defaults to a dry run; pass --apply to write records."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--apply",
            action="store_true",
            help="Create the demo dealer and missing demo vehicles.",
        )

    def handle(self, *args, **options):
        apply_changes = options["apply"]
        existing_user = User.objects.filter(username=DEMO_USERNAME).first()
        existing_cars = (
            Car.objects.filter(dealer=existing_user).count()
            if existing_user else 0
        )

        self.stdout.write("BuyCars Africa demonstration inventory")
        self.stdout.write("DEMO ONLY — NOT FOR SALE")
        self.stdout.write(f"Vehicles defined: {len(DEMO_CARS)}")
        self.stdout.write(f"Existing vehicles for demo dealer: {existing_cars}")

        if not apply_changes:
            self.stdout.write(
                self.style.WARNING(
                    "Dry run only. No database records were changed. "
                    "Run with --apply to create missing records."
                )
            )
            return

        created_count = 0
        skipped_count = 0

        with transaction.atomic():
            dealer, dealer_created = User.objects.get_or_create(
                username=DEMO_USERNAME,
                defaults={
                    "email": "demo-inventory@buycars.africa",
                    "role": "DEALER",
                    "is_dealer": True,
                    "is_active": True,
                },
            )
            if dealer_created:
                dealer.set_unusable_password()
                dealer.save(update_fields=["password"])
            elif dealer.role != "DEALER" or not dealer.is_dealer:
                raise CommandError(
                    f"Username {DEMO_USERNAME!r} already exists but is not "
                    "the dedicated demo dealer. No records were changed."
                )

            profile, profile_created = DealerProfile.objects.get_or_create(
                user=dealer,
                defaults={
                    "business_name": "BuyCars Africa Demo Inventory — NOT FOR SALE",
                    "city": "NBI",
                    "plan_type": "FREE",
                    "is_verified": False,
                },
            )
            if (
                not profile_created
                and profile.business_name
                != "BuyCars Africa Demo Inventory — NOT FOR SALE"
            ):
                raise CommandError(
                    "The dedicated demo username has a non-demo dealer profile. "
                    "No vehicle records were changed."
                )

            for item in DEMO_CARS:
                defaults = {
                    **item,
                    "dealer": dealer,
                    "condition": "FOREIGN",
                    "transmission": "Automatic",
                    "drive_type": "2WD",
                    "description": (
                        "DEMONSTRATION VEHICLE — NOT FOR SALE. "
                        "This is fictional sample inventory created solely "
                        "to test the BuyCars Africa website and user journeys. "
                        "Specifications, mileage and price are illustrative "
                        "and do not describe an actual vehicle."
                    ),
                    "status": "AVAILABLE",
                    "is_featured": False,
                    "city": "Nairobi",
                    "location": "DEMO ONLY — NOT FOR SALE",
                }
                _, created = Car.objects.get_or_create(
                    dealer=dealer,
                    make__iexact=item["make"],
                    model__iexact=item["model"],
                    year=item["year"],
                    defaults=defaults,
                )
                if created:
                    created_count += 1
                    self.stdout.write(
                        f"Created: {item['year']} {item['make']} {item['model']}"
                    )
                else:
                    skipped_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Complete. Created {created_count}; skipped existing "
                f"{skipped_count}. No existing inventory was deleted."
            )
        )
