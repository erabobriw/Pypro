"""Management command to seed the GuideMatch catalog into SQLite."""

from django.core.management.base import BaseCommand

from guidematch.seed_data import seed_catalog


class Command(BaseCommand):
    help = "Populate GuideMatch regions, guides, tours, and stops."

    def handle(self, *args, **options) -> None:
        regions_n, guides_n, tours_n = seed_catalog()
        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded {regions_n} regions, {guides_n} guides, {tours_n} tours."
            )
        )
