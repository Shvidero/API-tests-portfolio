"""Smoke-тесты раздела Auth: логин, неверные данные, список сессий."""
import pytest
from httpx import AsyncClient


# POST /login (успех)
@pytest.mark.asyncio
async def test_auth_login_ok(client: AsyncClient, credentials):
    """Успешный логин → 200 и в ответе есть токен."""
    r = await client.post('/login', json=credentials)
    assert r.status_code == 200, r.text
    assert r.json()['token']


# POST /login (неверный пароль)
@pytest.mark.asyncio
async def test_auth_login_wrong_password(client: AsyncClient, credentials):
    r = await client.post('/login', json={**credentials, 'password': 'wrong-demo-password'})
    assert r.status_code == 401, r.text


# POST /login (нет такого пользователя)
@pytest.mark.asyncio
async def test_auth_login_unknown_user(client: AsyncClient, credentials):
    r = await client.post('/login', json={**credentials, 'username': 'unknown_demo'})
    assert r.status_code == 401, r.text


# GET /sessions (с токеном)
@pytest.mark.asyncio
async def test_auth_sessions_with_token(client: AsyncClient, headers, token):
    r = await client.get('/sessions', headers=headers)
    assert r.status_code == 200, r.text
    assert isinstance(r.json(), list)
    assert any(s['id'] == token for s in r.json())


# GET /sessions (без токена)
@pytest.mark.asyncio
async def test_auth_sessions_requires_auth(client: AsyncClient):
    r = await client.get('/sessions')
    assert r.status_code == 401, r.text
