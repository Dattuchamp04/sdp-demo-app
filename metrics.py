"""In-memory request metrics for the SDP demo app."""
import threading
import time
from collections import deque

_LOCK = threading.Lock()
_EVENTS = deque(maxlen=1000)
_START = time.time()


def record(path, status, duration_ms):
    """Record a single request."""
    with _LOCK:
        _EVENTS.append((time.time(), path, int(status), float(duration_ms)))


def reset():
    """Clear all recorded events. Used by tests."""
    global _START
    with _LOCK:
        _EVENTS.clear()
        _START = time.time()


def _percentile(values, pct):
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = min(int(round((pct / 100.0) * (len(ordered) - 1))), len(ordered) - 1)
    return round(ordered[idx], 2)


def snapshot(bucket_seconds=5, buckets=24):
    """Return a JSON-serialisable summary of recent traffic."""
    now = time.time()
    with _LOCK:
        events = list(_EVENTS)
        started = _START

    durations = [ms for _, _, _, ms in events]
    errors = [s for _, _, s, _ in events if s >= 400]

    window_start = now - (bucket_seconds * buckets)
    series = [{"count": 0, "errors": 0, "ago": (buckets - i) * bucket_seconds}
              for i in range(buckets)]
    endpoints = {}

    for ts, path, status, ms in events:
        if ts >= window_start:
            idx = int((ts - window_start) // bucket_seconds)
            idx = max(0, min(idx, buckets - 1))
            series[idx]["count"] += 1
            if status >= 400:
                series[idx]["errors"] += 1
        slot = endpoints.setdefault(path, {"path": path, "count": 0, "total_ms": 0.0})
        slot["count"] += 1
        slot["total_ms"] += ms

    top = []
    for slot in endpoints.values():
        top.append({
            "path": slot["path"],
            "count": slot["count"],
            "avg_ms": round(slot["total_ms"] / slot["count"], 2),
        })
    top.sort(key=lambda e: e["count"], reverse=True)

    recent = []
    for ts, path, status, ms in list(events)[-12:][::-1]:
        recent.append({
            "time": time.strftime("%H:%M:%S", time.localtime(ts)),
            "path": path,
            "status": status,
            "ms": round(ms, 1),
        })

    total = len(events)
    return {
        "total_requests": total,
        "error_count": len(errors),
        "error_rate": round((len(errors) / total) * 100, 1) if total else 0.0,
        "avg_ms": round(sum(durations) / total, 2) if total else 0.0,
        "p95_ms": _percentile(durations, 95),
        "uptime_seconds": int(now - started),
        "series": series,
        "endpoints": top[:6],
        "recent": recent,
    }
