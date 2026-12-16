from unittest.mock import AsyncMock

import pytest

from app import socket_manager

pytestmark = pytest.mark.asyncio


async def test_agent_and_widget_conversation_workflow_is_tenant_isolated(
    client, admin_user, org, other_auth_headers, monkeypatch
):
    """Exercise auth, widget setup, Socket.IO message flow, and tenant access."""
    socket_sessions = {}

    async def save_session(sid, session):
        socket_sessions[sid] = session

    async def get_session(sid):
        return socket_sessions[sid]

    emit = AsyncMock()
    monkeypatch.setattr(socket_manager.sio, "save_session", save_session)
    monkeypatch.setattr(socket_manager.sio, "get_session", get_session)
    monkeypatch.setattr(socket_manager.sio, "enter_room", AsyncMock())
    monkeypatch.setattr(socket_manager.sio, "emit", emit)
    monkeypatch.setattr(socket_manager, "set_visitor_presence", AsyncMock())
    monkeypatch.setattr(socket_manager, "notify", AsyncMock())
    # The fake Redis server is shared for the suite; isolate this workflow's
    # unauthenticated login bucket from tests that ran earlier in the window.
    from app.services import client_ip

    monkeypatch.setattr(client_ip, "client_ip", lambda request: "192.0.2.44")

    login = await client.post(
        "/api/v1/auth/login",
        json={"email": admin_user.email, "password": "Test@12345"},
    )
    assert login.status_code == 200
    agent_token = login.json()["access_token"]
    assert await socket_manager.connect("agent", {}, {"token": agent_token}) is True

    initialized = await client.post(
        "/api/v1/widget/init",
        json={"org_slug": org.slug, "url": "https://support.example.test/help"},
    )
    assert initialized.status_code == 200
    widget = initialized.json()
    assert widget["organization_id"] == str(org.id)
    assert widget["session_token"]
    assert await socket_manager.connect("visitor", {}, None) is True

    await socket_manager.chat_start(
        "visitor",
        {
            "organization_id": widget["organization_id"],
            "session_token": widget["session_token"],
            "subject": "End-to-end support request",
            "message": "I need help with my order.",
            "name": "Widget Visitor",
            "email": "widget-e2e@example.test",
        },
    )
    visitor_session = socket_sessions["visitor"]
    chat_id = visitor_session["chat_id"]

    await socket_manager.chat_message(
        "agent",
        {"chat_id": chat_id, "content": "I can help with that order."},
    )

    agent_view = await client.get(
        f"/api/v1/chats/{chat_id}",
        headers={"Authorization": f"Bearer {agent_token}"},
    )
    assert agent_view.status_code == 200
    assert agent_view.json()["status"] in {"waiting", "active"}
    messages = await client.get(
        f"/api/v1/chats/{chat_id}/messages",
        headers={"Authorization": f"Bearer {agent_token}"},
    )
    assert messages.status_code == 200
    assert any(row["content"] == "I can help with that order." for row in messages.json())
    assert any(
        call.args[0] == "chat:message:new"
        and call.kwargs.get("room") == f"chat:{chat_id}"
        and call.args[1].get("content") == "I can help with that order."
        for call in emit.await_args_list
    )

    cross_tenant = await client.get(
        f"/api/v1/chats/{chat_id}",
        headers=other_auth_headers,
    )
    assert cross_tenant.status_code == 404
