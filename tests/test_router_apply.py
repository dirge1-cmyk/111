from app.integrations.router_apply import apply_router_policy


def test_apply_router_policy_mock_mode():
    policy = {"action_level": "strict", "actions": ["block_http:deny_tcp_80"]}
    result = apply_router_policy(policy, mode="mock", dry_run=True)

    assert result["mode"] == "mock"
    assert result["applied"] is True
    assert result["sent_actions"] == policy["actions"]


def test_apply_router_policy_mqtt_with_injected_publisher():
    sent = []

    def publisher(topic, payload, config):
        sent.append((topic, payload, config))

    policy = {"action_level": "strict", "actions": ["dns_blocklist:evil.example"]}
    result = apply_router_policy(
        policy,
        mode="mqtt",
        dry_run=False,
        config={"topic": "shield/router/policy"},
        publisher=publisher,
    )

    assert result["mode"] == "mqtt"
    assert len(sent) == 1
    assert sent[0][0] == "shield/router/policy"


def test_apply_router_policy_openwrt_dry_run_builds_payload():
    policy = {"action_level": "balanced", "actions": ["block_http:deny_tcp_80", "dns_blocklist:evil.example"]}
    result = apply_router_policy(policy, mode="openwrt", dry_run=True, config={"api_url": "http://router/api/policy"})

    assert result["mode"] == "openwrt"
    assert result["dry_run"] is True
    assert "api_url" in result["request"]
