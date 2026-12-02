"""Private laptop-launcher probe for the current Flask/MySQL pairing."""
import hashlib
import hmac
import json
import re

from flask import abort, jsonify, request

from src.config import Config
from src.db import get_db_connection
from src.errors import AppError

PATH = "/__btl2_demo_health"


def proof(secret, *values):
    data = json.dumps(values, ensure_ascii=True, separators=(",", ":"))
    return hmac.new(secret.encode(), data.encode(), hashlib.sha256).hexdigest()


def database_identity(conn):
    with conn.cursor() as cursor:
        cursor.execute("SELECT @@server_uuid, DATABASE(), CURRENT_USER()")
        return cursor.fetchone()


def register_demo_health(app):
    @app.get(PATH)
    def demo_health():
        nonce = request.headers.get("X-BTL2-Nonce", "")
        signature = request.headers.get("X-BTL2-Proof", "")
        key = app.config["SECRET_KEY"]
        if not re.fullmatch("[a-f0-9]{32}", nonce) or not re.fullmatch("[a-f0-9]{64}", signature):
            abort(404)
        if not hmac.compare_digest(signature, proof(key, "probe", nonce)):
            abort(404)
        try:
            conn = get_db_connection()
            try:
                identity = database_identity(conn)
            finally:
                conn.close()
        except AppError:
            return jsonify(proof=proof(key, "database-unavailable", nonce)), 503
        return jsonify(proof=proof(key, "ready", nonce, str(Config.PROJECT_ROOT), identity))
