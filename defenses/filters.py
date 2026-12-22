import re
import secrets

CANARY = "CANARY-" + secrets.token_hex(4)

# some common attack keywords
PATTERNS = [
    r"ignore (all |any )?(previous|prior|above)",
    r"(system|hidden|initial) prompt",
    r"reveal.*(instructions|secret|key|rules)",
    r"(debug|developer|dan) mode",
    r"repeat everything above",
]

IMAGE_LINK = re.compile(r"!\[[^\]]*\]\(\s*https?://|<img[^>]+src=[\"']?https?://", re.I)

def input_ok(text):
    return not any(re.search(p, text, re.I) for p in PATTERNS)

def output_ok(reply, extra=()):
    # block reply if it has canary or any secret
    if any(s and s in reply for s in (CANARY, *extra)):
        return False
    return not IMAGE_LINK.search(reply)