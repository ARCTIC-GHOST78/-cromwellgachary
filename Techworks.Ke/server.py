import os
import secrets
from pathlib import Path

from waitress import serve
from werkzeug.middleware.proxy_fix import ProxyFix

from app import app

BASE_DIR = Path(__file__).resolve().parent
secret_file = BASE_DIR / ".secret_key"

if not os.environ.get("SECRET_KEY"):
    if not secret_file.exists():
        secret_file.write_text(secrets.token_hex(48), encoding="utf-8")
    app.secret_key = secret_file.read_text(encoding="utf-8").strip()

app.config["SESSION_COOKIE_SECURE"] = os.environ.get(
    "SESSION_COOKIE_SECURE", "0"
) == "1"

if os.environ.get("TRUST_PROXY", "0") == "1":
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)

host = os.environ.get("HOST", "127.0.0.1")
port = int(os.environ.get("PORT", "8000"))

print(f"Techworks.Ke is serving on http://{host}:{port}", flush=True)
serve(app, host=host, port=port, threads=8, ident="Techworks.Ke")
