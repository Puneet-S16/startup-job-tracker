import os
import re
from datetime import date, timedelta
from unittest import mock

from django.contrib.auth import get_user_model
from django.db import OperationalError
from django.test import TestCase
from django.urls import reverse

from jobs.models import Company, Job


class HomePageTests(TestCase):
    def test_home_page_loads_for_anonymous_visitor(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "You are not logged in")

    def test_home_page_shows_logged_in_user(self):
        user = get_user_model().objects.create_user(email="alice@example.com", password="s3cure-pass-123")
        self.client.force_login(user)
        response = self.client.get(reverse("home"))
        self.assertContains(response, "You are logged in as")
        self.assertContains(response, "alice@example.com")

    def test_layout_is_mobile_friendly(self):
        response = self.client.get(reverse("home"))
        self.assertContains(response, 'name="viewport"')
        self.assertContains(response, "pico")


class ThemeAndNavigationTests(TestCase):
    """The Prospect theme and menu shared by every page (issue #70)."""

    def setUp(self):
        self.user = get_user_model().objects.create_user(email="nav@example.com", password="s3cure-pass-123")

    def test_site_is_called_prospect_and_loads_fonts_and_stylesheet(self):
        html = self.client.get(reverse("home")).content.decode()
        self.assertIn("<title>Prospect</title>", html)
        self.assertIn('class="wordmark"', html)
        self.assertIn("/static/css/prospect.css", html)
        self.assertIn("family=Inter+Tight", html)
        self.assertIn('data-theme="light"', html)  # light mode only
        self.assertNotIn("Funky Lobsters", html)

    def test_stylesheet_is_served(self):
        from django.contrib.staticfiles import finders

        path = finders.find("css/prospect.css")
        self.assertIsNotNone(path)
        with open(path) as f:
            css = f.read()
        for token in ["#0B0D10", "#00356B", "#F4F6F9", "Inter Tight"]:
            self.assertIn(token, css)

    def test_menu_has_five_items_in_sidebar_and_tab_bar(self):
        self.client.force_login(self.user)
        html = self.client.get(reverse("jobs:list")).content.decode()
        for name in ["home", "jobs:list", "jobs:company_list", "recommendations:list", "tracker:list"]:
            # once in the laptop sidebar, once in the phone tab bar
            self.assertGreaterEqual(html.count(f'href="{reverse(name)}"'), 2, name)
        self.assertIn('class="sidebar"', html)
        self.assertIn('class="tabbar"', html)

    def test_current_page_is_highlighted(self):
        self.client.force_login(self.user)
        cases = {
            reverse("jobs:list"): reverse("jobs:list"),
            reverse("jobs:company_list"): reverse("jobs:company_list"),
            reverse("tracker:list"): reverse("tracker:list"),
            reverse("home"): reverse("home"),
        }
        for page, active_href in cases.items():
            html = self.client.get(page).content.decode()
            current = re.findall(r'href="([^"]+)" aria-current="page"', html)
            self.assertEqual(set(current), {active_href}, page)
            self.assertEqual(len(current), 2, page)  # sidebar and tab bar

    def test_logged_in_menu_has_profile_and_log_out(self):
        self.client.force_login(self.user)
        html = self.client.get(reverse("home")).content.decode()
        self.assertIn(f'href="{reverse("profiles:edit")}"', html)
        self.assertIn(f'action="{reverse("logout")}"', html)
        self.assertNotIn(f'href="{reverse("signup")}" ', html.split('<main')[0].split('class="sidebar"')[1])

    def test_logged_out_menu_has_log_in_and_sign_up(self):
        html = self.client.get(reverse("jobs:company_list"), follow=True).content.decode()
        layout = html.split("<main")[0]  # the menus, not the page itself
        self.assertIn(f'href="{reverse("login")}"', layout)
        self.assertIn(f'href="{reverse("signup")}"', layout)
        self.assertNotIn(f'action="{reverse("logout")}"', layout)

    def test_log_out_button_works(self):
        self.client.force_login(self.user)
        self.client.post(reverse("logout"))
        self.assertNotIn("_auth_user_id", self.client.session)


class HomeNewestJobsTests(TestCase):
    """Issue #46: the home page shows the 5 newest jobs to logged-in users."""

    def setUp(self):
        self.user = get_user_model().objects.create_user(email="seeker@example.com", password="s3cure-pass-123")
        self.company = Company.objects.create(name="Lanternfish Labs", stage=Company.Stage.SEED)

    def make_jobs(self, count):
        # Job 1 is the oldest; job <count> is the newest.
        return [
            Job.objects.create(
                company=self.company,
                title=f"Role {i}",
                location=f"City {i}",
                posted_date=date(2026, 11, 1) + timedelta(days=i),
                apply_url=f"https://lanternfish-labs.example.com/careers/{i}",
            )
            for i in range(1, count + 1)
        ]

    def test_logged_in_user_sees_the_5_newest_jobs_newest_first(self):
        jobs = self.make_jobs(7)
        self.client.force_login(self.user)
        response = self.client.get(reverse("home"))
        shown = list(response.context["newest_jobs"])
        self.assertEqual([job.title for job in shown], ["Role 7", "Role 6", "Role 5", "Role 4", "Role 3"])
        self.assertNotContains(response, "Role 2<")
        self.assertNotContains(response, "Role 1<")

    def test_each_job_shows_title_company_location_and_links_to_it(self):
        job = self.make_jobs(1)[0]
        self.client.force_login(self.user)
        response = self.client.get(reverse("home"))
        self.assertContains(
            response, f'<a href="{reverse("jobs:detail", args=[job.pk])}"><strong>Role 1</strong></a>', html=True
        )
        self.assertContains(response, "Lanternfish Labs · City 1")

    def test_see_all_jobs_link(self):
        self.make_jobs(1)
        self.client.force_login(self.user)
        response = self.client.get(reverse("home"))
        self.assertContains(response, f'href="{reverse("jobs:list")}" role="button"')
        self.assertContains(response, "See all jobs")

    def test_empty_state(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("home"))
        self.assertContains(response, "No jobs yet")
        self.assertNotContains(response, 'class="job"')
        self.assertNotContains(response, "See all jobs")

    def test_logged_out_visitor_sees_intro_with_buttons_not_jobs(self):
        self.make_jobs(3)
        response = self.client.get(reverse("home"))
        self.assertContains(response, 'id="intro"')
        self.assertContains(response, f'<a href="{reverse("login")}" role="button">Log in</a>', html=True)
        self.assertContains(response, f'<a href="{reverse("signup")}" role="button" class="secondary">Sign up</a>', html=True)
        self.assertNotContains(response, "Newest jobs")
        self.assertNotContains(response, "Role 3")

    def test_uses_a_fixed_number_of_queries(self):
        self.make_jobs(5)
        self.client.force_login(self.user)
        with self.assertNumQueries(3):  # session + user + one query for jobs with their companies
            self.client.get(reverse("home"))


class HealthRealJobsTests(TestCase):
    def test_counts_only_open_imported_jobs(self):
        company = Company.objects.create(name="Acme Fake")
        common = {"company": company, "location": "NY", "posted_date": date(2026, 11, 30)}
        Job.objects.create(title="Imported open", apply_url="https://x.example.com/1", source=Job.Source.ASHBY, **common)
        Job.objects.create(title="Imported closed", apply_url="https://x.example.com/2", source=Job.Source.ASHBY,
                           is_open=False, **common)
        Job.objects.create(title="Demo", apply_url="https://x.example.com/3", **common)
        self.assertEqual(self.client.get(reverse("health")).json()["real_jobs"], 1)


class HealthPageTests(TestCase):
    """/health/ shows the running version and whether the database works (#43)."""

    def test_ok_with_render_commit_and_service(self):
        env = {"RENDER_GIT_COMMIT": "8610813abcdef0123456789", "RENDER_SERVICE_NAME": "funky-lobsters"}
        with mock.patch.dict(os.environ, env):
            response = self.client.get(reverse("health"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {"status": "ok", "commit": "8610813", "service": "funky-lobsters", "database": "ok", "real_jobs": 0},
        )

    def test_unknown_commit_when_not_on_render(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("RENDER_GIT_COMMIT", None)
            os.environ.pop("RENDER_SERVICE_NAME", None)
            response = self.client.get(reverse("health"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["commit"], "unknown")
        self.assertEqual(response.json()["service"], "local")

    def test_database_error_returns_503_without_crashing_or_leaking(self):
        secret_detail = "could not connect to postgresql://user:SECRETPASS@db.example.com"
        with mock.patch("core.views.connection.cursor", side_effect=OperationalError(secret_detail)):
            with self.assertLogs("core.views", level="WARNING") as logs:
                response = self.client.get(reverse("health"))
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.json()["status"], "error")
        self.assertEqual(response.json()["database"], "error")
        self.assertNotIn("SECRETPASS", response.content.decode())
        self.assertNotIn("SECRETPASS", "\n".join(logs.output))

    def test_public_and_reveals_only_five_fields(self):
        response = self.client.get(reverse("health"))  # anonymous visitor, no login
        self.assertEqual(response.status_code, 200)
        self.assertEqual(set(response.json()), {"status", "commit", "service", "database", "real_jobs"})
        self.assertIn("no-cache", response["Cache-Control"])

    def test_only_reads(self):
        self.assertEqual(self.client.post(reverse("health")).status_code, 405)
