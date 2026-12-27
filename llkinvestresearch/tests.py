from unittest.mock import patch

from django.conf import settings
from django.core import mail
from django.test import TestCase, override_settings
from django.urls import reverse


@override_settings(SECURE_SSL_REDIRECT=False)
class SEOTests(TestCase):
    def test_homepage_has_specific_title(self):
        response = self.client.get(reverse("home"))
        self.assertContains(
            response,
            "<title>LLK Investment Research | Independent Market Notes</title>",
            html=False,
        )

    def test_robots_txt_lists_sitemap(self):
        response = self.client.get(reverse("robots_txt"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "User-agent: *")
        self.assertContains(response, "Sitemap:")
        self.assertContains(response, reverse("sitemap_xml"))

    def test_sitemap_contains_public_pages(self):
        response = self.client.get(reverse("sitemap_xml"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, reverse("home"))
        self.assertContains(response, reverse("blog"))
        self.assertContains(response, reverse("contact"))


@override_settings(SECURE_SSL_REDIRECT=False)
class PublicArchitectureTests(TestCase):
    def test_primary_navigation_destinations_resolve(self):
        destinations = (
            "research",
            "learn",
            "quantitative_research",
            "dashboards",
            "about",
        )

        for destination in destinations:
            with self.subTest(destination=destination):
                response = self.client.get(reverse(destination))
                self.assertEqual(response.status_code, 200)

    def test_all_research_categories_resolve(self):
        for category_slug in (
            "equities",
            "commodities",
            "macroeconomics",
            "fixed-income",
            "digital-assets",
            "market-commentary",
        ):
            with self.subTest(category_slug=category_slug):
                response = self.client.get(
                    reverse("research_category", args=[category_slug])
                )
                self.assertEqual(response.status_code, 200)

    def test_navigation_and_footer_use_the_new_primary_sections(self):
        response = self.client.get(reverse("home"))

        for label in (
            "Research",
            "Learn",
            "Quantitative Research",
            "Dashboards",
            "About",
        ):
            with self.subTest(label=label):
                self.assertContains(response, label)

        self.assertContains(response, 'aria-controls="primary-navigation"')
        self.assertNotContains(response, "New page")
        self.assertNotContains(response, "Market Analyzer")

    def test_current_primary_destination_has_an_active_state(self):
        response = self.client.get(reverse("dashboards"))

        self.assertRegex(
            response.content.decode(),
            r'<a\s+href="/dashboards/"\s+aria-current="page"\s*>',
        )

    def test_legacy_index_urls_redirect_permanently(self):
        redirects = (
            ("legacy_options_study", "options_study"),
            ("swing_trading", "options_study"),
            ("market_analyzer", "dashboards"),
        )

        for legacy_name, destination_name in redirects:
            with self.subTest(legacy_name=legacy_name):
                response = self.client.get(reverse(legacy_name))
                self.assertEqual(response.status_code, 301)
                self.assertEqual(response["Location"], reverse(destination_name))

    def test_empty_sections_explain_what_will_appear(self):
        checks = (
            ("quantitative_research", "No quantitative research has been published yet."),
            ("dashboards", "No market dashboards have been published yet."),
        )

        for destination, empty_state in checks:
            with self.subTest(destination=destination):
                response = self.client.get(reverse(destination))
                self.assertContains(response, empty_state)

    def test_sitemap_contains_new_landing_pages_and_categories(self):
        response = self.client.get(reverse("sitemap_xml"))

        self.assertEqual(response.status_code, 200)
        for destination in (
            "research",
            "learn",
            "quantitative_research",
            "dashboards",
            "about",
        ):
            self.assertContains(response, reverse(destination))
        self.assertContains(response, reverse("research_category", args=["equities"]))
        self.assertContains(response, reverse("research_category", args=["market-commentary"]))


@override_settings(
    EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend",
    SECURE_SSL_REDIRECT=False,
)
class ContactViewTests(TestCase):
    def test_get_renders_form(self):
        response = self.client.get(reverse("contact"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Konrad Kadzielawa")
        self.assertContains(response, "Send message")

    def test_invalid_post_rerenders_errors(self):
        response = self.client.post(reverse("contact"), {"name": "", "email": "bad"})
        self.assertEqual(response.status_code, 200)
        self.assertFormError(
            response.context["form"],
            "name",
            "This field is required.",
        )

    @override_settings(CONTACT_FORM_RECIPIENTS=["editor@example.com"])
    def test_valid_post_sends_mail(self):
        response = self.client.post(
            reverse("contact"),
            {
                "name": "Visitor",
                "email": "visitor@example.com",
                "phone": "555-0101",
                "message": "Hello from the site.",
            },
            follow=True,
        )
        self.assertRedirects(response, reverse("contact"))
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, settings.CONTACT_FORM_RECIPIENTS)
        self.assertEqual(mail.outbox[0].reply_to, ["visitor@example.com"])
        self.assertIn("Visitor", mail.outbox[0].body)
        self.assertIn("555-0101", mail.outbox[0].body)
        self.assertContains(response, "Your note has been sent successfully")

    def test_honeypot_submission_does_not_send_mail(self):
        response = self.client.post(
            reverse("contact"),
            {
                "name": "Spam Sender",
                "email": "spam@example.com",
                "phone": "555-0101",
                "message": "This message is long enough to pass validation.",
                "website": "https://example.com",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(mail.outbox), 0)

    @patch("llkinvestresearch.views.logger.exception")
    @patch(
        "llkinvestresearch.views.EmailMessage.send",
        side_effect=OSError("SMTP timeout"),
    )
    def test_email_failure_rerenders_form_with_error(
        self,
        mock_send,
        mock_logger_exception,
    ):
        response = self.client.post(
            reverse("contact"),
            {
                "name": "Visitor",
                "email": "visitor@example.com",
                "phone": "555-0101",
                "message": "Hello from the site.",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Sorry, your message could not be sent.")
        self.assertEqual(len(mail.outbox), 0)
        mock_send.assert_called_once_with(fail_silently=False)
        mock_logger_exception.assert_called_once_with(
            "Contact form email delivery failed"
        )
