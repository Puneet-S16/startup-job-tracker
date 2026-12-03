# Sprint 3: MVP development

**Team:** funky-lobsters · **Dates:** Nov 19 to Dec 2, 2026 ·
**Staging:** https://funky-lobsters-staging.onrender.com · **Production:** https://funky-lobsters.onrender.com

## Sprint goal

Make the core job seeker loop work end to end on staging: find a startup job, save it, track the application, and get
AI picks that open instantly. Bring in real job data, as Kyle suggested in his Sprint 1 feedback, and give the app a
real design.

## What shipped

- **A new look, "Prospect":** one theme for the whole site (fonts, colours, a sidebar on laptops and a tab bar on phones),
  company logos with colours picked automatically from each logo, and redesigned home, job list, job and company
  pages. The job list gets keyword search and multi-pick Role and Stage filters, and jobs and companies can now be
  browsed **without logging in**. The graded A/B page got its own plain layout first, so the redesign can't change it
  (issues [#70](https://github.com/funky-lobsters/startup-job-tracker/issues/70) to [#79](https://github.com/funky-lobsters/startup-job-tracker/issues/79), PRs [#80](https://github.com/funky-lobsters/startup-job-tracker/pull/80) to [#89](https://github.com/funky-lobsters/startup-job-tracker/pull/89), plus accessibility follow-up [#102](https://github.com/funky-lobsters/startup-job-tracker/pull/102)).
- **Application tracker:** a **Save** button on every job, and **My Tracker** (`/tracker/`), a Notion-style board with
  one column per status (Saved → Applied → Interviewing → Offer → Rejected). Cards are dragged between columns on a
  laptop or moved with a menu on a phone. Each user only sees their own saved jobs. Also fixes the "1 open role match"
  wording carried over from Sprint 2
  ([#28](https://github.com/funky-lobsters/startup-job-tracker/issues/28), PR [#61](https://github.com/funky-lobsters/startup-job-tracker/pull/61)).
- **"For you" opens instantly:** the AI's picks are saved per user and shown at once. When the profile or the job list
  changes, the old picks stay on screen while fresh ones load in the background, and **Refresh picks** asks the AI again
  on purpose. If the AI fails, the last picks stay visible with a friendly message
  ([#62](https://github.com/funky-lobsters/startup-job-tracker/issues/62), PR [#63](https://github.com/funky-lobsters/startup-job-tracker/pull/63)).
  On staging it currently doesn't work and shows fake demo jobs; fixing it is first for Sprint 4 ([#91](https://github.com/funky-lobsters/startup-job-tracker/issues/91)).
- **Home page shows the newest jobs** with links and a **See all jobs** button (now part of the redesigned home page)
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
  data (Sprint 2 groundwork: PRs [#47](https://github.com/funky-lobsters/startup-job-tracker/pull/47), [#48](https://github.com/funky-lobsters/startup-job-tracker/pull/48),
  [#51](https://github.com/funky-lobsters/startup-job-tracker/pull/51), [#40](https://github.com/funky-lobsters/startup-job-tracker/pull/40); this sprint: [#66](https://github.com/funky-lobsters/startup-job-tracker/pull/66)).

## What works on staging now

No login needed:
- **[Home](https://funky-lobsters-staging.onrender.com/):** search, role shortcuts, the startups hiring now and the latest jobs.
- **[Jobs](https://funky-lobsters-staging.onrender.com/jobs/):** every open job, newest first, with keyword search and Role / Location / Stage filters.
  Filter by Product or Strategy to see real roles at Ramp, Mercury, Faire and the other startups; **Apply** opens the
  company's own posting. `real_jobs` on [`/health/`](https://funky-lobsters-staging.onrender.com/health/) shows how many real jobs are loaded.
- **[Companies](https://funky-lobsters-staging.onrender.com/companies/)** and each company's page with its jobs.
- [`/26fd193`](https://funky-lobsters-staging.onrender.com/26fd193) and [`/26fd193/stats`](https://funky-lobsters-staging.onrender.com/26fd193/stats) still work.

After logging in (grader accounts: see the submission notes): **Save** jobs, then drag them between columns in
**[Tracker](https://funky-lobsters-staging.onrender.com/tracker/)**; fill in **[Profile](https://funky-lobsters-staging.onrender.com/profile/)**.

**Known problems, first in line for Sprint 4:** "For you" doesn't work on staging yet (cause still being found) and
recommends the fake demo jobs ([#91](https://github.com/funky-lobsters/startup-job-tracker/issues/91)); the 10 fake demo companies still show next to the real ones, including in "Hiring now" on the home page
([#90](https://github.com/funky-lobsters/startup-job-tracker/issues/90)); and the Jobs page is slow because it shows all ~300 jobs at once ([#99](https://github.com/funky-lobsters/startup-job-tracker/issues/99)).

Production was promoted to the same build as staging on Dec 2 (check `commit` on [`/health/`](https://funky-lobsters.onrender.com/health/)), and our own test visits were deleted from its A/B data so it's clean for Kyle's traffic. Any teammate can now promote production with one click: **Actions → Deploy production → Run workflow** in GitHub. It only deploys code whose tests passed and goes green once production runs it ([#106](https://github.com/funky-lobsters/startup-job-tracker/issues/106), PR [#107](https://github.com/funky-lobsters/startup-job-tracker/pull/107)). We built it because Render's free plan allows only one workspace member.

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

- **Fix what we know is broken:** "For you" ([#91](https://github.com/funky-lobsters/startup-job-tracker/issues/91)), remove the fake demo companies
  ([#90](https://github.com/funky-lobsters/startup-job-tracker/issues/90)), and show jobs 30 at a time ([#99](https://github.com/funky-lobsters/startup-job-tracker/issues/99)).
- **Better real data:** more early-stage startups and VC funds, refreshed daily ([#94](https://github.com/funky-lobsters/startup-job-tracker/issues/94)), cleaner role
  types and locations ([#95](https://github.com/funky-lobsters/startup-job-tracker/issues/95)), and a time limit on the import before production is promoted
  ([#69](https://github.com/funky-lobsters/startup-job-tracker/issues/69)).
- **Design follow-ups:** small fixes after the redesign and makeovers of Profile and Tracker
  ([#96](https://github.com/funky-lobsters/startup-job-tracker/issues/96), [#98](https://github.com/funky-lobsters/startup-job-tracker/issues/98), [#93](https://github.com/funky-lobsters/startup-job-tracker/issues/93)).
- **Technical challenge:** code style checks and error tracking ([#52](https://github.com/funky-lobsters/startup-job-tracker/issues/52)) and releasing to production by
  merging a PR ([#60](https://github.com/funky-lobsters/startup-job-tracker/issues/60)).
- **During the A/B runs:** production is already up to date and its A/B data is clean. Don't open the production A/B page or deploy while Kyle's bot is running; before the final run after Sprint 4, deploy the final build and delete test visits again.
