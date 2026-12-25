import re

PATTERNS = {
    "AWS Access Key": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    "GitHub PAT": re.compile(r"\bghp_[A-Za-z0-9]{36}\b"),
    "Stripe Live Key": re.compile(r"\bsk_live_[0-9a-zA-Z]{24,}\b"),
}

DUMMY_MARKERS = ("example", "changeme", "dummy", "fake", "sample", "test_key")