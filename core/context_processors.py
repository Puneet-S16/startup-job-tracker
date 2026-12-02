"""Values every page's layout (templates/base.html) needs."""

# Which menu item (sidebar on laptops, tab bar on phones) to highlight, by the page's URL name (issue #70).
NAV_SECTIONS = {
    "home": "home",
    "jobs:list": "jobs",
    "jobs:detail": "jobs",
    "jobs:company_list": "companies",
    "jobs:company_detail": "companies",
    "recommendations:list": "for_you",
    "tracker:list": "tracker",
    "profiles:edit": "profile",
}


# The five menu items, in order: (section and icon name, label, URL name).
NAV_ITEMS = [
    ("home", "Home", "home"),
    ("jobs", "Jobs", "jobs:list"),
    ("companies", "Companies", "jobs:company_list"),
    ("for_you", "For you", "recommendations:list"),
    ("tracker", "Tracker", "tracker:list"),
]


def nav(request):
    match = getattr(request, "resolver_match", None)
    return {
        "nav_items": NAV_ITEMS,
        "nav_section": NAV_SECTIONS.get(match.view_name if match else "", ""),
    }
