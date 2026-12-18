import pytest


@pytest.mark.asyncio
async def test_full_chat_flow_session_message_and_history(client):
    reg_res = await client.post(
        "/auth/register",
        json={"username": "student_test", "full_name": "Иван", "password": "secret"},
    )
    assert reg_res.status_code == 201

    login_res = await client.post(
        "/auth/login",
        data={"username": "student_test", "password": "secret"},
    )
    assert login_res.status_code == 200
    token = login_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    session_res = await client.post("/chat/session", headers=headers)
    assert session_res.status_code == 201
    session_id = session_res.json()["id"]

    msg_res = await client.post(
        "/chat/message",
        json={"session_id": session_id, "text": "Что такое Python?"},
        headers=headers,
    )
    assert msg_res.status_code == 200
    exchange = msg_res.json()
    assert exchange["user_message"]["sender"] == "user"
    assert exchange["user_message"]["text"] == "Что такое Python?"
    assert exchange["bot_message"]["sender"] == "bot"
    assert "интерпретируемый язык" in exchange["bot_message"]["text"]

    history_res = await client.get(f"/chat/history/{session_id}", headers=headers)
    assert history_res.status_code == 200
    messages = history_res.json()
    assert len(messages) == 2
    assert messages[0]["sender"] == "user"
    assert messages[1]["sender"] == "bot"


@pytest.mark.asyncio
async def test_empty_message_validation_and_missing_session(client):
    await client.post(
        "/auth/register",
        json={"username": "validator_user", "password": "secret"},
    )
    login_res = await client.post(
        "/auth/login",
        data={"username": "validator_user", "password": "secret"},
    )
    headers = {"Authorization": f"Bearer {login_res.json()['access_token']}"}

    session_res = await client.post("/chat/session", headers=headers)
    session_id = session_res.json()["id"]

    empty_res = await client.post(
        "/chat/message",
        json={"session_id": session_id, "text": "   "},
        headers=headers,
    )
    assert empty_res.status_code == 422

    not_found_res = await client.post(
        "/chat/message",
        json={"session_id": 999999, "text": "Что такое Rust?"},
        headers=headers,
    )
    assert not_found_res.status_code == 404


@pytest.mark.asyncio
async def test_cannot_access_foreign_session_history(client):
    await client.post("/auth/register", json={"username": "user_one", "password": "secret"})
    t1 = (await client.post("/auth/login", data={"username": "user_one", "password": "secret"})).json()["access_token"]
    s_id = (await client.post("/chat/session", headers={"Authorization": f"Bearer {t1}"})).json()["id"]

    await client.post("/auth/register", json={"username": "user_two", "password": "secret"})
    t2 = (await client.post("/auth/login", data={"username": "user_two", "password": "secret"})).json()["access_token"]
    forbidden_res = await client.get(
        f"/chat/history/{s_id}",
        headers={"Authorization": f"Bearer {t2}"},
    )
    assert forbidden_res.status_code == 403
