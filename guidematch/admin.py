"""Django admin configuration for GuideMatch models."""

from django.contrib import admin

from guidematch.models import Booking, Guide, Region, Stop, Tour


@admin.register(Region)
class RegionAdmin(admin.ModelAdmin):
    list_display = ("slug", "name_kk", "name_ru", "name_en", "order")
    ordering = ("order",)


@admin.register(Guide)
class GuideAdmin(admin.ModelAdmin):
    list_display = ("slug", "name", "region", "years", "verified", "order")
    list_filter = ("region", "verified")
    search_fields = ("name", "village_kk", "village_ru", "village_en")


class StopInline(admin.TabularInline):
    model = Stop
    extra = 1


@admin.register(Tour)
class TourAdmin(admin.ModelAdmin):
    list_display = ("slug", "title_ru", "region", "guide", "days", "price_kzt", "transport", "difficulty", "is_featured")
    list_filter = ("region", "transport", "difficulty", "is_featured")
    search_fields = ("slug", "title_kk", "title_ru", "title_en")
    inlines = [StopInline]


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("id", "tour", "departure_date", "people", "pay_kzt", "fee_kzt", "payout_kzt", "created_at")
    list_filter = ("departure_date", "tour")
    readonly_fields = ("id", "created_at")
