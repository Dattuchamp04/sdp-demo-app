"""All routes for the SDP console."""
import time

from flask import Blueprint, jsonify, render_template, request

import gitinfo
import metrics

bp = Blueprint("views", __name__)

# Excluded from metrics so the dashboard's own polling does not
# inflate the traffic it reports.
EXCLUDED = {"/api/metrics", "/favicon.ico"}


def _footer():
    return "SDP Console · Flask · served {}".format(time.strftime("%H:%M:%S"))


@bp.route("/")
def home():
    return render_template("home.html", active="home", footer=_footer(),
                           git=gitinfo.summary(), m=metrics.snapshot())


@bp.route("/git")
def git_page():
    data = gitinfo.summary()
    peak = max((d["count"] for d in data.get("activity", [])), default=0)
    return render_template("git.html", active="git", footer=_footer(),
                           git=data, peak=peak)


@bp.route("/metrics")
def metrics_page():
    return render_template("metrics.html", active="metrics", footer=_footer())


@bp.route("/health")
def health():
    return jsonify(status="ok", uptime_seconds=metrics.snapshot()["uptime_seconds"])


@bp.route("/api/metrics")
def api_metrics():
    return jsonify(metrics.snapshot())


@bp.route("/api/git")
def api_git():
    return jsonify(gitinfo.summary())


def register(app):
    """Attach routes and request-timing hooks to a Flask app."""
    app.register_blueprint(bp)

    @app.before_request
    def _start_timer():
        request._started_at = time.perf_counter()

    @app.after_request
    def _record(response):
        started = getattr(request, "_started_at", None)
        if started is not None and request.path not in EXCLUDED:
            metrics.record(request.path, response.status_code,
                           (time.perf_counter() - started) * 1000)
        return response

    return app
