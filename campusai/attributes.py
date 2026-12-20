"""Necessary evidence conditions for explicit attributes, never sufficient on their own."""
import re

# Match evidence for the requested attribute, independently of the document topic.
_REQUIREMENTS = [
    (r"\b(?:payment (?:mode|method|options?)|mode of payment|how (?:do|can|should|must) (?:i|we|students) pay)\b",
     r"\b(?:upi|cards?|cheques?|cash|bank transfer|demand draft|online|electronic payment|net banking|payment portal|wire transfer)\b"),
    (r"\bresolution\b.*\b(?:camera|video|image|surveillance)\b|\b(?:camera|video|image)\s+resolution\b",
     r"\b(?:\d+\s*(?:pixels?|mp|megapixels?|[xp]\d*)|hd|uhd|full hd|4k)\b"),
    (r"\bgrace\s+marks?\b", r"\bgrace\s+marks?\b"),
    (r"\bchallenge\s+(?:courses?|exam(?:ination)?s?)\b", r"\bchallenge\b"),
    (r"\bactivity\s+points?\b", r"\bactivity\s+points?\b"),
    (r"\bcolou?rs?\b", r"\b(?:black|blue|red|green|white|purple|yellow|orange|grey|gray|any colou?r|no colou?r restriction)\b"),
    (r"\b(?:courier|postal service|shipping method|delivery service)\b",
     r"\b(?:couriers?|registered (?:post|mail)|speed post|postal service|by post|DHL|FedEx)\b"),
    (r"\b(?:font size|type size|size of (?:the )?(?:font|text)|how (?:large|big) (?:should|must) (?:the )?text)\b",
     r"\b(?:\d+(?:\.\d+)?\s*[- ]?(?:pt|points?|px)|(?:font|type) size\D{0,12}\d+)\b"),
    (r"\b(?:how much|amount|rate|cost|price)\b.*\b(?:fee|fare|rent|refund|reimburs\w*|cost|charge|allowance)\b",
     r"(?:\u20b9|\b(?:rs\.?|inr|rupees?)\s*)\s*\d|\d+\s*(?:rupees?|inr|%)|\b(?:free of charge|no (?:fee|charge|refund|reimbursement)|not reimbursable)\b"),
]


_FOCUS = re.compile(
    r"^(?:what|which)\s+(?:(?:is|are)\s+(?:the\s+)?)?"
    r"([a-z-]+(?:\s+[a-z-]+){0,3}?)\s+"
    r"(?:for|of|to|on|in|at|is|are|should|shall|must|do|does|can|will)\b", re.I)
_GENERIC = set("the a an my our minimum maximum longest shortest total normal usual overall "
               "required allowed amount limit number type kind size period length time".split())


def has_focus(question, quote):
    """Look for the requested noun phrase independently of later topic words."""
    match = _FOCUS.match(question.strip())
    if not match:
        return True
    words = set(re.findall(r"[a-z]+", match[1].lower())) - _GENERIC
    # Single-word concepts often have no literal match (a language can be
    # specified by name, for example). Limit this gate to compound requests.
    meaningful = set(match[1].lower().split()) - {"a", "the", "an", "my", "our", "overall", "usual", "normal", "minimum", "maximum", "total"}
    if words & {"brand", "manufacturer", "vendor", "supplier", "model"}:
        return bool(re.search(r"\b(?:brand|manufacturer|vendor|supplier|model)s?\b", quote, re.I))
    if not words or len(meaningful) < 2:
        return True
    tokens = {w.rstrip("s") for w in re.findall(r"[a-z]+", quote.lower())}
    # Match the identifying modifier, not a generic category such as "number".
    return any(w.rstrip("s") in tokens for w in words)


_PAYMENT_TYPES = (
    r"\b(?:upi|unified payments interface)\b", r"\bcredit card\b", r"\bdebit card\b",
    r"\b(?:bank transfer|wire transfer)\b", r"\bcash\b", r"\bcheque\b", r"\bnet banking\b",
)


def attribute_supported(question, quote):
    # A topic match cannot establish a separately requested form field or item.
    for field, evidence in (
        (r"e-?mail address", r"[\w.+-]+@[\w.-]+\.\w+|no e-?mail address"),
        (r"room (?:no|number)", r"room\s*(?:(?:no\.?|number)\s*)?[:#-]?\s*[a-z]?\d+|no room number"),
        (r"video[- ]conferenc\w*", r"video[- ]conferenc\w*|zoom|google meet|microsoft teams"),
        (r"(?:bar|qr)[ -]?code", r"(?:bar|qr)[ -]?code"),
        (r"watermark", r"water[ -]?mark"),
        (r"photo(?:graph)?", r"photo(?:graph)?|passport[- ]size image"),
    ):
        if re.search(rf"\b(?:{field})s?\b", question, re.I) and not re.search(
                rf"\b(?:{evidence})s?\b", quote, re.I):
            return False
    if re.search(r"\b(?:upi|pay\w*|fees?|accept\w*|remit\w*|deposit\w*)\b", question, re.I):
        for method in _PAYMENT_TYPES:
            if re.search(method, question, re.I) and not re.search(method, quote, re.I):
                return False
    explicit = [value for trigger, value in _REQUIREMENTS if re.search(trigger, question, re.I | re.S)]
    return all(re.search(value, quote, re.I) for value in explicit) and has_focus(question, quote)
