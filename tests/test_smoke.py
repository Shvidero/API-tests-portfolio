"""Smoke-тесты основных ручек учебного API заметок."""
import pytest
from httpx import AsyncClient


async def make_note(client: AsyncClient, headers):
    # Создаём заметку, возвращаем её id.
    created = await client.post('/notes', json={'title': 'Тестовая заметка', 'body': 'Тест'}, headers=headers)
    assert created.status_code == 201, created.text
    return created.json()['id']


# ==================== ПРОСТЫЕ POST ====================

# POST /notes
@pytest.mark.asyncio
async def test_smoke_add_note(client: AsyncClient, headers):
    data = {'title': 'Новая заметка', 'body': 'Тест'}
    response = await client.post('/notes', json=data, headers=headers)
    assert response.status_code == 201, response.text
    assert response.json()['id']
    assert response.json()['title'] == data['title']
    assert response.json()['body'] == data['body']


# ==================== ПРОСТЫЕ GET ====================

# GET /notes
@pytest.mark.asyncio
async def test_smoke_get_notes(client: AsyncClient, headers):
    note_id = await make_note(client, headers)
    response = await client.get('/notes', headers=headers)
    assert response.status_code == 200, response.text
    assert isinstance(response.json(), list)
    assert any(note['id'] == note_id for note in response.json())


# ==================== С {ID} ====================

# GET /notes/{id}
@pytest.mark.asyncio
async def test_smoke_get_note_by_id(client: AsyncClient, headers):
    note_id = await make_note(client, headers)
    response = await client.get(f'/notes/{note_id}', headers=headers)
    assert response.status_code == 200, response.text
    assert response.json()['id'] == note_id
    assert response.json()['title'] == 'Тестовая заметка'


# DELETE /notes/{id}
@pytest.mark.asyncio
async def test_smoke_delete_note_by_id(client: AsyncClient, headers):
    note_id = await make_note(client, headers)
    response = await client.delete(f'/notes/{note_id}', headers=headers)
    assert response.status_code == 200, response.text
    response = await client.get(f'/notes/{note_id}', headers=headers)
    assert response.status_code == 404, response.text


# POST /notes/bulk-delete (удаление нескольких записей)
@pytest.mark.asyncio
async def test_smoke_delete_notes_many(client: AsyncClient, headers):
    ids = [await make_note(client, headers) for _ in range(2)]
    keep_id = await make_note(client, headers)
    response = await client.post('/notes/bulk-delete', json={'ids': ids}, headers=headers)
    assert response.status_code == 200, response.text
    response = await client.get('/notes', headers=headers)
    assert response.status_code == 200, response.text
    assert {note['id'] for note in response.json()} == {keep_id}


# ==================== PUT / PATCH / POST С ТЕЛОМ ====================

# PATCH /notes/{id}
@pytest.mark.asyncio
async def test_smoke_patch_note_by_id(client: AsyncClient, headers):
    note_id = await make_note(client, headers)
    response = await client.patch(f'/notes/{note_id}', json={'title': 'Новое название'}, headers=headers)
    assert response.status_code == 200, response.text
    response = await client.get(f'/notes/{note_id}', headers=headers)
    assert response.status_code == 200, response.text
    assert response.json()['title'] == 'Новое название'
    assert response.json()['body'] == 'Тест'


# PUT /notes/{id}
@pytest.mark.asyncio
async def test_smoke_replace_note_by_id(client: AsyncClient, headers):
    note_id = await make_note(client, headers)
    data = {'title': 'Замена', 'body': 'Новый текст'}
    response = await client.put(f'/notes/{note_id}', json=data, headers=headers)
    assert response.status_code == 200, response.text
    response = await client.get(f'/notes/{note_id}', headers=headers)
    assert response.status_code == 200, response.text
    assert response.json()['title'] == data['title']
    assert response.json()['body'] == data['body']


# POST /notes/{id}/items (вставка элемента)
@pytest.mark.asyncio
async def test_smoke_insert_item_by_id(client: AsyncClient, headers):
    note_id = await make_note(client, headers)
    response = await client.post(f'/notes/{note_id}/items', json={'text': 'Пункт 1'}, headers=headers)
    assert response.status_code == 201, response.text
    item = response.json()
    response = await client.get(f'/notes/{note_id}', headers=headers)
    assert response.status_code == 200, response.text
    assert item in response.json()['items']


# DELETE /notes/{id}/items/{item_id} (удаление элемента)
@pytest.mark.asyncio
async def test_smoke_remove_item_by_id(client: AsyncClient, headers):
    note_id = await make_note(client, headers)
    created = await client.post(f'/notes/{note_id}/items', json={'text': 'Удаляемый пункт'}, headers=headers)
    assert created.status_code == 201, created.text
    item_id = created.json()['id']
    response = await client.delete(f'/notes/{note_id}/items/{item_id}', headers=headers)
    assert response.status_code == 200, response.text
    response = await client.get(f'/notes/{note_id}', headers=headers)
    assert response.status_code == 200, response.text
    assert response.json()['items'] == []
