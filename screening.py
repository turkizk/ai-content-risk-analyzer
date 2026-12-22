import re
import unicodedata

# Generic starter indicators. This list is intentionally small and must be
# evaluated against a labeled dataset before being used operationally.
RISK_TERMS = (
    "tehdit", "oldur", "oldurecegim", "oldururum", "zarar ver",
    "saldir", "patlat", "bomba", "silah", "yaralay", "gebert",
    "seni bulacagim", "hakaret", "serefsiz", "gerizekali",
    "i will kill", "i will hurt", "i will find you", "bomb", "attack",
)

def normalize(text: str) -> str:
    value = unicodedata.normalize("NFKD", text.lower())
    value = "".join(ch for ch in value if not unicodedata.combining(ch))
    value = re.sub(r"(.)\1{2,}", r"\1\1", value)
    value = re.sub(r"[^a-z0-9\s]", " ", value)
    return re.sub(r"\s+", " ", value).strip()

def screen_payload(text: str) -> dict:
    normalized = normalize(text)
    matches = [term for term in RISK_TERMS if term in normalized]
    return {
        "needs_ai_review": bool(matches),
        "matched_indicators": matches,
    }
