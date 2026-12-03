import metrics
from app import app


def setup_function():
    metrics.reset()


def test_status_page_renders_with_nav():
    r = app.test_client().get('/status')
    assert r.status_code == 200
    assert b'operational' in r.data
    assert b'href="/git"' in r.data          # nav present, so you can get back


def test_health_still_returns_json_for_ci():
    r = app.test_client().get('/health')
    assert r.status_code == 200
    assert r.get_json()['status'] == 'ok'


def test_nav_points_at_the_human_page():
    body = app.test_client().get('/').data
    assert b'href="/status"' in body


def test_status_shows_runtime_details():
    r = app.test_client().get('/status')
    assert b'Python' in r.data and b'Flask' in r.data
