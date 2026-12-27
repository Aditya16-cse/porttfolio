from django.urls import path

from . import panel_views, views


urlpatterns = [
    path("", views.home, name="home"),
    path("track/", views.track_event, name="track_event"),
    path("inquire/", views.submit_inquiry, name="submit_inquiry"),
    path("panel/", panel_views.panel_dashboard, name="panel_dashboard"),
    path("panel/analytics/", panel_views.panel_analytics, name="panel_analytics"),
    path("panel/analytics/reset/", panel_views.panel_analytics_reset, name="panel_analytics_reset"),
    path("panel/login/", panel_views.panel_login, name="panel_login"),
    path("panel/logout/", panel_views.panel_logout, name="panel_logout"),
    path("panel/projects/new/", panel_views.project_create, name="panel_project_create"),
    path("panel/projects/<int:pk>/edit/", panel_views.project_edit, name="panel_project_edit"),
    path("panel/projects/<int:pk>/delete/", panel_views.project_delete, name="panel_project_delete"),
    path("panel/before-after/", panel_views.panel_before_after, name="panel_before_after"),
    path("panel/reviews/", panel_views.panel_reviews, name="panel_reviews"),
    path("panel/reviews/new/", panel_views.review_create, name="panel_review_create"),
    path("panel/reviews/<int:pk>/edit/", panel_views.review_edit, name="panel_review_edit"),
    path("panel/reviews/<int:pk>/delete/", panel_views.review_delete, name="panel_review_delete"),
    path("panel/messages/", panel_views.panel_messages, name="panel_messages"),
    path("panel/messages/<int:pk>/toggle-read/", panel_views.message_toggle_read, name="panel_message_toggle_read"),
    path("panel/messages/<int:pk>/delete/", panel_views.message_delete, name="panel_message_delete"),
]
