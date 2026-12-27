from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import AnalyticsEvent, BeforeAfterShowcase, Inquiry, Project, Review


class ProjectAdminTests(TestCase):
    def setUp(self):
        self.admin_user = get_user_model().objects.create_superuser(
            username="portfolio-admin",
            email="admin@example.com",
            password="test-password",
        )

    def test_admin_requires_login(self):
        response = self.client.get(reverse("admin:core_project_changelist"))

        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("admin:login"), response.url)

    def test_admin_can_add_project_and_show_it_on_homepage(self):
        self.client.force_login(self.admin_user)
        response = self.client.post(
            reverse("admin:core_project_add"),
            {
                "title": "Portfolio admin test",
                "project_type": Project.ProjectType.WEB_DEVELOPMENT,
                "work_scope": Project.WorkScope.PERSONAL,
                "category": "Django · Portfolio",
                "image_url": "https://example.com/project.jpg",
                "image_alt": "A portfolio project preview",
                "project_url": "https://example.com/project",
                "card_style": "",
                "display_order": "4",
                "_save": "Save",
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertTrue(Project.objects.filter(title="Portfolio admin test").exists())

        homepage = self.client.get(reverse("home"))
        self.assertContains(homepage, "Portfolio admin test")
        self.assertContains(homepage, "Visual identity concept")
        self.assertContains(homepage, "https://example.com/project")
        self.assertContains(homepage, 'aria-label="Open live project: Portfolio admin test"')
        self.assertContains(homepage, 'aria-label="Preview Visual identity concept"')


class PrivatePanelTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.owner = User.objects.create_superuser(
            username="owner",
            email="owner@example.com",
            password="strong-owner-password",
        )
        self.regular_user = User.objects.create_user(
            username="visitor",
            email="visitor@example.com",
            password="visitor-password",
        )

    def test_panel_redirects_anonymous_users_to_login(self):
        response = self.client.get(reverse("panel_dashboard"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("panel_login"), response.url)

    def test_regular_user_cannot_login_or_access_panel(self):
        login_response = self.client.post(
            reverse("panel_login"),
            {"username": "visitor", "password": "visitor-password"},
        )
        self.assertEqual(login_response.status_code, 200)
        self.assertContains(login_response, "Only the portfolio owner account")

        self.client.force_login(self.regular_user)
        panel_response = self.client.get(reverse("panel_dashboard"))
        self.assertEqual(panel_response.status_code, 302)
        self.assertIn(reverse("panel_login"), panel_response.url)

    def test_owner_can_create_edit_and_delete_project(self):
        login_response = self.client.post(
            reverse("panel_login"),
            {"username": "owner", "password": "strong-owner-password"},
        )
        self.assertRedirects(login_response, reverse("panel_dashboard"))

        # Create
        create_response = self.client.post(
            reverse("panel_project_create"),
            {
                "title": "Brand Campaign 2027",
                "project_type": Project.ProjectType.GRAPHIC_DESIGN,
                "work_scope": Project.WorkScope.CLIENT,
                "category": "Branding · Photoshop",
                "image_url": "https://example.com/brand.jpg",
                "image_alt": "Brand campaign poster",
                "project_url": "https://example.com/live-brand",
                "card_style": "",
                "display_order": "1",
            },
        )
        self.assertRedirects(create_response, reverse("panel_dashboard"))
        project = Project.objects.get(title="Brand Campaign 2027")

        homepage = self.client.get(reverse("home"))
        self.assertContains(homepage, "Brand Campaign 2027")
        self.assertContains(homepage, "https://example.com/live-brand")

        # Edit
        edit_response = self.client.post(
            reverse("panel_project_edit", args=[project.pk]),
            {
                "title": "Brand Campaign Updated",
                "project_type": Project.ProjectType.GRAPHIC_DESIGN,
                "work_scope": Project.WorkScope.CLIENT,
                "category": "Branding · Figma",
                "image_url": "https://example.com/brand.jpg",
                "image_alt": "Brand campaign poster",
                "project_url": "https://example.com/live-brand",
                "card_style": "product",
                "display_order": "1",
            },
        )
        self.assertRedirects(edit_response, reverse("panel_dashboard"))
        project.refresh_from_db()
        self.assertEqual(project.title, "Brand Campaign Updated")

        # Delete (POST only)
        get_delete = self.client.get(reverse("panel_project_delete", args=[project.pk]))
        self.assertEqual(get_delete.status_code, 405)

        delete_response = self.client.post(reverse("panel_project_delete", args=[project.pk]))
        self.assertRedirects(delete_response, reverse("panel_dashboard"))
        self.assertFalse(Project.objects.filter(pk=project.pk).exists())


class AnalyticsTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.owner = User.objects.create_superuser(
            username="analytics-owner",
            email="analytics@example.com",
            password="owner-password-123",
        )
        self.project = Project.objects.create(
            title="Poster Design Series",
            project_type=Project.ProjectType.GRAPHIC_DESIGN,
            category="Poster · Photoshop",
            image_url="https://example.com/poster.jpg",
            image_alt="Poster design preview",
            project_url="https://example.com/poster-live",
            display_order=1,
        )

    def test_tracks_visitor_views_and_skips_owner(self):
        self.client.get(reverse("home"), HTTP_USER_AGENT="Mozilla/5.0")
        self.assertEqual(
            AnalyticsEvent.objects.filter(event_type=AnalyticsEvent.EventType.PAGE_VIEW).count(),
            1,
        )

        # Owner visit must not increment stats
        self.client.force_login(self.owner)
        self.client.get(reverse("home"), HTTP_USER_AGENT="Mozilla/5.0")
        self.assertEqual(
            AnalyticsEvent.objects.filter(event_type=AnalyticsEvent.EventType.PAGE_VIEW).count(),
            1,
        )

    def test_track_endpoint_and_private_analytics_dashboard(self):
        # Reject invalid event
        bad = self.client.post(reverse("track_event"), {"event_type": "invalid_event"})
        self.assertEqual(bad.status_code, 400)

        # Valid visitor events
        r1 = self.client.post(
            reverse("track_event"),
            {"event_type": "project_click", "project_id": str(self.project.pk), "label": self.project.title},
        )
        r2 = self.client.post(
            reverse("track_event"),
            {"event_type": "resume_open", "label": "Resume PDF"},
        )
        r3 = self.client.post(
            reverse("track_event"),
            {"event_type": "contact_click", "label": "WhatsApp"},
        )
        self.assertEqual((r1.status_code, r2.status_code, r3.status_code), (204, 204, 204))

        # Anonymous cannot access /panel/analytics/
        anon = self.client.get(reverse("panel_analytics"))
        self.assertEqual(anon.status_code, 302)
        self.assertIn(reverse("panel_login"), anon.url)

        # Owner can view analytics dashboard
        self.client.force_login(self.owner)
        dash = self.client.get(reverse("panel_analytics"))
        self.assertEqual(dash.status_code, 200)
        self.assertContains(dash, "Poster Design Series")
        self.assertContains(dash, "WhatsApp")
        self.assertContains(dash, "1 click")

        # Owner can reset analytics via POST
        reset = self.client.post(reverse("panel_analytics_reset"))
        self.assertRedirects(reset, reverse("panel_analytics"))
        self.assertEqual(AnalyticsEvent.objects.count(), 0)


class ReviewsAndWorkScopeTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.owner = User.objects.create_superuser(
            username="review-owner",
            email="review@example.com",
            password="owner-password-123",
        )
        self.client_project = Project.objects.create(
            title="Aura Coffee Rebrand",
            project_type=Project.ProjectType.GRAPHIC_DESIGN,
            work_scope=Project.WorkScope.CLIENT,
            category="Brand identity · Client",
            image_url="https://example.com/client.jpg",
            image_alt="Aura Coffee rebrand",
            display_order=1,
        )
        self.personal_project = Project.objects.create(
            title="Editorial Type Study",
            project_type=Project.ProjectType.GRAPHIC_DESIGN,
            work_scope=Project.WorkScope.PERSONAL,
            category="Typography · Experiment",
            image_url="https://example.com/personal.jpg",
            image_alt="Editorial type study",
            display_order=2,
        )

    def test_graphic_design_splits_client_and_personal(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Client Work")
        self.assertContains(response, "Personal Work")
        self.assertContains(response, "Aura Coffee Rebrand")
        self.assertContains(response, "Editorial Type Study")
        # Empty reviews state renders cleanly
        self.assertContains(response, "Client feedback coming soon")

    def test_panel_reviews_crud_and_visibility(self):
        anon = self.client.get(reverse("panel_reviews"))
        self.assertEqual(anon.status_code, 302)
        self.assertIn(reverse("panel_login"), anon.url)

        self.client.force_login(self.owner)
        create_res = self.client.post(
            reverse("panel_review_create"),
            {
                "client_name": "Rohan Sharma",
                "role_or_company": "Founder, Aura Coffee",
                "quote": "Delivered crisp branding and social creatives ahead of launch.",
                "rating": "5",
                "project_label": "Brand Identity",
                "display_order": "1",
                "is_visible": "on",
            },
        )
        self.assertRedirects(create_res, reverse("panel_reviews"))
        review = Review.objects.get(client_name="Rohan Sharma")

        home = self.client.get(reverse("home"))
        self.assertContains(home, "Rohan Sharma")
        self.assertContains(home, "Founder, Aura Coffee")
        self.assertContains(home, "Delivered crisp branding")
        self.assertContains(home, "Brand Identity")

        # Hide review via edit
        edit_res = self.client.post(
            reverse("panel_review_edit", args=[review.pk]),
            {
                "client_name": "Rohan Sharma",
                "role_or_company": "Founder, Aura Coffee",
                "quote": "Updated review quote.",
                "rating": "4",
                "project_label": "Brand Identity",
                "display_order": "1",
            },
        )
        self.assertRedirects(edit_res, reverse("panel_reviews"))
        home_hidden = self.client.get(reverse("home"))
        self.assertNotContains(home_hidden, "Updated review quote.")

        # Delete (POST only)
        self.assertEqual(self.client.get(reverse("panel_review_delete", args=[review.pk])).status_code, 405)
        del_res = self.client.post(reverse("panel_review_delete", args=[review.pk]))
        self.assertRedirects(del_res, reverse("panel_reviews"))
        self.assertFalse(Review.objects.filter(pk=review.pk).exists())


class BeforeAfterAndInquiryTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.owner = User.objects.create_superuser(
            username="inbox-owner",
            email="inbox@example.com",
            password="owner-password-123",
        )

    def test_before_after_renders_default_and_panel_custom(self):
        home = self.client.get(reverse("home"))
        self.assertEqual(home.status_code, 200)
        self.assertContains(home, "compare-stage")
        self.assertContains(home, "retouch-after.jpg")

        self.client.force_login(self.owner)
        save_res = self.client.post(
            reverse("panel_before_after"),
            {
                "title": "Watch Retouch Study",
                "caption": "Flat RAW to dramatic studio lighting",
                "after_image_url": "https://example.com/watch-after.jpg",
                "before_image_url": "https://example.com/watch-before.jpg",
                "image_alt": "Watch retouch comparison",
                "before_label": "Before",
                "after_label": "After",
                "display_order": "1",
                "is_visible": "on",
            },
        )
        self.assertRedirects(save_res, reverse("panel_before_after"))
        self.assertTrue(BeforeAfterShowcase.objects.filter(title="Watch Retouch Study").exists())

        home_updated = self.client.get(reverse("home"))
        self.assertContains(home_updated, "Watch Retouch Study")
        self.assertContains(home_updated, "https://example.com/watch-before.jpg")

    def test_inquiry_ajax_honeypot_and_private_inbox(self):
        # Honeypot silently skips storage
        spam = self.client.post(
            reverse("submit_inquiry"),
            {
                "name": "Bot",
                "email": "bot@spam.example",
                "project_type": "Brand Identity",
                "message": "Buy spam links",
                "website": "https://spam.example",
            },
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertEqual(spam.status_code, 200)
        self.assertEqual(Inquiry.objects.count(), 0)

        # Invalid submission returns 400 JSON errors
        invalid = self.client.post(
            reverse("submit_inquiry"),
            {"name": "", "email": "not-an-email", "project_type": "Brand Identity", "message": ""},
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertEqual(invalid.status_code, 400)
        self.assertFalse(invalid.json()["ok"])

        # Valid submission saves inquiry and tracks analytics
        ok = self.client.post(
            reverse("submit_inquiry"),
            {
                "name": "Priya Nair",
                "email": "priya@studio.example",
                "project_type": "Brand Identity",
                "message": "Looking for a logo and Instagram kit for our launch.",
            },
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertEqual(ok.status_code, 200)
        self.assertTrue(ok.json()["ok"])
        inquiry = Inquiry.objects.get(email="priya@studio.example")
        self.assertFalse(inquiry.is_read)

        # Anonymous cannot view /panel/messages/
        anon = self.client.get(reverse("panel_messages"))
        self.assertEqual(anon.status_code, 302)
        self.assertIn(reverse("panel_login"), anon.url)

        # Owner sees message, toggles read, and deletes
        self.client.force_login(self.owner)
        inbox = self.client.get(reverse("panel_messages"))
        self.assertEqual(inbox.status_code, 200)
        self.assertContains(inbox, "Priya Nair")
        self.assertContains(inbox, "Brand Identity")

        toggle = self.client.post(reverse("panel_message_toggle_read", args=[inquiry.pk]))
        self.assertRedirects(toggle, reverse("panel_messages"))
        inquiry.refresh_from_db()
        self.assertTrue(inquiry.is_read)

        self.assertEqual(self.client.get(reverse("panel_message_delete", args=[inquiry.pk])).status_code, 405)
        deleted = self.client.post(reverse("panel_message_delete", args=[inquiry.pk]))
        self.assertRedirects(deleted, reverse("panel_messages"))
        self.assertFalse(Inquiry.objects.filter(pk=inquiry.pk).exists())
