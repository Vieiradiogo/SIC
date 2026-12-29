"""Teste real do HTTP e ORM com SQLite temporário. PostgreSQL não é testado aqui."""
import os
import sys
import tempfile
from pathlib import Path
from fastapi.testclient import TestClient
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'services/notifications'))
_temp = tempfile.TemporaryDirectory()
os.environ['DATABASE_URL'] = 'sqlite:///' + str(Path(_temp.name) / 'notifications.db')
from app.main import app
from app.routes import current
app.dependency_overrides[current] = lambda: {'_id':'1'*24,'email':'a@example.test'}

def test_notification_api():
    with TestClient(app) as client:
        assert client.get('/api/notifications/health').status_code == 200
        payload = {'registration_id': '507f1f77bcf86cd799439011',
                   'message': 'Inscrição registada.'}
        response = client.post('/api/notifications', json=payload)
        assert response.status_code == 201
        item = response.json()
        assert item['status'] == 'unread'
        assert client.get(response.headers['location']).json()['id'] == item['id']
        assert len(client.get('/api/notifications').json()) == 1
        assert client.post('/api/notifications', json={**payload, 'status': 'sent'}).status_code == 422
        assert client.post('/api/notifications', json={**payload, 'recipient': 'inválido'}).status_code == 422
        assert client.get('/api/notifications/00000000-0000-0000-0000-000000000000').status_code == 404
        assert client.get('/api/notifications/openapi.json').status_code == 200
        assert client.patch(response.headers['location'],json={'status':'read'}).json()['status']=='read'
        assert client.delete(response.headers['location']).status_code==204
