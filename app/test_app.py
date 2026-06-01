import pytest
import json
from app import app


@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as c:
        yield c


def test_home_returns_200(client):
    response = client.get('/')
    assert response.status_code == 200


def test_health_returns_healthy(client):
    response = client.get('/health')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['status'] == 'healthy'


def test_api_info_has_required_fields(client):
    response = client.get('/api/info')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert 'version' in data
    assert 'cpu_percent' in data
    assert 'memory_percent' in data


def test_metrics_endpoint_works(client):
    response = client.get('/metrics')
    assert response.status_code == 200
    assert b'flask_request_count_total' in response.data
