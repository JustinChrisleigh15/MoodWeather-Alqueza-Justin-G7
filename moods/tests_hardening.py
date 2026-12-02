from unittest.mock import patch

from django.db import IntegrityError
from django.test import Client, TestCase
from django.urls import reverse

from .models import MoodEntry
from .tests import PW, form_data, make_entry, make_user


class ErrorPageTests(TestCase):
    def test_unknown_url_uses_custom_404_page(self):
        response = self.client.get("/this-page-does-not-exist/")
        self.assertEqual(response.status_code, 404)
        self.assertTemplateUsed(response, "404.html")

    def test_invalid_entry_id_is_404_not_crash(self):
        user = make_user()
        self.client.login(username=user.username, password=PW)
        response = self.client.get(reverse("moods:entry_detail", args=[999999]))
        self.assertEqual(response.status_code, 404)
        self.assertTemplateUsed(response, "404.html")

    def test_server_error_uses_custom_500_page(self):
        user = make_user()
        client = Client(raise_request_exception=False)
        client.login(username=user.username, password=PW)
        with patch("moods.views.Paginator", side_effect=RuntimeError("boom")):
            response = client.get(reverse("moods:entry_list"))
        self.assertEqual(response.status_code, 500)
        self.assertTemplateUsed(response, "500.html")
        self.assertNotContains(response, "boom", status_code=500)


class IntegrityTests(TestCase):
    def setUp(self):
        self.user = make_user()
        self.client.login(username=self.user.username, password=PW)

    def test_race_condition_duplicate_shows_error_not_crash(self):
        with patch.object(MoodEntry, "save", side_effect=IntegrityError):
            response = self.client.post(reverse("moods:entry_create"), form_data())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "already have an entry")
        self.assertEqual(MoodEntry.objects.count(), 0)

    def test_post_redirects_after_success(self):
        response = self.client.post(reverse("moods:entry_create"), form_data())
        self.assertEqual(response.status_code, 302)

    def test_delete_via_get_does_not_delete(self):
        entry = make_entry(self.user)
        self.client.get(reverse("moods:entry_delete", args=[entry.pk]))
        self.assertTrue(MoodEntry.objects.filter(pk=entry.pk).exists())

    def test_csrf_enforced_on_post(self):
        entry = make_entry(self.user)
        strict = Client(enforce_csrf_checks=True)
        strict.login(username=self.user.username, password=PW)
        response = strict.post(reverse("moods:entry_delete", args=[entry.pk]))
        self.assertEqual(response.status_code, 403)
        self.assertTrue(MoodEntry.objects.filter(pk=entry.pk).exists())