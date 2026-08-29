"""IntraWeb/1.0 internal dashboard server."""

from datetime import datetime, timezone
from threading import Lock

from flask import Flask, jsonify, render_template, request
from werkzeug.exceptions import HTTPException
from werkzeug.serving import WSGIRequestHandler

app = Flask(__name__)

request_count = 0
request_count_lock = Lock()


class IntraWebRequestHandler(WSGIRequestHandler):
    """Make the development server's own Server header match the assignment."""

    def version_string(self):
        return "IntraWeb/1.0"


@app.before_request
def count_requests():
    global request_count
    with request_count_lock:
        request_count += 1


@app.after_request
def apply_common_headers(response):
    response.headers["Server"] = "IntraWeb/1.0"
    response.headers.setdefault("Connection", "keep-alive")
    if request.endpoint == "static":
        response.headers["Cache-Control"] = "public, max-age=86400"
    return response


@app.route("/dashboard")
def dashboard():
    response = make_response(render_template("dashboard.html"))
    return cache_static(response)


@app.route("/api/dashboard-data")
def dashboard_data():
    if request.method != "GET":
        return jsonify(error="Only GET is supported"), 405

    with request_count_lock:
        current_count = request_count

    payload = {
        "server_time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "active_users": 24,
        "server_status": "Operational",
        "request_count": current_count,
        "network_latency": "18 ms",
    }
    response = jsonify(payload)
    response.headers["Cache-Control"] = "no-store"
    return response


def make_response(body):
    """Keep response creation in one place so caching stays explicit."""
    from flask import make_response as flask_make_response

    return flask_make_response(body)


def cache_static(response):
    response.headers["Cache-Control"] = "public, max-age=86400"
    return response


@app.errorhandler(404)
def not_found(error):
    response = jsonify(error="The requested resource was not found")
    response.status_code = 404
    response.headers["Cache-Control"] = "no-store"
    return response


@app.errorhandler(405)
def method_not_allowed(error):
    response = jsonify(error="The HTTP method is not allowed for this resource")
    response.status_code = 405
    response.headers["Cache-Control"] = "no-store"
    return response


@app.errorhandler(Exception)
def handle_server_error(error):
    if isinstance(error, HTTPException):
        return error
    app.logger.exception("Unhandled application error")
    response = jsonify(error="Internal server error")
    response.status_code = 500
    response.headers["Cache-Control"] = "no-store"
    return response


if __name__ == "__main__":
    # 0.0.0.0 makes the service reachable on the private LAN interface.
    # Restrict the Windows Firewall rule to the Private network profile.
    app.run(host="0.0.0.0", port=80, threaded=True, request_handler=IntraWebRequestHandler)
