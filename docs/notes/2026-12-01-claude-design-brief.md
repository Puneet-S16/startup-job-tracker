# Brief for Claude Design (paste this in)

- **Date:** 2026-12-01
- **Who:** drafted by Claude for Benjamin
- **Status:** `idea`. Used to explore bolder visuals than our draft style guide. Whatever we like goes back into `2026-12-01-style-guide.md`.

## How to use it

1. Open Claude Design at https://claude.ai/design and log in with your Claude account.
   Note: the standalone Claude Design site closes on **December 14, 2026**, because Claude Design is moving into the main Claude app. If the site points you elsewhere, follow its link.
2. Start a new design project.
3. Drag in the 6 images from `docs/notes/2026-12-01-style-guide-assets/for-claude-design/`:
   our draft v2 as one full-page screenshot (`0-...`), plus 5 mood board screenshots (On headline, Wellfound job page,
   YC company list, HireMe search, Bending Spoons boxes).
4. Paste everything below the line as your first message (also saved as `paste-this-prompt.txt` in the same folder).
5. Screenshot or export what you like and share it with the team. The agent can turn it into the style guide.

Don't paste passwords, API keys or anything from `.env`. The brief below is safe to share.

---

I'm designing a web app with my MBA team at Yale (course project). Please give me design directions I can react to.

**What it is:** a job board and application tracker for Yale MBA students looking for jobs at startups and venture capital funds.
It collects startup jobs in one place, recommends jobs with AI based on your profile, and has a board to track every application
(Saved, Applied, Interviewing, Offer, Rejected). Working name: **Prospect** ("you're a prospect, and you find prospects").

**Who uses it:** MBA students aged 25–35 with backgrounds in consulting, finance, VC, public health and startups.
They're used to polished tools like Notion, Linear and Ramp, and they check it on laptops and phones.

**What we've decided so far** (see the attached full-page screenshot of our draft; the other images are sites we liked):
- Minimal, on a white background (no cream, no dark mode).
- Headlines in the style of on.com: tight, bold, clean sans-serif (we use Inter Tight), body text in Inter.
- Black main buttons, white cards with thin grey borders, generously rounded corners (10px buttons, 16px cards, 28px big boxes).
- Real company logos on every job and company.
- A high-res photo (blue sky, New York skyline, or a bright startup office) behind a white rounded box on the home page.
- Desktop: left side menu with icons. Phone: bottom tab bar.
- Small pill-shaped tags for facts (stage, role type, location). Coloured pills only for application status.
- No purple. Colour should come from photos and logos, not from decoration.

**What we feel is missing:** it still looks a bit generic. We want it to feel more unique and premium, like a tool you'd be proud to show,
while staying clean and uncluttered.

**Please design, in 3 different directions:**
1. **Home page (logged out):** headline "Startup and VC jobs for Yale students", one big search box, role chips (Product, Operations, Strategy, VC / Investing),
   a strip of company logos "Hiring now", and the latest jobs. Try different backgrounds and photo treatments.
2. **Job list:** filters (role type, company stage, location) and job cards with logo, company, one-line company description, job title, 2–3 tags,
   posted date, and a Save button. It must not waste space on a laptop.
3. **Job page:** a header with a background/banner, company logo, job title, key facts, **Save** and **Apply on company site** buttons, then the job description.

**Constraints:**
- It's built with Django templates and the Pico CSS framework, so plain HTML and CSS. No React, no heavy animation.
- Must work on phones (375px wide) and laptops (1280px+).
- Text must be readable (contrast 4.5:1 or more). No text directly on photos.
- Sentence case. Plain words ("Save job", "Apply on company site").
- We only have this data per job: title, company, location, role type, posted date, apply link. Per company: name, website, stage, location, description.
  Don't design around salary, skills or team size yet.

**For each direction, tell me:** the idea in one sentence, the colours (hex), the fonts, and what makes it different from the attached draft.
