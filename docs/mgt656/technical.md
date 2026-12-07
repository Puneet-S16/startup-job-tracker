# Technical challenge

Team funky-lobsters · Staging: https://funky-lobsters-staging.onrender.com · Production: https://funky-lobsters.onrender.com

Items are grouped by the categories in Kyle's requirements. This file grows each sprint; the final version is due with Sprint 4.

## Delivery

### 1. CI: tests and secret scanning on every pull request, merge blocked on failure
- **What:** GitHub Actions runs our Django tests and [Gitleaks](https://github.com/gitleaks/gitleaks) (scans the whole git
  history for leaked API keys or passwords) on every pull request and every push to `main`. Branch protection on `main`
  requires both checks (`tests`, `secrets`) to pass before a PR can be merged.
- **Files / PRs:** `.github/workflows/checks.yml`, `.gitleaks.toml`; issue #42, PR #47.
- **See it working:** open any pull request and scroll to the bottom: "Checks / tests" and "Checks / secrets" with green ticks.
  The Merge button stays disabled until both are green.

### 2. CD: staging deploys automatically, production is promoted on purpose
- **What:** two Render services from one `render.yaml` blueprint, each with its own Neon Postgres database. Every merge to
  `main` redeploys staging automatically; production only changes when someone promotes it on purpose, after checking
  staging: either **Manual Deploy** in Render, or the **Deploy production** button in GitHub Actions, which any teammate
  can use without a Render login. That button only deploys from `main`, refuses a commit whose `tests` check didn't pass,
  deploys exactly that commit through Render's deploy hook (kept as a GitHub secret), and waits until production's
  `/health/` reports the new commit. Each start runs migrations and the idempotent seed command.
- **Files / PRs:** `render.yaml`, `.github/workflows/deploy-production.yml`, README "Deploy"; issues #41 and #106, PRs #48, #50 and #107.
- **See it working:** compare the `commit` on staging's and production's `/health/` (item 3): after a merge, staging shows
  the new commit and production keeps the old one until it is promoted.

### 3. Health check: which version is live, and is the database reachable?
- **What:** a public `/health/` page returning JSON like
  `{"status": "ok", "commit": "8610813", "service": "funky-lobsters", "database": "ok", "real_jobs": 283}`
  (`real_jobs`: open jobs from the real job import, item 5, so anyone can check the import worked without logging in).
  `commit` is the short id of the running code (from Render's `RENDER_GIT_COMMIT`; `unknown` locally), `service` is the
  Render service name (`local` locally). If the database can't be reached it answers **503** with `"database": "error"`
  instead of crashing (the app gives up connecting after 10 seconds rather than hanging), and logs only the kind of error
  (never connection details). No login needed, no secrets shown, never cached.
- **Files / PRs:** `core/views.py` (`health`), `config/urls.py`, database `connect_timeout` in `config/settings.py`,
  tests in `core/tests.py`; issue #43, PR #51.
- **See it working:** https://funky-lobsters-staging.onrender.com/health/ and https://funky-lobsters.onrender.com/health/.
  The first visit after a quiet period can take up to a minute (free Render sites sleep).

## AI

### 4. Structured LLM output that drives app behaviour
- **What:** "Recommended for you" sends the user's profile and the open jobs to an LLM through OpenRouter (server-side only)
  and asks for JSON that must follow a schema (`job_id` + one-sentence `reason`). The app checks every answer against the
  database: unknown or duplicate job ids are dropped, at most 5 are kept, and any failure (no key, timeout, bad JSON)
  shows a friendly message instead of an error page.
- **Files / PRs:** `recommendations/ai.py`, `recommendations/views.py`, `templates/recommendations/list.html`;
  issues #29 and #32, PR #40.
- **See it working:** log in on staging, fill in your profile, click **For you**.

## Backend

### 5. Importing external data: real startup jobs from Greenhouse, Lever and Ashby
- **What:** `python manage.py import_jobs` reads the public job feeds of real startups (8 to start: Ramp, Linear,
  Hex, Watershed, Modal, Mercury, Faire, Outreach) and keeps our job list in sync: new jobs are added, changed ones
  updated (matched by posting link, so no duplicates), and jobs taken down are marked closed and hidden everywhere.
  A keyword classifier keeps only business roles and sorts them into our role types. If one board fails, the others
  still import and the failed company's jobs are left untouched. This answers Kyle's Sprint 1 question: we get the
  fields we need, can tell when a listing goes stale, and send students to the original posting.
- **Files / PRs:** `jobs/job_boards.py`, `jobs/management/commands/import_jobs.py`, `jobs/data/startups.csv`,
  tests in `jobs/test_import_jobs.py` (saved sample feeds, never the real websites); issue #34.
- **Runs by itself:** Render runs `manage.py seed` on every start, and seed now also loads `jobs/data/startups.csv` and
  runs the import (issue #67), so staging picks up new and closed jobs on each deploy or wake-up, and production at its
  next deploy. An import problem is only a warning and never stops the site from starting.
- **See it working:** `real_jobs` on https://funky-lobsters-staging.onrender.com/health/ shows how many imported jobs are open.
  Then log in on staging, open **Jobs**, and filter by Strategy or Product: real roles at real
  startups, each with an **Apply** button that opens the company's own posting.

## Frontend and quality

### 6. End-to-end browser tests and accessibility checks in CI
- **What:** Playwright drives a real Chromium through the site on a throwaway test server with made-up jobs, at phone
  (375px) and laptop (1280px) size: every public page, the filters (role chips, location, search, Clear), a job's
  Apply link, then a full student journey (sign up, save a job and stay in place, move it on the Tracker, set up the
  profile, open For you, log out). On every page it also checks that nothing scrolls sideways, that the browser logs
  no errors, and that axe-core finds **no serious or critical accessibility problems**. Outside websites are blocked,
  the AI key is blank, and the graded A/B page is never opened. These checks came out of the Dec 6 bug hunt, which
  found #116 and #117 by hand; we confirmed the tests fail when the #116 fix is removed.
- **Files / PRs:** `e2e/e2e_flows.py`, `requirements-e2e.txt`, the `e2e` job in `.github/workflows/checks.yml`; issue #125.
- **See it working:** open any pull request: the **Checks / e2e** line at the bottom (about 2 minutes). Locally: README,
  "End-to-end browser tests".

## Testing strategy

- **Where, at two levels:** fast tests with Django's test runner (`python manage.py test`, ~400 tests in under a minute),
  and slower end-to-end tests in a real browser (item 6, `python manage.py test e2e --pattern="e2e_*.py"`). CI runs
  both on every pull request. Both use a throwaway SQLite database, so they need no real database.
- **What we test:**
  - Each page's behaviour through Django's test client: status codes, what the page shows, login requirements.
  - The graded A/B page in detail: impressions and clicks counted once per visitor, 50/50 assignment, traffic source taken
    from the first visit's `Referer`, and the `/stats` JSON including `preferred`.
  - The AI feature's parsing and safety rules: unknown, duplicate or extra job ids dropped; bad JSON and timeouts handled.
  - The health check's ok and database-error cases (the database error is simulated).
  - In the browser (item 6): the main student journey end to end, every control on the Jobs page, and on every page at
    phone and laptop size: no sideways scrolling, no browser errors, no serious accessibility problems (axe-core).
- **What we mock:** OpenRouter. Tests replace the network call with a fake answer, and the settings blank the API key during
  tests, so a test can never reach the real AI. No test sends email or calls other outside services.
- **What we don't test automatically, and why:** the real OpenRouter model's answers (they vary and cost money; we check them
  by hand on staging), Render and Neon themselves (checked after each deploy through `/health/` and by clicking through
  staging), and whether pages *look* right (layout breakage and accessibility are tested automatically, but colours, spacing and
  overall design are judged by eye on phone and desktop).
