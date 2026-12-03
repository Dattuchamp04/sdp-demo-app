import metrics
from app import app


def setup_function():
    metrics.reset()


def client():
    return app.test_client()


def test_home_renders_console_not_hello():
    r = client().get('/')
    assert r.status_code == 200
    assert b'SDP Console' in r.data
    assert b'Hello from SDP!' not in r.data


def test_every_page_renders():
    for path in ('/', '/git', '/metrics'):
        assert client().get(path).status_code == 200


def test_health_returns_json():
    payload = client().get('/health').get_json()
    assert payload['status'] == 'ok'
    assert 'uptime_seconds' in payload


def test_nav_links_present_on_every_page():
    for path in ('/', '/git', '/metrics'):
        body = client().get(path).data
        assert b'href="/git"' in body and b'href="/metrics"' in body


def test_unknown_route_is_404():
    assert client().get('/definitely-not-a-route').status_code == 404
