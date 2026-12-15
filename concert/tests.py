from datetime import date
from unittest import mock

import requests
from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from concert.models import Concert, ConcertAttending


def service_answer(payload):
    """A stand-in for a requests response from one of the two services."""
    res = mock.Mock()
    res.json.return_value = payload
    res.raise_for_status.return_value = None
    return res


class PublicPagesTests(TestCase):
    def test_home_page(self):
        res = self.client.get(reverse("index"))
        self.assertContains(res, "Djirection")

    @mock.patch("concert.views.req.get")
    def test_songs_page_shows_the_songs_from_the_service(self, get):
        get.return_value = service_answer({"songs": [{"id": 7, "title": "first song", "lyrics": "la la la"}]})
        res = self.client.get(reverse("songs"))
        self.assertContains(res, "first song")
        self.assertContains(res, "la la la")
        self.assertContains(res, 'data-bs-target="#abc7"')
        self.assertTrue(get.call_args.args[0].endswith("/song"))

    @mock.patch("concert.views.req.get")
    def test_photos_page_shows_the_pictures_from_the_service(self, get):
        get.return_value = service_answer([{
            "id": 1, "pic_url": "http://example.com/1.png", "event_country": "United States",
            "event_state": "Florida", "event_city": "Naples", "event_date": "11/2/2022",
        }])
        res = self.client.get(reverse("photos"))
        self.assertContains(res, "http://example.com/1.png")
        self.assertContains(res, "Naples, Florida")
        self.assertTrue(get.call_args.args[0].endswith("/picture"))

    @mock.patch("concert.views.req.get", side_effect=requests.ConnectionError)
    def test_songs_page_when_the_service_is_down(self, get):
        res = self.client.get(reverse("songs"))
        self.assertContains(res, "The songs service cannot be reached right now.")

    @mock.patch("concert.views.req.get", side_effect=requests.Timeout)
    def test_photos_page_when_the_service_is_down(self, get):
        res = self.client.get(reverse("photos"))
        self.assertContains(res, "The pictures service cannot be reached right now.")


class AccountTests(TestCase):
    def test_sign_up_creates_the_user_and_signs_in(self):
        res = self.client.post(reverse("signup"), {"username": "fan", "password": "secret123"})
        self.assertRedirects(res, reverse("index"))
        user = User.objects.get(username="fan")
        self.assertTrue(user.check_password("secret123"))
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)

    def test_sign_up_with_a_name_that_is_taken(self):
        User.objects.create_user("fan", password="secret123")
        res = self.client.post(reverse("signup"), {"username": "fan", "password": "other123"})
        self.assertContains(res, "user already exist")
        self.assertEqual(User.objects.filter(username="fan").count(), 1)

    def test_login_and_logout(self):
        User.objects.create_user("fan", password="secret123")
        res = self.client.post(reverse("login"), {"username": "fan", "password": "secret123"})
        self.assertRedirects(res, reverse("index"))
        self.assertIn("_auth_user_id", self.client.session)
        res = self.client.get(reverse("logout"))
        self.assertRedirects(res, reverse("login"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_login_with_a_wrong_password(self):
        User.objects.create_user("fan", password="secret123")
        res = self.client.post(reverse("login"), {"username": "fan", "password": "wrong"})
        self.assertEqual(res.status_code, 200)
        self.assertNotIn("_auth_user_id", self.client.session)


class ConcertTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("fan", password="secret123")
        self.concert = Concert.objects.create(
            concert_name="Coachella 2023", duration=72, city="Indio, California", date=date(2023, 4, 14)
        )

    def test_concerts_need_a_login(self):
        self.assertRedirects(self.client.get(reverse("concerts")), reverse("login"))
        detail = reverse("concert_detail", kwargs={"id": self.concert.id})
        self.assertRedirects(self.client.get(detail), reverse("login"))

    def test_concerts_list_with_the_users_answer(self):
        self.client.force_login(self.user)
        res = self.client.get(reverse("concerts"))
        self.assertContains(res, "Coachella 2023")
        self.assertContains(res, "Indio, California")
        self.assertEqual(res.context["concerts"][0]["status"], "-")

    def test_rsvp_records_then_changes_the_answer(self):
        self.client.force_login(self.user)
        url = reverse("concert_attendee")
        res = self.client.post(url, {"concert_id": self.concert.id, "attendee_choice": "Attending"})
        self.assertRedirects(res, reverse("concerts"))
        attending = ConcertAttending.objects.get(concert=self.concert, user=self.user)
        self.assertEqual(attending.attending, "Attending")

        self.client.post(url, {"concert_id": self.concert.id, "attendee_choice": "Not Attending"})
        attending.refresh_from_db()
        self.assertEqual(attending.attending, "Not Attending")
        self.assertEqual(ConcertAttending.objects.count(), 1)

        res = self.client.get(reverse("concert_detail", kwargs={"id": self.concert.id}))
        self.assertEqual(res.context["status"], "Not Attending")

    def test_sample_concerts_fixture_loads(self):
        from django.core.management import call_command

        call_command("loaddata", "sample_concerts", verbosity=0)
        self.assertEqual(Concert.objects.count(), 3)
