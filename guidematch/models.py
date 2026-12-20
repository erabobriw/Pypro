"""Database models for GuideMatch tours, guides, regions, stops, and escrow bookings."""

import uuid

from django.db import models


def pick_lang(obj: object, prefix: str, lang: str) -> str:
    """Return a localized field value (`<prefix>_<lang>`) with fallback to Kazakh."""
    code = lang if lang in ("kk", "ru", "en") else "kk"
    return getattr(obj, f"{prefix}_{code}", "") or getattr(obj, f"{prefix}_kk", "")


class Region(models.Model):
    """Kazakhstan tourism region."""

    slug = models.SlugField(max_length=32, primary_key=True)
    name_kk = models.CharField(max_length=120)
    name_ru = models.CharField(max_length=120)
    name_en = models.CharField(max_length=120)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "slug"]

    def name(self, lang: str = "kk") -> str:
        return pick_lang(self, "name", lang)

    def __str__(self) -> str:
        return self.name_ru or self.slug


class Guide(models.Model):
    """Local village or mountain guide."""

    slug = models.SlugField(max_length=40, primary_key=True)
    name = models.CharField(max_length=120)
    village_kk = models.CharField(max_length=120)
    village_ru = models.CharField(max_length=120)
    village_en = models.CharField(max_length=120)
    region = models.ForeignKey(Region, on_delete=models.PROTECT, related_name="guides")
    bio_kk = models.TextField()
    bio_ru = models.TextField()
    bio_en = models.TextField()
    years = models.PositiveIntegerField(default=1)
    languages = models.JSONField(default=list)
    verified = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "slug"]

    def village(self, lang: str = "kk") -> str:
        return pick_lang(self, "village", lang)

    def bio(self, lang: str = "kk") -> str:
        return pick_lang(self, "bio", lang)

    def __str__(self) -> str:
        return self.name


class Tour(models.Model):
    """Guided tour across Kazakhstan with route geometry and stops."""

    DIFFICULTY_CHOICES = [
        ("easy", "Easy"),
        ("moderate", "Moderate"),
        ("hard", "Hard"),
    ]
    TRANSPORT_CHOICES = [
        ("car", "Car"),
        ("suv", "4x4"),
        ("bus", "Bus"),
        ("horse", "Horse"),
        ("mixed", "Mixed"),
        ("hike", "Hike"),
    ]

    slug = models.SlugField(max_length=48, primary_key=True)
    region = models.ForeignKey(Region, on_delete=models.PROTECT, related_name="tours")
    guide = models.ForeignKey(Guide, on_delete=models.PROTECT, related_name="tours")
    origin_id = models.CharField(max_length=32, blank=True, default="")
    title_kk = models.CharField(max_length=200)
    title_ru = models.CharField(max_length=200)
    title_en = models.CharField(max_length=200)
    summary_kk = models.TextField()
    summary_ru = models.TextField()
    summary_en = models.TextField()
    days = models.PositiveIntegerField(default=1)
    price_kzt = models.PositiveIntegerField()
    difficulty = models.CharField(max_length=16, choices=DIFFICULTY_CHOICES, default="easy")
    transport = models.CharField(max_length=16, choices=TRANSPORT_CHOICES, default="car")
    meeting_kk = models.CharField(max_length=200)
    meeting_ru = models.CharField(max_length=200)
    meeting_en = models.CharField(max_length=200)
    includes_json = models.JSONField(default=list)
    image = models.CharField(max_length=160)
    lat = models.FloatField()
    lng = models.FloatField()
    route_json = models.JSONField(default=list)
    is_featured = models.BooleanField(default=False)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "slug"]

    def title(self, lang: str = "kk") -> str:
        return pick_lang(self, "title", lang)

    def summary(self, lang: str = "kk") -> str:
        return pick_lang(self, "summary", lang)

    def meeting(self, lang: str = "kk") -> str:
        return pick_lang(self, "meeting", lang)

    def includes(self, lang: str = "kk") -> list[str]:
        code = lang if lang in ("kk", "ru", "en") else "kk"
        return [item.get(code) or item.get("kk", "") for item in (self.includes_json or [])]

    def __str__(self) -> str:
        return self.title_ru or self.slug


class Stop(models.Model):
    """Named waypoint along a tour route."""

    tour = models.ForeignKey(Tour, on_delete=models.CASCADE, related_name="stops")
    order = models.PositiveIntegerField(default=0)
    name_kk = models.CharField(max_length=120)
    name_ru = models.CharField(max_length=120)
    name_en = models.CharField(max_length=120)
    lat = models.FloatField()
    lng = models.FloatField()
    is_night = models.BooleanField(default=False)

    class Meta:
        ordering = ["tour", "order", "id"]

    def name(self, lang: str = "kk") -> str:
        return pick_lang(self, "name", lang)

    def __str__(self) -> str:
        return f"{self.tour_id} #{self.order}: {self.name_ru}"


class Booking(models.Model):
    """Demo escrow booking stored per visitor session."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    session_key = models.CharField(max_length=64, db_index=True)
    tour = models.ForeignKey(Tour, on_delete=models.CASCADE, related_name="bookings")
    departure_date = models.DateField()
    people = models.PositiveIntegerField()
    pay_kzt = models.PositiveIntegerField()
    fee_kzt = models.PositiveIntegerField()
    payout_kzt = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.tour_id} ({self.departure_date}, {self.people}p)"
