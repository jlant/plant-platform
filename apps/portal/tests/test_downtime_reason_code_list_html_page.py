from django.contrib.staticfiles.storage import staticfiles_storage
from django.test import TestCase
from django.urls import reverse


class ReasonCodeListTemplateTests(TestCase):
    def setUp(self):
        self.url = reverse("downtime:reason-code-list")
        self.response = self.client.get(self.url)

    def test_page_renders_successfully(self):
        self.assertEqual(self.response.status_code, 200)

    def test_page_links_to_bootstrap_stylesheet(self):
        bootstrap_css_url = staticfiles_storage.url("vendor/bootstrap-5.3.9/bootstrap.min.css")
        self.assertContains(
            self.response,
            f'<link href="{bootstrap_css_url}" rel="stylesheet"',
            html=False,
        )

    def test_page_links_to_portal_stylesheet(self):
        portal_css_url = staticfiles_storage.url("portal/css/portal.css")
        self.assertContains(
            self.response,
            f'<link rel="stylesheet" href="{portal_css_url}"',
            html=False,
        )

    def test_page_loads_htmx_script(self):
        htmx_js_url = staticfiles_storage.url("vendor/htmx-4.0.1/htmx.min.js")
        self.assertContains(
            self.response,
            f'<script src="{htmx_js_url}" defer></script>',
            html=False,
        )

    def test_navbar_includes_admin_link(self):
        admin_url = reverse("admin:index")
        self.assertContains(
            self.response,
            f'href="{admin_url}">Admin</a>',
            html=False,
        )
