from dataclasses import dataclass


@dataclass(frozen=True)
class Rule:
    id: str
    title: str
    severity: str
    weight: int
    description: str
    recommendation: str


PERMISSION_RULES = {
    "android.permission.SEND_SMS": Rule(
        id="perm_send_sms",
        title="Sensitive Permission SEND_SMS",
        severity="high",
        weight=30,
        description="The app can send SMS messages, which may cause billing abuse or fraud.",
        recommendation="Allow this permission only for trusted apps and review runtime prompts carefully.",
    ),
    "android.permission.READ_CONTACTS": Rule(
        id="perm_read_contacts",
        title="Sensitive Permission READ_CONTACTS",
        severity="high",
        weight=25,
        description="The app can read contact data, which creates a privacy leakage risk.",
        recommendation="Verify business necessity and revoke contact access for unrelated apps.",
    ),
    "android.permission.RECORD_AUDIO": Rule(
        id="perm_record_audio",
        title="Sensitive Permission RECORD_AUDIO",
        severity="medium",
        weight=15,
        description="The app can record audio, which may enable passive eavesdropping.",
        recommendation="Grant only when needed and audit background recording behavior regularly.",
    ),
}

SDK_RULES = {
    "com.facebook.ads": Rule(
        id="sdk_facebook_ads",
        title="Potential High-Risk Ad SDK Detected",
        severity="medium",
        weight=15,
        description="An ad-tracking SDK signature is present and may involve excessive data collection.",
        recommendation="Validate SDK compliance and disable unnecessary tracking features.",
    ),
    "com.adjust.sdk": Rule(
        id="sdk_adjust",
        title="Behavior Tracking SDK Detected",
        severity="medium",
        weight=12,
        description="An attribution/tracking SDK signature is present and requires minimization review.",
        recommendation="Check privacy policy compliance and disable non-essential tracking.",
    ),
}

PATTERN_RULES = {
    "http://": Rule(
        id="http_endpoint",
        title="Plain HTTP Endpoint Found",
        severity="high",
        weight=20,
        description="Plain HTTP addresses are present and traffic may be intercepted or modified.",
        recommendation="Enforce HTTPS and enable strict certificate validation.",
    ),
    "MODE_WORLD_READABLE": Rule(
        id="world_readable_storage",
        title="Weak Local Storage Mode Detected",
        severity="medium",
        weight=12,
        description="A world-readable storage mode is present and may expose app data to other apps.",
        recommendation="Use private app storage and encrypt sensitive fields.",
    ),
}

SEVERITY_ORDER = {"high": 0, "medium": 1, "low": 2}
