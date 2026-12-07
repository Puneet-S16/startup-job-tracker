"""Group raw job-board locations into a short list of places for the Location filter (issue #117).

Job boards write the same city many ways: "New York", "New York, NY", "New York City, NY", "New York, NY (HQ) (Remote)",
"San Francisco, CA, New York, NY, Portland, OR, or Remote within United States"... Filtering on the exact text missed
most jobs, so the filter now works with places:

- Each known place has a short name and a pattern (any case) that finds it inside a location. A job listed in several
  cities belongs to each of them, and anything that mentions "remote" also belongs to **Remote**.
- A location that names no known city (e.g. "Hyderabad", "Europe (Remote)") still gets a place of its own, made from
  its first part, so no job disappears from the filter.

Pure functions, no database: the view calls them on the jobs it already loaded.
"""

import re

# (key used in the address, label shown in the dropdown, pattern that finds it in a location text)
KNOWN_PLACES = [
    ("new-york", "New York", r"\bnew york\b|\bnyc\b|\bbrooklyn\b|\bmanhattan\b"),
    ("san-francisco", "San Francisco", r"\bsan francisco\b|\bsf bay\b|\bbay area\b"),
    ("boston", "Boston", r"\bboston\b|\bcambridge, ma\b"),
    ("new-haven", "New Haven", r"\bnew haven\b"),
    ("washington-dc", "Washington, D.C.", r"\bwashington,? d\.?c\b|\bwashington dc\b"),
    ("chicago", "Chicago", r"\bchicago\b"),
    ("austin", "Austin", r"\baustin\b"),
    ("seattle", "Seattle", r"\bseattle\b"),
    ("los-angeles", "Los Angeles", r"\blos angeles\b"),
    ("pittsburgh", "Pittsburgh", r"\bpittsburgh\b"),
    ("portland", "Portland", r"\bportland\b"),
    ("toronto", "Toronto", r"\btoronto\b"),
    ("london", "London", r"\blondon\b"),
    ("berlin", "Berlin", r"\bberlin\b"),
    ("stockholm", "Stockholm", r"\bstockholm\b"),
    ("singapore", "Singapore", r"\bsingapore\b"),
    ("sydney", "Sydney", r"\bsydney\b"),
    ("mexico-city", "Mexico City", r"\bmexico city\b"),
]
REMOTE = ("remote", "Remote")
_PATTERNS = [(key, label, re.compile(pattern, re.IGNORECASE)) for key, label, pattern in KNOWN_PLACES]
_LABELS = {key: label for key, label, _ in KNOWN_PLACES} | {REMOTE[0]: REMOTE[1]}


def _slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def places_in(location):
    """The places a location belongs to, as {key: label}. Never empty for a non-blank location."""
    text = location or ""
    found = {key: label for key, label, pattern in _PATTERNS if pattern.search(text)}
    if re.search(r"\bremote\b", text, re.IGNORECASE):
        found[REMOTE[0]] = REMOTE[1]
    if not any(key != REMOTE[0] for key in found):
        # No known city: use the first part, without "(Remote)", "(HQ)" etc., e.g. "Hyderabad", "Europe", "India".
        base = re.sub(r"\([^)]*\)", " ", text).split(",")[0].split(";")[0]
        base = " ".join(base.split())
        if base and not re.search(r"\bremote\b", base, re.IGNORECASE):
            found.setdefault(_slug(base), base)
    return found


def place_options(location_counts):
    """Dropdown choices from {raw location: number of jobs}: [(key, label, number of jobs)], biggest places first.

    A job listed in two places counts once in each of them. "Remote" comes after the cities.
    """
    totals, labels = {}, {}
    for location, count in location_counts.items():
        for key, label in places_in(location).items():
            totals[key] = totals.get(key, 0) + count
            labels.setdefault(key, label)
    ordered = sorted(totals, key=lambda key: (key == REMOTE[0], -totals[key], labels[key]))
    return [(key, labels[key], totals[key]) for key in ordered]


def resolve_place(value, option_keys):
    """The place key for an address value, or "". Accepts a key ("new-york") or, for old links, raw text
    ("New York, NY"), which is mapped to its first city (or Remote). Unknown values are ignored."""
    value = (value or "").strip()
    if value in option_keys:
        return value
    places = places_in(value)
    for key in places:
        if key != REMOTE[0] and key in option_keys:
            return key
    return REMOTE[0] if REMOTE[0] in places and REMOTE[0] in option_keys else ""
