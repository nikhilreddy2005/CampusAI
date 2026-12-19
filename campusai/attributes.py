"""Necessary evidence conditions for explicit attributes, never sufficient on their own."""
import re

# Match evidence for the requested attribute, independently of the document topic.
_REQUIREMENTS = [
    (r"\bcolou?rs?\b", r"\b(?:black|blue|red|green|white|purple|yellow|orange|grey|gray|any colou?r|no colou?r restriction)\b"),
    (r"\b(?:courier|postal service|shipping method|delivery service)\b",
     r"\b(?:couriers?|registered (?:post|mail)|speed post|postal service|by post|DHL|FedEx)\b"),
    (r"\b(?:font size|type size|size of (?:the )?(?:font|text)|how (?:large|big) (?:should|must) (?:the )?text)\b",
     r"\b(?:\d+(?:\.\d+)?\s*[- ]?(?:pt|points?|px)|(?:font|type) size\D{0,12}\d+)\b"),
    (r"\b(?:how much|amount|rate|cost|price)\b.*\b(?:fee|fare|rent|refund|reimburs\w*|cost|charge|allowance)\b",
     r"(?:\u20b9|\b(?:rs\.?|inr|rupees?)\s*)\s*\d|\d+\s*(?:rupees?|inr|%)|\b(?:free of charge|no (?:fee|charge|refund|reimbursement)|not reimbursable)\b"),
]


def attribute_supported(question, quote):
    return all(not re.search(trigger, question, re.I | re.S) or re.search(value, quote, re.I)
               for trigger, value in _REQUIREMENTS)
