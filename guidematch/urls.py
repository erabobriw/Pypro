"""URL routing for GuideMatch app."""

from django.urls import path

from guidematch import views

urlpatterns = [
    path("", views.home, name="home"),
    path("explore/", views.explore, name="explore"),
    path("guides/", views.guides_list, name="guides_list"),
    path("guides/<slug:guide_id>/", views.guide_detail, name="guide_detail"),
    path("tours/<slug:tour_id>/", views.tour_detail, name="tour_detail"),
    path("bookings/", views.bookings_list, name="bookings_list"),
    path("bookings/<uuid:booking_id>/cancel/", views.cancel_booking, name="cancel_booking"),
    path("lang/<str:code>/", views.set_language, name="set_language"),
    path("api/trace-route/", views.trace_route_api, name="trace_route_api"),
]
