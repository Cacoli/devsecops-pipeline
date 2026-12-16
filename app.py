import os
from flask import Flask, jsonify, request

app = Flask(__name__)

users = [
    {"id": 1, "name": "Alice"},
    {"id": 2, "name": "Bob"},
]


@app.after_request
def add_security_headers(response):
    """Attach baseline HTTP security headers to every response."""
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Content-Security-Policy"] = (
        "default-src 'none'; frame-ancestors 'none'; form-action 'none'; base-uri 'none'"
    )
    response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
    response.headers["Cross-Origin-Resource-Policy"] = "same-origin"
    response.headers["Cross-Origin-Opener-Policy"] = "same-origin"
    response.headers["Cross-Origin-Embedder-Policy"] = "require-corp"
    response.headers["Cache-Control"] = "no-store"
    return response


@app.route("/")
def index():
    """Return service metadata and status."""
    return jsonify({"service": "devsecops-pipeline", "status": "ok"})


@app.errorhandler(404)
def not_found(_error):
    """Return JSON 404 responses instead of default HTML error pages."""
    return jsonify({"error": "not found"}), 404


@app.route("/health")
def health():
    """Return service liveness status."""
    return jsonify({"status": "ok"})


@app.route("/users")
def get_users():
    """Return the list of users."""
    return jsonify(users)


@app.route("/login", methods=["POST"])
def login():
    """Validate login payload and return a greeting for the supplied username."""
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "JSON object required"}), 400

    username = data.get("username")
    if not isinstance(username, str) or not username.strip():
        return jsonify({"error": "username required"}), 400

    return jsonify({"message": f"Welcome {username.strip()}"})


if __name__ == "__main__":
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "5000"))
    app.run(host=host, port=port)
