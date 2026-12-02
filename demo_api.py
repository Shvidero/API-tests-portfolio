"""Учебный API для локального запуска тестов. Не production-сервис."""
from uuid import uuid4
from fastapi import FastAPI, Header, HTTPException


def create_app(username, password):
    app = FastAPI(title='Demo notes API')
    users = {username: {'password': password, 'email': 'demo@example.com'}}
    sessions, notes = {}, {}

    def authorize(authorization):
        token = (authorization or '').removeprefix('Bearer ')
        if token not in sessions:
            raise HTTPException(401, 'Unauthorized')
        return token

    @app.post('/login')
    def login(data: dict):
        user = data.get('username')
        if user not in users or users[user]['password'] != data.get('password'):
            raise HTTPException(401, 'Invalid credentials')
        token = uuid4().hex
        sessions[token] = user
        return {'token': token}

    @app.get('/sessions')
    def list_sessions(authorization: str | None = Header(None)):
        token = authorize(authorization)
        return [{'id': key} for key, user in sessions.items() if user == sessions[token]]

    @app.post('/logout')
    def logout(authorization: str | None = Header(None)):
        del sessions[authorize(authorization)]
        return {'ok': True}

    @app.delete('/sessions/{session_id}')
    def delete_session(session_id: str, authorization: str | None = Header(None)):
        token = authorize(authorization)
        if sessions.get(session_id) != sessions[token]:
            raise HTTPException(404)
        del sessions[session_id]
        return {'ok': True}

    @app.patch('/password')
    def change_password(data: dict, authorization: str | None = Header(None)):
        user = sessions[authorize(authorization)]
        if users[user]['password'] != data.get('old'):
            raise HTTPException(401)
        users[user]['password'] = data['new']
        return {'ok': True}

    @app.delete('/sessions')
    def clear_sessions(authorization: str | None = Header(None)):
        token = authorize(authorization)
        user = sessions[token]
        for key in list(sessions):
            if sessions[key] == user:
                del sessions[key]
        return {'ok': True}

    @app.post('/password/reset')
    def reset(data: dict):
        # Учебная заглушка: никаких писем и настоящих кодов.
        return {'accepted': True}

    @app.post('/password/confirm')
    def confirm(data: dict):
        # В демо нет выдачи кодов восстановления.
        raise HTTPException(401, 'Invalid code')

    @app.post('/notes', status_code=201)
    def add_note(data: dict, authorization: str | None = Header(None)):
        authorize(authorization)
        key = uuid4().hex
        notes[key] = {'id': key, 'title': data['title'], 'body': data.get('body', ''), 'items': []}
        return notes[key]

    @app.get('/notes')
    def list_notes(authorization: str | None = Header(None)):
        authorize(authorization)
        return list(notes.values())

    def get_note(key):
        if key not in notes:
            raise HTTPException(404)
        return notes[key]

    @app.get('/notes/{key}')
    def read_note(key: str, authorization: str | None = Header(None)):
        authorize(authorization)
        return get_note(key)

    @app.patch('/notes/{key}')
    def edit_note(key: str, data: dict, authorization: str | None = Header(None)):
        authorize(authorization)
        note = get_note(key)
        note.update({k: v for k, v in data.items() if k in ('title', 'body')})
        return note

    @app.put('/notes/{key}')
    def replace_note(key: str, data: dict, authorization: str | None = Header(None)):
        authorize(authorization)
        get_note(key)
        notes[key] = {'id': key, 'title': data['title'], 'body': data['body'], 'items': []}
        return notes[key]

    @app.delete('/notes/{key}')
    def delete_note(key: str, authorization: str | None = Header(None)):
        authorize(authorization)
        get_note(key)
        del notes[key]
        return {'ok': True}

    @app.post('/notes/bulk-delete')
    def delete_many(data: dict, authorization: str | None = Header(None)):
        authorize(authorization)
        for key in data['ids']:
            notes.pop(key, None)
        return {'ok': True}

    @app.post('/notes/{key}/items', status_code=201)
    def add_item(key: str, data: dict, authorization: str | None = Header(None)):
        authorize(authorization)
        item = {'id': uuid4().hex, 'text': data['text']}
        get_note(key)['items'].append(item)
        return item

    @app.delete('/notes/{key}/items/{item_id}')
    def remove_item(key: str, item_id: str, authorization: str | None = Header(None)):
        authorize(authorization)
        note = get_note(key)
        for item in note['items']:
            if item['id'] == item_id:
                note['items'].remove(item)
                return {'ok': True}
        raise HTTPException(404)

    return app
