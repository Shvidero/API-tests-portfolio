"""Фикстуры для запуска тестов без внешнего сервера и базы данных."""
from uuid import uuid4
import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from demo_api import create_app


@pytest.fixture
def credentials():
    # Создаём отдельные демонстрационные данные для каждого теста.
    return {'username': 'demo_user', 'password': uuid4().hex}


@pytest_asyncio.fixture
async def client(credentials):
    # Отдельный экземпляр API для каждого теста (данные не пересекаются).
    app = create_app(**credentials)
    async with AsyncClient(transport=ASGITransport(app=app), base_url='http://demo.test') as ac:
        yield ac


@pytest_asyncio.fixture
async def token(client, credentials):
    r = await client.post('/login', json=credentials)
    assert r.status_code == 200, r.text
    return r.json()['token']


@pytest.fixture
def headers(token):
    return {'Authorization': f'Bearer {token}'}
