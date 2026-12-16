def test_widget_schema_imports():
    from app.schemas.widget import WidgetInitRequest

    assert WidgetInitRequest(org_slug="test-org").org_slug == "test-org"


def test_widget_init_request_accepts_widget_slug():
    from app.schemas.widget import WidgetInitRequest

    payload = WidgetInitRequest(org_slug="test-org", widget_slug="homepage-main")
    assert payload.widget_slug == "homepage-main"


def test_turn_credentials_are_time_limited_when_shared_secret_configured(monkeypatch):
    import base64
    import hashlib
    import hmac
    from datetime import UTC, datetime
    from types import SimpleNamespace

    from app.api import widget

    config = SimpleNamespace(
        webrtc_stun_urls="",
        webrtc_turn_url="turn:turn.example.com:3478",
        webrtc_turn_username="static-user",
        webrtc_turn_credential="static-password",
        webrtc_turn_shared_secret="a" * 40,
        environment="production",
    )
    monkeypatch.setattr(widget, "get_settings", lambda: config)

    servers = widget._ice_servers_config(include_turn=True)
    turn = servers[0]
    expiry, label = turn["username"].split(":", 1)
    expected = base64.b64encode(
        hmac.new(
            config.webrtc_turn_shared_secret.encode(),
            turn["username"].encode(),
            hashlib.sha1,
        ).digest()
    ).decode()

    assert label == "flowlyra"
    assert int(expiry) > int(datetime.now(UTC).timestamp())
    assert turn["credential"] == expected
    assert turn["username"] != config.webrtc_turn_username
