"""Comprehensive test suite for GuideMatch Django conversion."""

from __future__ import annotations

import json
from datetime import date
from unittest.mock import patch

from django.test import TestCase
from django.urls import reverse

from guidematch.geo import match_origin, route_km, seats_left, seed_taken, upcoming_saturdays
from guidematch.i18n_data import day_label, format_kzt, quote
from guidematch.models import Booking, Guide, Region, Tour
from guidematch.osrm import decode6, trace_tour
from guidematch.seed_data import seed_catalog


class CatalogAndHelpersTests(TestCase):
    @classmethod
    def setUpTestData(cls) -> None:
        seed_catalog()

    def test_seed_catalog_counts_and_idempotency(self) -> None:
        self.assertEqual(Region.objects.count(), 6)
        self.assertEqual(Guide.objects.count(), 8)
        self.assertEqual(Tour.objects.count(), 12)
        seed_catalog()
        self.assertEqual(Region.objects.count(), 6)
        self.assertEqual(Guide.objects.count(), 8)
        self.assertEqual(Tour.objects.count(), 12)

    def test_money_and_day_formatting(self) -> None:
        self.assertEqual(quote(32000, 2), {"pay": 64000, "fee": 7680, "payout": 56320})
        self.assertEqual(format_kzt(68000), "68\u00a0000 ₸")
        self.assertEqual(day_label(1, "ru"), "1 день")
        self.assertEqual(day_label(2, "ru"), "2 дня")
        self.assertEqual(day_label(6, "ru"), "6 дней")
        self.assertEqual(day_label(1, "en"), "1 day")
        self.assertEqual(day_label(3, "kk"), "3 күн")

    def test_geo_and_origin_helpers(self) -> None:
        self.assertEqual(match_origin("Алматы"), "almaty")
        self.assertEqual(match_origin("Астана"), "astana")
        self.assertIsNone(match_origin("Алм"))
        sats = upcoming_saturdays(6, today=date(2026, 12, 20))
        self.assertEqual(len(sats), 6)
        self.assertEqual(sats[0], "2026-12-26")
        self.assertEqual(sats[1], "2027-01-02")
        taken = seed_taken("charyn-day", sats[0])
        self.assertGreaterEqual(taken, 0)
        self.assertLess(taken, 5)
        self.assertEqual(seats_left("charyn-day", sats[0], held_people=2), max(0, 8 - taken - 2))
        tour = Tour.objects.get(slug="charyn-day")
        self.assertGreater(route_km(tour.route_json), 100)


class PagesAndFilteringTests(TestCase):
    @classmethod
    def setUpTestData(cls) -> None:
        seed_catalog()

    def test_all_primary_pages_render_ok(self) -> None:
        for url in [
            reverse("home"),
            reverse("explore"),
            reverse("guides_list"),
            reverse("guide_detail", args=["aizhan"]),
            reverse("tour_detail", args=["charyn-day"]),
            reverse("bookings_list"),
        ]:
            resp = self.client.get(url)
            self.assertEqual(resp.status_code, 200, f"Failed for {url}")

    def test_missing_pages_return_404(self) -> None:
        self.assertEqual(self.client.get(reverse("tour_detail", args=["no-such-tour"])).status_code, 404)
        self.assertEqual(self.client.get(reverse("guide_detail", args=["no-such-guide"])).status_code, 404)

    def test_language_switch_persists(self) -> None:
        resp = self.client.get(reverse("set_language", args=["ru"]) + "?next=/guides/", follow=True)
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, "Местные гиды")
        self.assertContains(resp, "Гиды")

    def test_explore_filtering_and_hero_origin_promotion(self) -> None:
        resp = self.client.get(reverse("explore"), {"src": "hero", "q": "Астана"})
        self.assertEqual(resp.status_code, 200)
        self.assertEqual([t.slug for t in resp.context["tours"]], ["burabay"])
        self.assertContains(resp, "Бурабай")
        self.assertNotContains(resp, "bozzhyra")

        resp_horse = self.client.get(reverse("explore"), {"transport": "horse"})
        self.assertEqual([t.slug for t in resp_horse.context["tours"]], ["belukha"])
        self.assertContains(resp_horse, "Белуха")
        self.assertNotContains(resp_horse, "charyn-day")

        resp_empty = self.client.get(reverse("explore"), {"q": "несуществующий-тур-xyz"})
        self.assertEqual(resp_empty.status_code, 200)
        self.assertEqual(len(resp_empty.context["tours"]), 0)


class BookingFlowTests(TestCase):
    @classmethod
    def setUpTestData(cls) -> None:
        seed_catalog()

    def test_create_and_cancel_booking_updates_seats(self) -> None:
        tour = Tour.objects.get(slug="charyn-day")
        target_date = upcoming_saturdays(6)[0]
        initial_left = seats_left(tour.slug, target_date, 0)
        people = min(2, initial_left)

        resp = self.client.post(
            reverse("tour_detail", args=[tour.slug]),
            {"date": target_date, "people": str(people)},
            follow=True,
        )
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(Booking.objects.count(), 1)
        booking = Booking.objects.first()
        assert booking is not None
        self.assertEqual(booking.pay_kzt, tour.price_kzt * people)

        # Seats should decrease on detail page
        deps = resp.context["departures"]
        dep0 = next(d for d in deps if d["iso"] == target_date)
        self.assertEqual(dep0["seats"], initial_left - people)

        # Bookings page lists the booking
        bookings_resp = self.client.get(reverse("bookings_list"))
        self.assertContains(bookings_resp, target_date)

        # Exceeding remaining seats is rejected
        over_resp = self.client.post(
            reverse("tour_detail", args=[tour.slug]),
            {"date": target_date, "people": "8"},
        )
        self.assertEqual(over_resp.status_code, 200)
        self.assertEqual(over_resp.context["booking_error"], "full")
        self.assertEqual(Booking.objects.count(), 1)

        # Cancel restores seats and removes booking
        cancel_resp = self.client.post(reverse("cancel_booking", args=[booking.id]), follow=True)
        self.assertEqual(cancel_resp.status_code, 200)
        self.assertEqual(Booking.objects.count(), 0)


class RouteTraceApiTests(TestCase):
    def test_decode6_polyline(self) -> None:
        # Encoded zero delta should decode cleanly
        pts = decode6("??")
        self.assertEqual(pts, [[0.0, 0.0]])

    def test_trail_mode_and_invalid_input(self) -> None:
        bad = self.client.post(
            reverse("trace_route_api"),
            data=json.dumps({"mode": "car", "points": [[43.2, 76.9]]}),
            content_type="application/json",
        )
        self.assertEqual(bad.status_code, 400)

        trail_resp = self.client.post(
            reverse("trace_route_api"),
            data=json.dumps({"mode": "trail", "points": [[49.548, 86.508], [49.72, 86.56]]}),
            content_type="application/json",
        )
        self.assertEqual(trail_resp.status_code, 200)
        payload = trail_resp.json()
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["profile"], "trail")
        self.assertGreater(payload["km"], 0)

    @patch("guidematch.osrm.osrm_leg", side_effect=RuntimeError("offline"))
    def test_car_mode_falls_back_gracefully_offline(self, _mock_osrm: object) -> None:
        result = trace_tour("car", [[43.238, 76.945], [43.325, 79.059]])
        self.assertFalse(result["ok"])
        self.assertEqual(result["profile"], "car")
        self.assertEqual(len(result["positions"]), 2)
