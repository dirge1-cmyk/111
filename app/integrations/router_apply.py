from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Callable
from urllib import request


def _normalize_policy(policy: dict) -> dict:
    actions = policy.get("actions", [])
    if not isinstance(actions, list):
        raise ValueError("policy.actions must be a list")
    return {
        "action_level": str(policy.get("action_level", "monitor")),
        "actions": [str(x) for x in actions],
    }


def apply_router_policy(
    policy: dict,
    mode: str = "mock",
    dry_run: bool = True,
    config: dict | None = None,
    publisher: Callable | None = None,
    requester: Callable | None = None,
    timeout: int = 8,
) -> dict:
    cfg = config or {}
    p = _normalize_policy(policy)
    payload = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "policy": p,
    }

    if mode == "mock":
        return {
            "mode": "mock",
            "dry_run": dry_run,
            "applied": True,
            "sent_actions": p["actions"],
            "detail": "Mock mode performs a local simulation only.",
        }

    if mode == "mqtt":
        topic = str(cfg.get("topic", "shield/router/policy"))
        body = json.dumps(payload, ensure_ascii=False)
        if not dry_run:
            if publisher is not None:
                publisher(topic, body, cfg)
            else:
                try:
                    import paho.mqtt.publish as mqtt_publish  # type: ignore
                except Exception as exc:  # pragma: no cover
                    raise RuntimeError("paho-mqtt is missing; MQTT dispatch is unavailable") from exc

                auth = None
                if cfg.get("username"):
                    auth = {"username": cfg.get("username"), "password": cfg.get("password", "")}
                mqtt_publish.single(
                    topic,
                    payload=body,
                    hostname=str(cfg.get("host", "127.0.0.1")),
                    port=int(cfg.get("port", 1883)),
                    auth=auth,
                )

        return {
            "mode": "mqtt",
            "dry_run": dry_run,
            "applied": True,
            "topic": topic,
            "sent_actions": p["actions"],
        }

    if mode == "openwrt":
        api_url = str(cfg.get("api_url", "http://192.168.1.1/cgi-bin/luci/rpc/shield"))
        headers = {"Content-Type": "application/json; charset=utf-8"}
        body_bytes = json.dumps(payload, ensure_ascii=False).encode("utf-8")

        if not dry_run:
            if requester is not None:
                requester(api_url, body_bytes, headers, timeout)
            else:
                req = request.Request(api_url, data=body_bytes, headers=headers, method="POST")
                with request.urlopen(req, timeout=timeout) as resp:  # pragma: no cover
                    _ = resp.read()

        return {
            "mode": "openwrt",
            "dry_run": dry_run,
            "applied": True,
            "sent_actions": p["actions"],
            "request": {
                "api_url": api_url,
                "method": "POST",
                "headers": headers,
                "body_preview": body_bytes.decode("utf-8")[:300],
            },
        }

    raise ValueError(f"Unsupported router mode: {mode}")
