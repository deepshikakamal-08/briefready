"""Required-fields checklists per project type.

A field is 'Missing' when no verified item covers it. Risk (1-3) ranks the
client questions: 3 = most likely to cause a dispute if left open.
"""
import re

COMMON = {
    "deadline": ("Deadline", "What is the exact deadline or launch date?", 3),
    "budget": ("Budget", "What is your budget for this project?", 3),
    "revisions": ("Revisions", "How many rounds of changes are included?", 2),
    "done": ("Definition of done", "How will we agree the work is finished (sign-off, handover)?", 2),
}

TYPES = {
    "website": {
        "label": "Website",
        "keywords": ["website", "site", "web page", "webpage", "landing page", "online store", "portfolio site", "e-commerce", "ecommerce", "shopify", "wordpress"],
        "fields": {
            "pages": ("Pages", "Which pages do you need (for example Home, About, Menu, Contact)?", 3),
            "features": ("Features", "What should the site let visitors do (for example order, book, contact, pay)?", 3),
            "content": ("Content", "Who will provide the text and photos?", 2),
            "design": ("Design style", "Can you share 2-3 websites whose look you like?", 1),
            "hosting": ("Hosting & domain", "Do you already have a domain and hosting, or should we arrange them?", 1),
        },
    },
    "app": {
        "label": "Mobile / web app",
        "keywords": ["app", "application", "android", "ios", "mobile", "portal", "platform", "software"],
        "fields": {
            "platforms": ("Platforms", "Which platforms do you need: Android, iPhone, web, or all?", 3),
            "features": ("Core features", "What are the must-have features for the first version?", 3),
            "users": ("Users & roles", "Who will use it (customers, staff, admin) and what can each do?", 2),
            "backend": ("Admin & data", "Do you need an admin panel, and where should data be stored?", 2),
            "publishing": ("Publishing", "Who will own the app store / hosting accounts?", 1),
        },
    },
    "design": {
        "label": "Logo / graphic design",
        "keywords": ["logo", "branding", "brand identity", "visiting card", "business card", "poster", "flyer", "label", "packaging", "banner", "brochure", "pitch deck", "deck", "slides"],
        "fields": {
            "deliverables": ("Deliverables", "Exactly which items do you need designed?", 3),
            "style": ("Style direction", "Can you share examples of designs you like or dislike?", 2),
            "assets": ("Brand inputs", "What will you provide (brand name, tagline, colours, text)?", 2),
            "formats": ("File formats", "Which final files do you need (for example PNG, PDF, editable source)?", 2),
            "concepts": ("Concepts", "How many initial concepts do you expect to see?", 1),
        },
    },
    "video": {
        "label": "Video editing",
        "keywords": ["video", "reel", "reels", "shorts", "youtube", "footage", "edit", "editing", "promo", "clip"],
        "fields": {
            "length": ("Length & quantity", "How long should each video be, and how many videos?", 3),
            "platform": ("Platform & format", "Where will it be posted, and in which format (16:9, 9:16)?", 2),
            "footage": ("Footage & assets", "How will you send the footage, and is all of it ready?", 2),
            "music": ("Music", "Should we use licensed music, and do you have tracks in mind?", 1),
            "style": ("Style", "Can you share a video whose style you want?", 1),
        },
    },
    "social": {
        "label": "Social media management",
        "keywords": ["instagram", "social media", "facebook", "linkedin posts", "posts", "followers", "page"],
        "fields": {
            "platforms": ("Platforms", "Which social media accounts are included?", 2),
            "frequency": ("Posting frequency", "How many posts or stories per week?", 3),
            "creation": ("Content creation", "Who creates the photos/videos and approves posts?", 2),
            "goals": ("Goals", "What measurable result do you expect (and by when)?", 2),
            "ads": ("Paid ads", "Is paid advertising included, and with what ad budget?", 1),
        },
    },
    "writing": {
        "label": "Content writing",
        "keywords": ["blog", "blogs", "article", "articles", "content writer", "copywriting", "copy", "write", "writer", "posts for"],
        "fields": {
            "quantity": ("Quantity", "How many pieces do you need?", 3),
            "topics": ("Topics", "Which topics or keywords should we cover?", 2),
            "length": ("Length", "How long should each piece be?", 2),
            "tone": ("Tone", "What tone should it have? Any samples you like?", 1),
        },
    },
    "dashboard": {
        "label": "Data dashboard",
        "keywords": ["dashboard", "excel", "report", "reports", "analytics", "power bi", "tableau", "kpi", "data"],
        "fields": {
            "data_source": ("Data source", "Which files or systems hold the data, and how clean is it?", 3),
            "metrics": ("Metrics", "Which numbers or KPIs must the dashboard show?", 3),
            "users": ("Viewers", "Who will view it, and on what device?", 2),
            "refresh": ("Updates", "How often should the data refresh?", 2),
            "tool": ("Tool", "Should it be in Excel, Power BI, Google Sheets or a web page?", 1),
        },
    },
    "general": {
        "label": "General project",
        "keywords": [],
        "fields": {
            "scope": ("Scope & deliverables", "What exactly should be delivered?", 3),
            "inputs": ("Inputs", "What will you provide to get started?", 2),
        },
    },
}

# Which field a vague term of each category should attach to, per type (first match wins)
CATEGORY_FIELD = {
    "time": ["deadline"],
    "budget": ["budget"],
    "style": ["design", "style", "tone"],
    "quality": ["design", "style", "features", "goals", "scope"],
    "scope": ["features", "pages", "deliverables", "frequency", "goals", "metrics", "scope", "quantity", "length"],
    "goal": ["goals", "metrics", "scope"],
}

GENERIC_EXTRA_FIELDS = {"other": "Other details", "constraint": "Constraints", "responsibility": "Responsibilities"}


def fields_for(ptype: str) -> dict:
    """Ordered dict of field_id -> (label, question, risk)."""
    t = TYPES.get(ptype, TYPES["general"])
    out = dict(t["fields"])
    out.update(COMMON)
    return out


# Tamil-script and Devanagari keywords, so requests with no English word still get the right type.
NATIVE_KEYWORDS = {
    "website": ["வெப்சைட்", "இணையதளம்", "வலைத்தளம்", "वेबसाइट"],
    "app": ["செயலி", "மொபைல் ஆப்", "ऐप", "एप्लिकेशन"],
    "design": ["லோகோ", "போஸ்டர்", "விசிட்டிங் கார்டு", "लोगो", "पोस्टर"],
    "video": ["வீடியோ", "ரீல்ஸ்", "वीडियो", "रील"],
    "social": ["இன்ஸ்டாகிராம்", "இன்ஸ்டா", "इंस्टाग्राम"],
    "writing": ["கட்டுரை", "ப்ளாக்", "ब्लॉग", "लेख"],
    "dashboard": ["டாஷ்போர்டு", "डैशबोर्ड"],
}
# A native keyword must start a word, but may carry a suffix (லோகோவை = "the logo", object case).
_NATIVE_START = r"(?<![\w\u0B80-\u0BFF\u0900-\u097F])"


def _keyword_hit(k: str, low: str) -> bool:
    if k.isascii():
        return re.search(r"(?<![\w])" + re.escape(k) + r"(?![\w])", low) is not None
    return re.search(_NATIVE_START + re.escape(k), low) is not None


def detect_type(text: str) -> tuple[str, int]:
    """Keyword vote. Returns (type, score); score 0 means no keyword matched."""
    low = text.lower()
    best, best_score = "general", 0
    for tid, t in TYPES.items():
        score = sum(1 for k in t["keywords"] + NATIVE_KEYWORDS.get(tid, []) if _keyword_hit(k, low))
        if score > best_score:
            best, best_score = tid, score
    return best, best_score


def field_for_category(ptype: str, category: str) -> str:
    f = fields_for(ptype)
    for cand in CATEGORY_FIELD.get(category, []):
        if cand in f:
            return cand
    # No matching field for this type (e.g. a style word on a dashboard): file it under Other,
    # never under an unrelated field such as "platforms".
    return "other"


def all_field_ids() -> list[str]:
    ids = set(COMMON) | set(GENERIC_EXTRA_FIELDS)
    for t in TYPES.values():
        ids |= set(t["fields"])
    return sorted(ids)
