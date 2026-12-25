EXCLUDED_DOMAINS = [
    "youtube.com", "youtu.be", "tiktok.com", "instagram.com",
    "facebook.com", "twitter.com", "x.com", "reddit.com",
    "pinterest.com", "quora.com",
]

# Known consumer health/wellness blogs and news aggregators that
# repeatedly get flagged as non-peer-reviewed by Reviewer. Filtering
# these at crawl time is more reliable than asking the LLM to remove
# them after they're already woven into a draft.
NON_SCHOLARLY_DOMAINS = [
    "longevitynotes.org", "medicaldaily.com", "insidetracker.com",
    "healthline.com", "webmd.com", "verywellhealth.com",
    "menshealth.com", "womenshealthmag.com",
]


def is_citable_source(url: str, strict: bool = False) -> bool:
    """Reject video/social platforms. If strict=True, also reject known
    non-scholarly consumer health blogs/aggregators."""
    url_lower = url.lower()
    if any(domain in url_lower for domain in EXCLUDED_DOMAINS):
        return False
    if strict and any(domain in url_lower for domain in NON_SCHOLARLY_DOMAINS):
        return False
    return True