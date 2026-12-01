# Sprint 3: MVP development

**Team:** funky-lobsters · **Dates:** Nov 19 to Dec 2, 2026 ·
**Staging:** https://funky-lobsters-staging.onrender.com · **Production:** https://funky-lobsters.onrender.com

## Sprint goal

Make the core job seeker loop work end to end on staging: find a startup job, save it, track the application, and get
AI picks that open instantly. Bring in real job data, as Kyle suggested in his Sprint 1 feedback.

## What shipped

- **Application tracker:** a **Save** button on every job, and **My Tracker** (`/tracker/`), a Notion-style board with
  one column per status (Saved → Applied → Interviewing → Offer → Rejected). Cards are dragged between columns on a
  laptop or moved with a menu on a phone. Each user only sees their own saved jobs. Also fixes the "1 open role match"
  wording carried over from Sprint 2
  ([#28](https://github.com/funky-lobsters/startup-job-tracker/issues/28), PR [#61](https://github.com/funky-lobsters/startup-job-tracker/pull/61)).
- **"For you" opens instantly:** the AI's picks are saved per user and shown at once. When the profile or the job list
  changes, the old picks stay on screen while fresh ones load in the background, and **Refresh picks** asks the AI again
  on purpose. If the AI fails, the last picks stay visible with a friendly message
  ([#62](https://github.com/funky-lobsters/startup-job-tracker/issues/62), PR [#63](https://github.com/funky-lobsters/startup-job-tracker/pull/63)).
- **Home page shows the newest jobs:** logged-in users see the 5 newest jobs with links and a **See all jobs** button.
  Logged-out visitors get a short intro with **Log in** / **Sign up**
  ([#46](https://github.com/funky-lobsters/startup-job-tracker/issues/46), PR [#64](https://github.com/funky-lobsters/startup-job-tracker/pull/64)).
- **Real startup jobs:** `python manage.py import_jobs` reads the official public job feeds (Greenhouse, Lever, Ashby) of
  8 real startups, including Ramp, Mercury and Faire (283 jobs on the first run). It keeps roles that fit MBA students,
  creates no duplicates when re-run, and hides jobs a company has taken down. That answers Kyle's Sprint 1 question:
  we get the fields we need, can tell when a listing goes stale, and link to the original posting
  ([#34](https://github.com/funky-lobsters/startup-job-tracker/issues/34), PR [#66](https://github.com/funky-lobsters/startup-job-tracker/pull/66)).
  Staging loads them by itself: `seed` runs the import on every start, and `/health/` shows the count
  ([#67](https://github.com/funky-lobsters/startup-job-tracker/issues/67), PR [#68](https://github.com/funky-lobsters/startup-job-tracker/pull/68)).
- **Technical challenge, started and documented** in [`docs/mgt656/technical.md`](../technical.md): CI (tests + Gitleaks,
  merge blocked on failure), CD (staging deploys on merge, production promoted on purpose), a `/health/` page showing
  the live commit and database status, structured LLM output that drives the "For you" list, and importing external
  data (PRs [#47](https://github.com/funky-lobsters/startup-job-tracker/pull/47), [#48](https://github.com/funky-lobsters/startup-job-tracker/pull/48),
  [#51](https://github.com/funky-lobsters/startup-job-tracker/pull/51), [#40](https://github.com/funky-lobsters/startup-job-tracker/pull/40), [#66](https://github.com/funky-lobsters/startup-job-tracker/pull/66)).

## What works on staging now

Log in at [https://funky-lobsters-staging.onrender.com/login/](https://funky-lobsters-staging.onrender.com/login/) (grader accounts: see the submission notes), then:
- **Home:** the 5 newest jobs; click one for its detail page, or **See all jobs**.
- **[Jobs](https://funky-lobsters-staging.onrender.com/jobs/):** every job, newest first, with filters by role type, location and company stage.
  **Save** a few jobs: the button turns into **Saved**.
- **Real jobs:** `real_jobs` on [`/health/`](https://funky-lobsters-staging.onrender.com/health/) shows how many are loaded (no login needed);
  filter **Jobs** by Product or Strategy to see real roles at Ramp, Mercury, Faire and the other startups;
  **Apply** opens the company's own posting.
- **[My Tracker](https://funky-lobsters-staging.onrender.com/tracker/):** your saved jobs on the board. Drag one to **Applied**, reload, and it stays there.
- **[Companies](https://funky-lobsters-staging.onrender.com/companies/)** and each company's page with its jobs.
- **[Profile](https://funky-lobsters-staging.onrender.com/profile/)** then **[For you](https://funky-lobsters-staging.onrender.com/recommendations/):** the first visit fills in after a few
  seconds; after that the picks show instantly, with the time the AI picked them.
- [`/health/`](https://funky-lobsters-staging.onrender.com/health/), [`/26fd193`](https://funky-lobsters-staging.onrender.com/26fd193) and [`/26fd193/stats`](https://funky-lobsters-staging.onrender.com/26fd193/stats) still work.

Production runs an earlier build. It is promoted from staging on purpose and will be updated in Sprint 4.

## Working with agents

- **Screenshots catch what tests don't.** The tracker's tests all passed, but having the agent check the board in a real
  browser at laptop and phone sizes found four layout problems (a stretched Remove button, the top menu cut off on
  phones, the fifth column cut off on smaller laptops, words breaking in card links). We now ask for a phone and a
  laptop check on every page that changes how things look.
- **A second agent reviews before we merge, and it catches real bugs.** The first review of the real job import (PR #66)
  asked for changes: "For you" could still show jobs that had closed, jobs didn't close if a startup moved to another job
  board, and one company with a broken date in its feed could stop the whole import. All three were fixed with tests and
  a second review approved it.

## Backlog changes for next sprint

- **More real data:** add more startups (for example from Yale's Crunchbase access, using `import_companies` with a
  `careers_url` column), including VC firms, and refine the role-type rules (most imported roles are "Other" today).
- **Keep it fresh on a schedule:** run `import_jobs` daily, not only when the app restarts (scheduled jobs are on Kyle's
  technical-challenge list), and give the import a time limit before production is promoted
  ([#69](https://github.com/funky-lobsters/startup-job-tracker/issues/69)).
- **Technical challenge for Sprint 4:** finish the items in `technical.md` and add code style checks and error tracking
  ([#52](https://github.com/funky-lobsters/startup-job-tracker/issues/52)), plus releasing to production by merging a PR
  ([#60](https://github.com/funky-lobsters/startup-job-tracker/issues/60)).
- **Design:** agree on a look from the mood board ([#55](https://github.com/funky-lobsters/startup-job-tracker/issues/55)).
- **Before the A/B run:** promote the final build to production, delete our own test visits from the A/B data, and
  keep production unchanged during the announced window.
