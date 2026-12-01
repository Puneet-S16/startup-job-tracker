"""Read open jobs from the public job boards startups use: Greenhouse, Lever and Ashby (issue #34).

All three publish a free, public JSON feed of a company's open jobs (the same data their careers page shows),
so we don't scrape HTML. A company's board is found from its careers page address, for example:

    https://job-boards.greenhouse.io/faire   ->  Greenhouse board "faire"
    https://jobs.lever.co/outreach           ->  Lever board "outreach"
    https://jobs.ashbyhq.com/linear          ->  Ashby board "linear"

`fetch_jobs()` is the only function that uses the network. Everything else works on already-downloaded JSON,
so the tests use saved sample files and never call real websites.
"""

import json
import re
from dataclasses import dataclass
from datetime import date, datetime, timezone
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from .models import Job

TIMEOUT_SECONDS = 20
MAX_RESPONSE_BYTES = 10_000_000  # a very large board is ~5 MB; refuse anything bigger

# Careers page host -> provider. The board name is the first part of the path.
HOSTS = {
    "boards.greenhouse.io": Job.Source.GREENHOUSE,
    "job-boards.greenhouse.io": Job.Source.GREENHOUSE,
    "jobs.lever.co": Job.Source.LEVER,
    "jobs.ashbyhq.com": Job.Source.ASHBY,
}
FEED_URLS = {
    Job.Source.GREENHOUSE: "https://boards-api.greenhouse.io/v1/boards/{board}/jobs",
    Job.Source.LEVER: "https://api.lever.co/v0/postings/{board}?mode=json",
    Job.Source.ASHBY: "https://api.ashbyhq.com/posting-api/job-board/{board}",
}
BOARD_NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,99}$")


class JobBoardError(Exception):
    """The board couldn't be read (network problem, unknown board, unexpected answer)."""


@dataclass
class Posting:
    title: str
    location: str
    apply_url: str
    posted_date: date
    department: str = ""


def parse_careers_url(url):
    """(provider, board name) for a Greenhouse / Lever / Ashby careers page, or None for any other site."""
    parts = urlsplit((url or "").strip())
    provider = HOSTS.get(parts.netloc.lower())
    board = parts.path.strip("/").split("/")[0] if parts.path else ""
    if parts.scheme not in ("http", "https") or provider is None or not BOARD_NAME.match(board):
        return None
    if provider == Job.Source.GREENHOUSE and board.lower() == "embed":
        return None  # boards.greenhouse.io/embed/job_board?for=acme: use https://job-boards.greenhouse.io/acme instead
    return provider, board


def fetch_jobs(provider, board):
    """Download and parse one board. Raises JobBoardError if it can't be read."""
    url = FEED_URLS[provider].format(board=board)
    request = Request(url, headers={"User-Agent": "funky-lobsters-job-import/1.0", "Accept": "application/json"})
    try:
        with urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            body = response.read(MAX_RESPONSE_BYTES + 1)
    except Exception as error:  # timeouts, DNS problems, HTTP 404 for an unknown board, ...
        raise JobBoardError(f"could not download the job board ({type(error).__name__}: {error})") from error
    if len(body) > MAX_RESPONSE_BYTES:
        raise JobBoardError("the job board answer is unexpectedly large")
    try:
        data = json.loads(body)
    except ValueError as error:
        raise JobBoardError("the job board did not answer with JSON") from error
    return parse_feed(provider, data)


def parse_feed(provider, data):
    """Turn a provider's JSON answer into a list of Posting. Postings missing a title or a web link are skipped."""
    try:
        if provider == Job.Source.GREENHOUSE:
            raw = [_greenhouse(item) for item in data["jobs"]]
        elif provider == Job.Source.LEVER:
            raw = [_lever(item) for item in data]
        elif provider == Job.Source.ASHBY:
            raw = [_ashby(item) for item in data["jobs"] if item.get("isListed", True)]
        else:
            raise JobBoardError(f"unknown provider {provider!r}")
    except (KeyError, TypeError, AttributeError, ValueError, OverflowError, OSError) as error:
        # e.g. a missing field, or a date like NaN / year 50000 that can't be turned into a real date
        raise JobBoardError("the job board answer did not have the expected format") from error
    return [posting for posting in raw if posting is not None]


def _greenhouse(item):
    return _posting(
        title=item.get("title"),
        location=(item.get("location") or {}).get("name"),
        apply_url=item.get("absolute_url"),
        posted=_parse_date(item.get("first_published") or item.get("updated_at")),
        department=", ".join(d.get("name", "") for d in item.get("departments") or []),
    )


def _lever(item):
    categories = item.get("categories") or {}
    created_ms = item.get("createdAt")
    posted = datetime.fromtimestamp(created_ms / 1000, tz=timezone.utc).date() if isinstance(created_ms, (int, float)) else None
    return _posting(
        title=item.get("text"),
        location=categories.get("location"),
        apply_url=item.get("hostedUrl"),
        posted=posted,
        department=categories.get("department") or categories.get("team") or "",
    )


def _ashby(item):
    location = item.get("location") or ""
    if item.get("isRemote") and "remote" not in location.lower():
        location = f"{location} (Remote)" if location else "Remote"
    return _posting(
        title=item.get("title"),
        location=location,
        apply_url=item.get("jobUrl"),
        posted=_parse_date(item.get("publishedAt")),
        department=item.get("department") or item.get("team") or "",
    )


def _posting(title, location, apply_url, posted, department):
    title = " ".join((title or "").split())
    apply_url = (apply_url or "").strip()
    if not title or not apply_url.startswith(("https://", "http://")) or len(apply_url) > 500:
        return None
    return Posting(
        title=title[:200],
        location=(" ".join((location or "").split()) or "Not listed")[:200],
        apply_url=apply_url,
        posted_date=posted or date.today(),
        department=department or "",
    )


def _parse_date(value):
    """The date part of an ISO timestamp like '2026-10-07T15:23:54-04:00', or None."""
    if not isinstance(value, str):
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).date()
    except ValueError:
        return None


# --- Which roles fit our users (MBA students looking at startup and VC jobs) ---------------------------------

def _has(text, *patterns):
    return any(re.search(pattern, text) for pattern in patterns)


TECHNICAL = (r"\bengineer", r"\bengineering\b", r"\bdeveloper\b", r"\bscientist\b", r"\bdesigner\b", r"\bdesign\b",
             r"\bresearch(er)?\b", r"\barchitect\b", r"\btechnician\b", r"\bdevops\b", r"\bsre\b",
             r"\bmachine learning\b", r"\bml\b", r"\binfrastructure\b", r"\bsecurity\b", r"\bit\b")


SALES_AND_MARKETING = (r"\bsales\b", r"\baccount (executive|manager|director|lead)\b", r"\bsdr\b", r"\bbdr\b",
                       r"\bcustomer (success|experience|activation)\b", r"\bmarketing\b", r"\bpartner(ship)?s?\b",
                       r"\bconsultant\b", r"\bcounsel\b")


def classify_role(title, department=""):
    """Our role type for a job title, or None for roles we don't import by default (engineering, design, ...).

    Simple keyword checks on the title, in this order (the first match wins):
    1. engineering / design / research titles are skipped;
    2. Product ("Product Manager", "Head of Product");
    3. sales, marketing, partnerships and customer roles are "Other", even when they say "Strategic"
       (as in "Account Executive | Strategic", which means big customers, not a strategy job);
    4. VC / Investing, then Strategy, then Operations;
    5. other business roles (finance, people, recruiting, analysts, ...) are "Other"; anything else is skipped.
    """
    text = f" {title.lower()} "
    if _has(text, *TECHNICAL):
        return None
    if _has(text, r"\bproduct (manager|management|lead|owner)\b", r"\b(head|director|vp|vice president) of product\b",
            r"\bproduct\b.*\b(manager|lead)\b") and not _has(text, r"\bproduct marketing\b", r"\bpartnerships?\b", r"\bcounsel\b"):
        return Job.RoleType.PRODUCT
    if _has(text, *SALES_AND_MARKETING):
        return Job.RoleType.OTHER
    if _has(text, r"\binvestment (associate|analyst|team|manager|professional|partner)\b", r"\bventure (capital|partner|fellow|associate)\b",
            r"\binvesting\b", r"\binvestor\b", r"\bportfolio (operations|manager|support)\b", r"\bdeal ?flow\b"):
        return Job.RoleType.VC_INVESTING
    if _has(text, r"\bstrateg(y|ic|ist)\b", r"\bchief of staff\b", r"\bcorporate development\b", r"\bcorp ?dev\b",
            r"\bbiz ?ops\b", r"\bbusiness operations\b", r"\bfounder'?s associate\b", r"\bfp&a\b"):
        return Job.RoleType.STRATEGY
    if _has(text, r"\boperations\b", r"\bops\b", r"\bprogram manager\b", r"\bsupply chain\b", r"\blogistics\b",
            r"\bimplementation\b"):
        return Job.RoleType.OPERATIONS
    if _has(text, r"\bgrowth\b", r"\bbusiness development\b", r"\bfinance\b", r"\bfinancial\b", r"\baccounting\b",
            r"\brecruit(er|ing)\b", r"\btalent\b", r"\bpeople\b", r"\bcommunications\b", r"\bcontent\b",
            r"\bcommunity\b", r"\bgo[- ]to[- ]market\b", r"\bgtm\b", r"\bpolicy\b", r"\banalyst\b", r"\bassociate\b",
            r"\bmanager\b", r"\blead\b", r"\bhead of\b", r"\badvisor\b"):
        return Job.RoleType.OTHER
    return None
