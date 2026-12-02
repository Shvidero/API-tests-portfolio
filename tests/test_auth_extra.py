"""Smoke-тесты раздела Auth (продолжение): выход, сессии, смена пароля."""
import pytest
from httpx import AsyncClient
from uuid import uuid4


# POST /logout
@pytest.mark.asyncio
async def test_auth_logout(client: AsyncClient, headers):
    r = await client.post('/logout', headers=headers)
    assert r.status_code == 200, r.text
    # Проверяем, что после выхода старый токен больше не работает.
    r = await client.get('/sessions', headers=headers)
    assert r.status_code == 401, r.text


# DELETE /sessions/{session_id}
@pytest.mark.asyncio
async def test_auth_delete_session_by_id(client: AsyncClient, headers, credentials):
    login = await client.post('/login', json=credentials)
    assert login.status_code == 200, login.text
    session_id = login.json()['token']
    r = await client.delete(f'/sessions/{session_id}', headers=headers)
    assert r.status_code == 200, r.text
    r = await client.get('/sessions', headers=headers)
    assert r.status_code == 200, r.text
    assert session_id not in [s['id'] for s in r.json()]


# PATCH /password
@pytest.mark.asyncio
async def test_auth_update_password(client: AsyncClient, headers, credentials):
    new_password = uuid4().hex
    r = await client.patch('/password', json={'old': credentials['password'], 'new': new_password}, headers=headers)
    assert r.status_code == 200, r.text
    # Проверяем вход со старым и новым паролем.
    r = await client.post('/login', json=credentials)
    assert r.status_code == 401, r.text
    r = await client.post('/login', json={**credentials, 'password': new_password})
    assert r.status_code == 200, r.text


# DELETE /sessions (завершение всех сессий)
@pytest.mark.asyncio
async def test_auth_clear_sessions(client: AsyncClient, headers, credentials):
    login = await client.post('/login', json=credentials)
    assert login.status_code == 200, login.text
    other_headers = {'Authorization': f"Bearer {login.json()['token']}"}
    r = await client.delete('/sessions', headers=headers)
    assert r.status_code == 200, r.text
    for h in (headers, other_headers):
        r = await client.get('/sessions', headers=h)
        assert r.status_code == 401, r.text


# POST /password/reset
@pytest.mark.asyncio
async def test_auth_reset_password(client: AsyncClient, credentials):
    """Проверяем принятие запроса, а не реальную отправку письма."""
    r = await client.post('/password/reset', json={'username': credentials['username']})
    assert r.status_code == 200, r.text
    assert r.json()['accepted'] is True


# POST /password/confirm (неверный код → 401)
@pytest.mark.asyncio
async def test_auth_reset_password_invalid_code(client: AsyncClient, credentials):
    r = await client.post('/password/confirm', json={'username': credentials['username'], 'code': 'invalid-demo-code', 'new': uuid4().hex})
    assert r.status_code == 401, r.text
    # Пароль не должен измениться после неудачной попытки.
    r = await client.post('/login', json=credentials)
    assert r.status_code == 200, r.text
