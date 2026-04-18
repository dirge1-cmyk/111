from app.router.policy import build_router_policy


def test_router_policy_blocks_when_high_risk_found():
    static_report = {
        "risk_level": "high",
        "findings": [
            {"id": "http_endpoint", "severity": "high", "evidence": "http://evil.example"},
            {"id": "perm_send_sms", "severity": "high", "evidence": "android.permission.SEND_SMS"},
        ],
    }
    runtime_report = {
        "risk_level": "medium",
        "findings": [
            {"id": "runtime_tracking_domain", "severity": "medium", "evidence": "tracker.adservice.example"}
        ],
    }

    policy = build_router_policy(static_report, runtime_report)

    assert policy["action_level"] == "strict"
    assert any("block_http" in action for action in policy["actions"])
    assert any("dns_blocklist" in action for action in policy["actions"])
