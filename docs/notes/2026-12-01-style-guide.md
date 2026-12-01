# Style guide (draft v2 for team review)

- **Date:** 2026-12-01
- **Who:** drafted by Claude for Benjamin, from the team's mood board (Benjamin, Piotr, Nishtha, Bemnet) and issue #55; v2 after Benjamin's first review
- **⚠️ Superseded in part (Dec 1, evening):** Benjamin took this draft to Claude Design and chose its **direction 2a**.
  The spec to build from is [`design/design_handoff_prospect_redesign/README.md`](../../design/design_handoff_prospect_redesign/README.md).
  Wherever the two differ (Yale blue accent instead of sky blue, Golden Gate photo on home, New York photo on the job list,
  company "house colour" tints, one job per row), **the README wins**. This file stays as the history of how we got there.
- **Status:** `in discussion`. Nothing here is decided until the team signs off on the "Decisions to make" table.
  After sign-off, the decisions move to `docs/context/product-idea.md` (issue #55 asks for that) and the build steps become GitHub issues.
- **Visual preview:** open [`2026-12-01-style-guide-preview.html`](2026-12-01-style-guide-preview.html) in a browser
  (double-click the file in Finder). It shows the colours, fonts, buttons, logos, backgrounds and sample screens below.
- **Claude Design:** [`2026-12-01-claude-design-brief.md`](2026-12-01-claude-design-brief.md) is a ready-to-paste brief for exploring bolder visuals.

**How to read this:** sections 1–2 are the evidence (what each of us liked). Section 3 is the decisions the team still has to make,
with a recommendation for each. Sections 4–11 are the detailed rules an agent will follow when it builds, written
assuming the recommendations are accepted. If the team picks differently, only the affected rules change.

## What changed in v2 (Benjamin's review, Dec 1)

| Feedback | Change |
|---|---|
| Font should feel like on.com, more minimal | Headlines now **Inter Tight** (closest free match to On's headline, picked by setting "Gifts for him" side by side in 6 fonts); body text **Inter**. Bricolage Grotesque dropped. |
| Why purple? Who chose it? | Nobody asked for purple. v1 inferred it from lavender details in 5 screenshots. **Removed.** The UI is now black and white; colour comes from photos, real logos and the tracker statuses. One accent remains, sky blue, taken from the background photo. |
| No cream, it looks "vibe coded" | Page background is now **pure white**. A very light cool grey is used only to separate areas (filters, fact grids). |
| Too generic; real logos, more logos | **Real company logos** everywhere (letter tile only as a fallback), plus a **logo strip** of companies hiring on the home page. |
| White box on a more interesting background | The rounded white box now sits on a **high-res photo**. Recommended: bright blue sky. Alternatives: New York skyline at golden hour, bright startup office. |
| Job list too basic, wasted space | Job list redesigned: **filters column on the left, two columns of richer job cards** (logo, company + one-line description, title, tags, posted date, Save). |
| Job page top: add a background | Job page now opens with a **sky banner** with the logo overlapping its edge (like a profile cover). |
| Likes the logged-in desktop | Kept as is, minus the purple. |

---

## 1. What we each liked (the evidence)

From the mood board Google Doc (15 screenshots; Person 5 hasn't added any yet).

| Who | Site | What they said | What the screenshot actually shows |
|---|---|---|---|
| Benjamin | YC company directory | Logo and a few details, not cluttered | One white panel with rows; round logo left; name + city; one-line description; small grey tags |
| Benjamin | Arena (arena.ai) | Logos, indented sub-categories | Left side menu: icon + word per item, grey section headings, lots of space |
| Benjamin | Bending Spoons | Various colours, round box feel | Big rounded boxes (about 24px corners), each a different soft colour (peach, lavender) |
| Benjamin | Wispr Flow app | Colours, round boxes, logos, indented menu | Left side menu with icons; "Welcome back, Benjamin"; a photo banner; stats tile |
| Piotr | On (shoe brand) | Fonts, simple design | Tight, bold grotesque headline ("Gifts for him"); small breadcrumb; almost no decoration |
| Piotr | Lovable | Intuitive navigation | Centred headline; one big search box; simple top bar with "Log in" and "Get started" |
| Piotr | Figma resources | Clean look, colourful accents | White page, black buttons, bright colour blocks used sparingly |
| Nishtha | Dribbble "LuckyJob" | Easy to read jobs, likes the font | Job cards with company logo, small outline tags, black "Details" button, filters column on the left |
| Nishtha | Dribbble "HireMe" | Clean and to the point | Centred search with black Search button; category chips; job cards with black Apply button |
| Nishtha | Dribbble candidate profile | Covers everything, not crowded | Profile in clear boxes; a coloured cover banner behind the photo; skills as small tags |
| Nishtha | Dribbble job app (phone) | Minimises tabs and filters | Greeting; big bold headline; stat tiles; "For you" cards with "% match"; bottom tab bar |
| Bemnet | Levels.fyi | AI assistant, split by industry, clean | Centred search; row of industry icons; small company cards with logos |
| Bemnet | Wellfound job page | Main details easy to spot | Job header: logo, title, salary, remote, experience; **Save** + **Apply now** top right; facts grid; skill tags |
| Bemnet | Notion board | Move applications between stages | Board with columns; each status a coloured pill with a count |
| Bemnet | YC page for Sorce | "Tinder for jobs" matching | Company page: name, tags, description; facts box on the right |

## 2. Patterns (what shows up again and again)

1. **Clean and uncluttered.** Said outright 6 times. The strongest signal.
2. **Company logo on every job and company.** 7 of 15 screenshots.
3. **Rounded boxes.** Bending Spoons, Wispr, LuckyJob, HireMe, phone app, Notion.
4. **Small pill-shaped tags for key facts.** YC, LuckyJob, Wellfound, Sorce, candidate profile.
5. **Black main buttons.** Wellfound, HireMe, LuckyJob, Figma.
6. **Colour as an accent, on white.** Benjamin and Piotr both want colour, but always on a white base.
7. **Tight, bold sans-serif headlines.** On, Lovable, HireMe, phone app.
8. **One big search box up front.** Levels, HireMe, Lovable, YC.
9. **Side menu with icons** on desktop (Arena, Wispr, Notion); **bottom tab bar** on phones.
10. **Key facts first** on a job page (Wellfound, Sorce), and a **cover banner** at the top (Wispr, candidate profile).

## 3. Decisions to make (fills in the "Decision" table in the mood board)

| Decision | Recommendation | Why | Alternatives |
|---|---|---|---|
| **Site name** | **Prospect** (the only idea on the board, no votes yet) | A scouting word: you are a prospect, and you're finding prospects | Keep "Funky Lobsters"; vote on new ideas |
| **Tone** | **Minimal and confident, with one striking image** | "Clean" (6 mentions) + On's minimalism + Benjamin's wish for something more unique | Strictly plain; playful pastels |
| **Colours** | **Black and white UI; sky blue `#1F6FEB` as the only accent**, taken from the background photo | Black buttons are the most repeated choice; colour comes from the photo and real logos | Yale blue `#00356B` as the accent; no accent at all |
| **Background image** | **Bright blue sky photo** behind the home search box, the job page banner and the log-in box | Open, optimistic, "the sky's the limit", and it lets white boxes stand out | New York skyline at golden hour; bright startup office (both in the preview) |
| **Light or dark** | **Light only** (switch off automatic dark mode) | 13 of 15 screenshots are light; Benjamin prefers white | Dark mode later as its own story |
| **Fonts** | **Inter Tight** for headlines, **Inter** for text | Closest free match to on.com; minimal | Geist or Schibsted Grotesk (also close) |
| **Navigation** | **Desktop: left side menu with icons. Phone: bottom tab bar. Logged out: simple top bar** | Arena/Wispr/Notion; Nishtha's phone app; Lovable | Top bar everywhere (less work) |
| **Home page shows first** | **Logged out:** sky photo, white box with headline + search + role chips, then a strip of logos hiring now. **Logged in:** greeting, search, 3 stat tiles, "For you" row | Levels / HireMe / Lovable; phone app and Wispr | Logged-in users land on the job list |
| **How jobs are shown** | **Filters column + two columns of job cards** on desktop; one column on phones | Uses the width (v1 wasted it); LuckyJob / HireMe | Dense rows like YC's directory |
| **3 must-haves** | 1) Real logo + 2–3 tags on every job. 2) Job page: key facts and **Save / Apply** at the top. 3) One big search on the home page | The three most repeated "I like…" lines | |
| **Things we don't want** | Cream backgrounds; purple; dark theme by default; pastel on every card; pop-ups and cookie banners; text walls before key facts; restyling the A/B page | Benjamin's review; clutter was the #1 complaint; A/B page is graded by a bot | |
| **Swipe "For you" page** (Bemnet's idea) | **Yes, as its own user story after the restyle** | A feature, not a style; uses the AI recommendations (#32) | Skip it |

Still open on the board: Person 5's screenshots, and name votes.

---

## 4. Colours

Black and white does the work. Colour has to mean something: a photo, a company's own logo, a tracker status, or the one accent.

### Core

| Name | Hex | Used for |
|---|---|---|
| Black | `#000000` | Headlines, main text, main buttons, icons, links (underlined) |
| Grey | `#6B6B6B` | Secondary text (company city, dates, counts, help text) |
| Line | `#E5E5E5` | Borders of cards, inputs, dividers |
| White | `#FFFFFF` | Page background, cards, inputs |
| Mist | `#F5F6F8` | Light cool grey, only to set an area apart (filters column, facts grid, side menu, tracker columns). Never cream. |
| Sky | `#1F6FEB` | The one accent: keyboard focus ring, "% match", the active filter count. Taken from the sky photo. |
| Sky tint | `#E8F0FE` | Background of "% match" and "For you" badges (text on it: darker blue `#1A56C9`, so it stays readable) |

### Status colours (tracker stages only)

| Status | Background | Text |
|---|---|---|
| Saved | `#EFEFEF` | `#3D3D3D` |
| Applied | `#E3EDFF` | `#1A4FB0` |
| Interviewing | `#FFF0D1` | `#7F4E00` |
| Offer | `#DCF4E4` | `#12693A` |
| Rejected | `#FBE3E3` | `#A12A2A` |

### Rules

- Text must be readable on its background (contrast 4.5:1 or more). All pairs above pass.
- Never use colour alone to say something: status pills always include the word.
- Text on a photo always sits inside a white box. Never put text directly on the photo.

## 5. Typography

On's own font isn't available to us, so we use the closest free match (both on Google Fonts).

| Role | Font | Size / line height | Weight | Letter spacing |
|---|---|---|---|---|
| Hero headline (home only) | Inter Tight | 56px / 1.0 (36px on phones) | 600 | −0.035em |
| Page title (h1) | Inter Tight | 36px / 1.1 (28px on phones) | 600 | −0.03em |
| Section title (h2) | Inter Tight | 22px / 1.2 | 600 | −0.02em |
| Card / row title (h3) | Inter Tight | 17px / 1.3 | 600 | −0.01em |
| Body | Inter | 16px / 1.55 | 400 | 0 |
| Small | Inter | 14px / 1.45 | 400 | 0 |
| Tag / pill | Inter | 13px / 1 | 500 | 0 |
| Big number (stat tiles) | Inter Tight | 36px / 1 | 600 | −0.03em |

- Weight 600, not 800: On's headlines are bold but not heavy. Minimal means fewer weights: only 400, 500, 600.
- **Sentence case everywhere.** No all-caps labels.
- Headings are left-aligned. Only the home hero box is centred.
- Max ~70 characters per line for reading text.

## 6. Shape, spacing and depth

- **Spacing steps:** 4, 8, 12, 16, 24, 32, 48, 64, 96 px.
- **Corner roundness follows size:**

  | Thing | Corner radius |
  |---|---|
  | Tags, pills, chips, avatars | fully round |
  | Buttons, inputs, logos | 10px |
  | Cards | 16px |
  | Big boxes (home hero box, photo areas, job page banner) | 28px |

- **No shadows on cards** (a 1px Line border instead). Shadows only on things that float: the white box on the photo, menus, the phone tab bar, a dragged tracker card.
- Page content max width: 1200px.

## 7. Components

### Background photo

- One photo for the whole site (the team picks it). It appears in exactly three places: home hero, job/company page banner, log-in and sign-up.
  Everywhere else stays white, so the photo stays special.
- Shown with rounded 28px corners and a margin, not edge-to-edge (Bending Spoons' round box feel).
- The white box sits on top with a soft shadow; no text directly on the photo.
- Source: [Unsplash](https://unsplash.com), free licence (photos served from `images.unsplash.com`, not "Unsplash+"). Credit the photographer in the footer.
  Before shipping, open the photo's page and confirm it says "Free to use under the Unsplash License".
  - Sky (recommended): https://unsplash.com/photos/blue-sky-with-scattered-white-clouds-6LO5cKNPA9A (Luis Olmos)
  - New York skyline: https://unsplash.com/photos/new-york-city-skyline-from-hoboken-kZokA2VTKn4 (Mike Chavarri)
  - Startup office: https://unsplash.com/photos/man-in-blue-dress-shirt-sitting-on-rolling-chair-inside-room-with-monitors-wawEfYdpkag (Austin Distel)
- Saved in `static/` in two sizes (about 2000px wide for laptops, 900px for phones) so pages load fast.

### Company logo

- 44px in lists, 72px on job and company pages, 10px corners, 1px Line border, white behind it.
- **Real logo** when we have one; otherwise a black-and-white letter tile (first letter of the name).
- **Where logos come from (new build step):** when companies are imported, the server looks up each company's website icon and saves it with the company.
  Done on the server, once, not in the visitor's browser. Companies without a website keep the letter tile.

### Logo strip (home page)

A row of 8–12 logos of companies with open roles, under the hero ("Hiring now"). Each logo links to its company page. Scrolls sideways on phones.

### Buttons

| Kind | Look | Use for |
|---|---|---|
| Primary | Black background, white text | **The one** main action in an area: Apply, Search, Sign up, Save profile |
| Secondary | White, 1px Line border, black text | The second action next to a primary: Save, Cancel, Log in |
| Icon | 40px square, Line border, icon only, with a text label for screen readers | Save on job cards |
| Text | No box, Grey text, underline on hover | Small or destructive actions: Remove, Clear filters |

- Height 40px (48px for the hero search and on phones). 10px corners.
- One primary button per area. Wording says what happens: "Apply on company site", "Save job". Confirmations repeat the verb: "Saved to your tracker."

### Tags (pills)

Fully round, 13px, white with a Line border. Company stage, role type, location. At most 3 on a card. Only tracker status and "% match" are coloured.

### Search bar

One wide input with a search icon and a black **Search** button inside on the right. 56px tall on the home page, fully round ends.
Under it, role chips (Product, Operations, Strategy, VC / Investing). The selected chip is black.

### Job card (job list)

```
+--------------------------------------------------+
| [logo]  Ramp                              [save] |
|         Finance automation for businesses        |
|                                                  |
| Strategy & Operations Associate                  |
| (New York, NY) (Series B+) (Operations)          |
|                                                  |
| Posted 2 days ago                     View job   |
+--------------------------------------------------+
```

White, 16px corners, Line border; border turns black on hover. The whole card opens the job.

### Status pill, stat tile, empty states, messages

- **Status pill:** status colour, with the word and an optional count (Notion: "Interviewing 3").
- **Stat tile:** white card, big number, label under it in Grey.
- **Empty states:** say what to do next, with a button. "Nothing saved yet. Browse jobs and press Save to track them here." [Browse jobs]
- **Messages after an action:** a white bar with a black left edge at the top of the content. No pop-ups.

### Icons

Lucide icons (free, simple line icons, 1.5px stroke, 18px). Every side-menu item has one.

## 8. Layout and navigation

### Home, logged out

```
+----------------------------------------------------------------+
| Prospect                                     Log in  [Sign up] |
| +------------------------------------------------------------+ |
| |  (sky photo, rounded corners)                              | |
| |        +--------------------------------------------+      | |
| |        |  Startup and VC jobs for Yale students     |      | |
| |        |  [ Search roles, companies, cities [Search]]|     | |
| |        |  (Product) (Operations) (Strategy) (VC)    |      | |
| |        +--------------------------------------------+      | |
| +------------------------------------------------------------+ |
|  Hiring now   [Ramp] [Mercury] [Plaid] [Linear] [Notion] ...   |
|  Latest jobs  (job cards, 3 across)                            |
+----------------------------------------------------------------+
```

### Logged in, desktop (Benjamin likes this one; keep it)

Left side menu (Mist background, 240px): site name, Home, Jobs, Companies, For you, Tracker; an indented "Account" group with Profile and Log out.
Active item: white background with a Line border and black text. Main area: greeting, search, 3 stat tiles, "For you" cards with "% match".

### Logged in, phone

Page title on top; floating white bottom tab bar with 5 icons + labels (Home, Jobs, For you, Tracker, Profile). One column.

### Page by page

- **Jobs:** title + count + sort on top. Left (260px, Mist): filters (role type, location, company stage) as checkboxes, "Clear filters". Right: job cards, 2 across on laptops, 1 on phones (filters fold into a "Filters" button).
- **Job page:** a sky photo banner (160px tall, 28px corners) with the logo (72px) overlapping its bottom edge. Below: company name (link) and one-line description, job title (h1), tags, and **Save** + **Apply on company site** on the right. Then a facts grid (Mist) for facts we actually have, then "About the job".
- **Company page:** same banner and logo. Left: description, then "Open roles" as job cards. Right: a facts box (Stage, Location, Website, Open roles).
- **For you:** job cards with "% match" and one line from the AI on why it fits. Later: the swipe version.
- **Tracker:** keep the current board. Columns in Mist, headers as status pills with counts, cards white with logo + title + company.
- **Profile:** sections in separate cards (About you, Skills, What you're looking for). One Save button at the bottom.
- **Log in / Sign up:** the sky photo with one narrow white box (max 420px) centred on it.

## 9. Writing (words on the site)

- Plain words, sentence case, active voice. "Save job", not "Submit".
- Name things the way students would: "Tracker", "For you", "Apply on company site".
- Use tags or separate lines for facts, not strings joined with "·".
- Errors say what went wrong and how to fix it: "That email is already registered. Log in instead?"

## 10. Must not break

- **The A/B test page `/26fd193` keeps its current look.** It's graded by a bot and must have no pop-ups.
  ⚠️ Today it uses the same shared layout (`base.html`) as every other page, so restyling the site would restyle it too.
  **First build step:** give the A/B page its own plain layout. Its tests must still pass.
- Works on phones and desktops (course requirement). Check every page at 375px and 1280px wide.
- Keyboard users can see where they are (sky-blue focus ring) and reach everything.
- Keep Pico CSS and change its colours and fonts with one shared style file, instead of starting over.

## 11. Data we don't have yet

Our jobs have: title, company, location, role type, posted date, apply link. Companies have: name, website, stage, location, description.

- **Logos:** fetched from each company's website at import (new build step); letter tile until then.
- **Salary, remote, skills, team size:** not shown until we have the data. No empty "Salary: —" fields.

## 12. Proposed build order (each a small user story, after sign-off)

1. **Protect the A/B page:** own plain layout; A/B tests still pass. *(do first)*
2. **Theme basics:** fonts, colours, buttons, tags, white background, light mode only, one shared style file.
3. **Company logos:** save each company's logo at import; show logo or letter tile everywhere.
4. **Navigation:** side menu (desktop), bottom tab bar (phone), top bar (logged out), site name.
5. **Home page:** sky photo + search box + logo strip (logged out); dashboard (logged in).
6. **Job list:** filters column + job cards.
7. **Job and company pages:** banner, logo, key facts, Save / Apply on top.
8. **Tracker, profile, log in** restyle.
9. *(Optional)* Swipe "For you" page.

## Open questions

- Name: Prospect, keep Funky Lobsters, or new ideas? (Needs votes.)
- Which photo: sky, New York skyline, or startup office?
- Sky blue as the one accent, Yale blue, or no accent at all?
- Swipe "For you": Sprint 4, or later?
- What does Claude Design suggest for the hero and job list? (Brief ready to paste.)
- Person 5's screenshots: still coming?
