"""Post-generation verification: unsupported dosage/treatment claims are removed.

Rather than trusting model confidence, any sentence that contains a dose/quantity
or per-area application rate is dropped unless a *verified* knowledge entry was
retrieved for this turn. A referral to the local expert is appended instead.
"""
import re

_NUM = r"[\d\u0C66-\u0C6F]+(?:[.,][\d\u0C66-\u0C6F]+)?"
DOSE_RE = re.compile(
    r"(?:" + _NUM + r"\s?(?:mg|ml|gms?|grams?|g|kgs?|kilograms?|litres?|liters?|l|ppm|%|millilit\w+)(?![A-Za-z])"
    r"|" + _NUM + r"\s?(?:\u0C17\u0C4D\u0C30\u0C3E\u0C2E\u0C41\w*|\u0C17\u0C4D\u0C30\u0C3E(?!\w)|\u0C15\u0C3F\u0C32\u0C4B\w*|\u0C2E\u0C3F\.?\u0C32\u0C40\w*|\u0C32\u0C40\u0C1F\u0C30\w*)"
    r"|per\s+(?:acre|hectare|liter|litre)|/\s?(?:acre|ha)\b"
    r"|\u0C0E\u0C15\u0C30\u0C3E\u0C15\u0C41|\u0C32\u0C40\u0C1F\u0C30\u0C41\u0C15\u0C41|\u0C39\u0C46\u0C15\u0C4D\u0C1F\u0C3E\u0C30\u0C41\u0C15\u0C41)",
    re.IGNORECASE)

REFERRAL = {
    "en": "I can't give chemical or dosage advice here. Please ask your local agriculture officer, RBK or KVK.",
    "te": "మందులు లేదా మోతాదు గురించి నేను ఇక్కడ చెప్పలేను. దయచేసి మీ స్థానిక వ్యవసాయ అధికారి, RBK లేదా KVK ను సంప్రదించండి.",
}

_SPLIT = re.compile(r"(?<=[.!?\u0964])\s+")


def has_dose(text):
    return bool(DOSE_RE.search(text))


def verify_reply(reply, entries, language="en"):
    flags = []
    if not has_dose(reply):
        return reply, flags
    if any(e.get("verified") for e in entries):
        return reply, ["dose_present_supported_by_verified_source"]
    kept = [s for s in _SPLIT.split(reply.strip()) if not has_dose(s)]
    flags.append("dosage_removed_unverified")
    kept.append(REFERRAL.get(language, REFERRAL["en"]))
    return " ".join(kept), flags
