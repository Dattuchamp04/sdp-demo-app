import metrics
from app import app


def setup_function():
    metrics.reset()


def test_requests_are_counted():
    c = app.test_client()
    for _ in range(3):
        c.get('/health')
    assert metrics.snapshot()['total_requests'] == 3


def test_polling_endpoint_is_excluded():
    app.test_client().get('/api/metrics')
    assert metrics.snapshot()['total_requests'] == 0


def test_errors_are_tracked():
    c = app.test_client()
    c.get('/health')
    c.get('/nope')
    snap = metrics.snapshot()
    assert snap['error_count'] == 1
    assert snap['error_rate'] == 50.0


def test_snapshot_shape():
    snap = metrics.snapshot()
    for key in ('total_requests', 'avg_ms', 'p95_ms', 'series', 'endpoints', 'recent'):
        assert key in snap


def test_percentile_handles_empty():
    assert metrics._percentile([], 95) == 0.0


def test_series_has_24_buckets():
    assert len(metrics.snapshot()['series']) == 24
