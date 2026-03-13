"""
Event Definitions — customize this file for your product's analytics events.

This file serves two purposes:
  1. EVENT_DEFINITIONS: a dict mapping raw event names to human-readable descriptions.
     Used to filter BigQuery results and annotate the AI prompt.
  2. SCENE_LABELS + _get_scene_key(): groups related events into "scenes" for the
     Feishu card display (deduplicates noisy event streams into meaningful categories).

How to customize:
  - Replace the example events below with your own Firebase/Mixpanel/Amplitude event names.
  - Add or rename scenes in SCENE_LABELS to match your product's feature areas.
  - Update _get_scene_key() pattern matching to route your event names to the right scene.
  - Events NOT listed in EVENT_DEFINITIONS are automatically filtered out from BigQuery results.
"""

# ---------------------------------------------------------------------------
# EVENT_DEFINITIONS
# Map your raw analytics event names → human-readable descriptions.
# These are used to:
#   1. Filter BigQuery results (only known events are counted)
#   2. Provide the AI with context about what each event means
# ---------------------------------------------------------------------------
EVENT_DEFINITIONS: dict[str, str] = {

    # ── Core Feature A (e.g. your main value-add feature) ─────────────────
    "feature_a_start":            "User starts Feature A session",
    "feature_a_complete":         "User completes Feature A session",
    "feature_a_exit":             "User exits Feature A early",
    "feature_a_duration":         "Feature A session duration recorded",

    # ── Core Feature B ────────────────────────────────────────────────────
    "feature_b_create":           "User creates a new item in Feature B",
    "feature_b_view":             "User views an item in Feature B",
    "feature_b_delete":           "User deletes an item in Feature B",
    "feature_b_share":            "User shares an item from Feature B",

    # ── Feature C ─────────────────────────────────────────────────────────
    "feature_c_open":             "User opens Feature C",
    "feature_c_generate":         "User triggers generation in Feature C",
    "feature_c_download":         "User downloads output from Feature C",

    # ── Onboarding ────────────────────────────────────────────────────────
    "onboarding_start":           "New user starts onboarding flow",
    "onboarding_step_complete":   "User completes an onboarding step",
    "onboarding_finish":          "User finishes full onboarding flow",
    "onboarding_skip":            "User skips onboarding",

    # ── Upload / Content creation ─────────────────────────────────────────
    "upload_start":               "User initiates a file upload",
    "upload_success":             "File upload completes successfully",
    "upload_fail":                "File upload fails",
    "content_create":             "User creates new content item",
    "content_edit":               "User edits existing content",

    # ── Search & Discovery ────────────────────────────────────────────────
    "search_query":               "User submits a search query",
    "search_result_click":        "User clicks a search result",
    "browse_category":            "User browses a content category",

    # ── Monetization / Paywall ────────────────────────────────────────────
    "paywall_view":               "User views a paywall / upgrade prompt",
    "upgrade_click":              "User clicks upgrade/subscribe button",
    "checkout_start":             "User enters checkout flow",
    "payment_complete":           "User completes payment",

    # ── Registration / Auth ───────────────────────────────────────────────
    "signup_success":             "User completes account registration",
    "login_success":              "User logs in successfully",

    # ── Settings & Account ────────────────────────────────────────────────
    "settings_open":              "User opens settings",
    "profile_update":             "User updates profile information",
    "notification_toggle":        "User changes notification preferences",
}


# ---------------------------------------------------------------------------
# SCENE_LABELS
# Groups of related events displayed as a single line in the Feishu card.
# Key = internal scene identifier, Value = display label.
# ---------------------------------------------------------------------------
SCENE_LABELS: dict[str, str] = {
    "feature_a":    "Feature A",
    "feature_b":    "Feature B",
    "feature_c":    "Feature C",
    "upload":       "Upload / Content Creation",
    "search":       "Search & Discovery",
    "onboarding":   "Onboarding",
    "paywall":      "Upgrade / Payment",
    "auth":         "Registration / Login",
    "settings":     "Settings & Account",
    "home_browse":  "Home / Dashboard",
}

# Events that represent passive system-triggered behavior (not meaningful user intent).
# These are filtered out from the Feishu card display.
NOISE_SCENES = {"onboarding", "home_browse"}
NOISE_EVENTS: set[str] = set()
PASSIVE_KEYWORDS = (
    "impression", "_appear", "_view", "_show", "loading_view",
)


def _get_scene_key(event_name: str) -> str:
    """
    Maps an event name to a scene key.
    Customize the pattern matching below to reflect your product's naming conventions.
    """
    n = event_name.lower()

    if "feature_a" in n:
        return "feature_a"
    if "feature_b" in n:
        return "feature_b"
    if "feature_c" in n:
        return "feature_c"
    if "upload" in n or "content_create" in n or "content_edit" in n:
        return "upload"
    if "search" in n or "browse_category" in n:
        return "search"
    if "onboarding" in n:
        return "onboarding"
    if "paywall" in n or "upgrade" in n or "checkout" in n or "payment" in n:
        return "paywall"
    if "signup" in n or "login" in n or "auth" in n:
        return "auth"
    if "settings" in n or "profile" in n or "notification" in n:
        return "settings"

    return event_name


def enrich_top_features(raw_str: str) -> list[tuple[str, str, str, int]]:
    """
    Parses the top_features string from BigQuery, deduplicates by scene,
    filters noise, and returns enriched scene tuples for card display.

    raw_str format: "event_name×count,event_name×count,..."

    Returns (up to 6 scenes, sorted by total count desc):
        [(scene_label, repr_event_name, repr_event_desc, total_scene_count), ...]
    """
    if not raw_str:
        return []

    parsed: list[tuple[str, int]] = []
    for part in raw_str.split(","):
        part = part.strip()
        if "×" not in part:
            continue
        name, cnt_str = part.rsplit("×", 1)
        name = name.strip()
        if name not in EVENT_DEFINITIONS:
            continue
        try:
            cnt = int(cnt_str.strip())
        except ValueError:
            continue
        parsed.append((name, cnt))

    if not parsed:
        return []

    groups: dict[str, dict] = {}
    for name, cnt in parsed:
        key = _get_scene_key(name)
        if key not in groups:
            groups[key] = {"total": 0, "repr_event": name, "repr_cnt": 0}
        groups[key]["total"] += cnt
        if cnt > groups[key]["repr_cnt"]:
            groups[key]["repr_cnt"] = cnt
            groups[key]["repr_event"] = name

    def _is_passive(event_name: str) -> bool:
        n = event_name.lower()
        desc = EVENT_DEFINITIONS.get(event_name, "").lower()
        return any(kw in n or kw in desc for kw in PASSIVE_KEYWORDS)

    groups = {
        k: v for k, v in groups.items()
        if k not in NOISE_SCENES
        and v["repr_event"] not in NOISE_EVENTS
        and not _is_passive(v["repr_event"])
    }

    sorted_groups = sorted(groups.items(), key=lambda x: x[1]["total"], reverse=True)[:6]

    results = []
    for scene_key, info in sorted_groups:
        repr_event = info["repr_event"]
        desc = EVENT_DEFINITIONS.get(repr_event, repr_event)
        scene_label = SCENE_LABELS.get(scene_key, scene_key)
        results.append((scene_label, repr_event, desc, info["total"]))

    return results
