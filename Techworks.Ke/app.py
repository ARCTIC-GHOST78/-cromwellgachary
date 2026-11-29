import os
import re
import secrets
import sqlite3

import click
from flask import (
    Flask,
    abort,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "enquiries.db")

app = Flask(__name__, template_folder="templates", static_folder="static")
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
app.config.update(
    TEMPLATES_AUTO_RELOAD=True,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.environ.get("SESSION_COOKIE_SECURE", "0") == "1",
    MAX_CONTENT_LENGTH=1024 * 1024,
)


def init_db():
    """Create the site's tables and safely extend an older enquiries table."""
    with sqlite3.connect(DATABASE) as connection:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA busy_timeout = 5000")
        connection.execute("PRAGMA journal_mode = WAL")
        connection.execute(
            """CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL COLLATE NOCASE UNIQUE,
                password_hash TEXT NOT NULL,
                is_admin INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )"""
        )
        user_columns = {
            row[1] for row in connection.execute("PRAGMA table_info(users)")
        }
        if "is_admin" not in user_columns:
            connection.execute(
                "ALTER TABLE users ADD COLUMN is_admin INTEGER NOT NULL DEFAULT 0"
            )
        connection.execute(
            """CREATE TABLE IF NOT EXISTS enquiries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                service TEXT NOT NULL,
                message TEXT NOT NULL,
                user_id INTEGER REFERENCES users(id),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )"""
        )
        connection.execute(
            """CREATE TABLE IF NOT EXISTS projects (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                summary TEXT NOT NULL,
                description TEXT NOT NULL,
                technologies TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )"""
        )

        enquiry_columns = {
            row[1] for row in connection.execute("PRAGMA table_info(enquiries)")
        }
        if "user_id" not in enquiry_columns:
            connection.execute(
                "ALTER TABLE enquiries ADD COLUMN user_id INTEGER REFERENCES users(id)"
            )
        if "created_at" not in enquiry_columns:
            connection.execute("ALTER TABLE enquiries ADD COLUMN created_at TEXT")

        project_count = connection.execute(
            "SELECT COUNT(*) FROM projects"
        ).fetchone()[0]
        if project_count == 0:
            connection.executemany(
                """INSERT INTO projects (title, summary, description, technologies)
                   VALUES (?, ?, ?, ?)""",
                [
                    (
                        "Business Website",
                        "A modern website for a local business.",
                        "A responsive business website featuring clear services, company information, and a working enquiry form.",
                        "HTML, CSS, JavaScript",
                    ),
                    (
                        "Student Manager",
                        "A student information management concept.",
                        "A Python and database concept for managing student records, subjects, and academic information.",
                        "Python, Database",
                    ),
                    (
                        "Inventory System",
                        "A simple stock management application.",
                        "A stock management application for tracking products, quantities, and inventory updates.",
                        "Python, Software",
                    ),
                ],
            )


init_db()


@app.cli.command("create-admin")
def create_admin():
    """Create an admin or reset/promote the account matching the entered email."""
    click.echo("Create or reset the Techworks.Ke administrator account.\n")
    name = click.prompt("Your name").strip()
    email = click.prompt("Your sign-in email").strip().lower()
    if not name or len(name) > 100:
        raise click.ClickException("Name must be between 1 and 100 characters.")
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise click.ClickException("Enter a valid email address.")

    with sqlite3.connect(DATABASE) as connection:
        existing = connection.execute(
            "SELECT id FROM users WHERE email = ? COLLATE NOCASE", (email,)
        ).fetchone()

    if existing:
        click.echo(
            "An account with that email already exists. Continuing will make it an "
            "admin and replace its password."
        )
        if not click.confirm("Continue?", default=False):
            raise click.Abort()
    else:
        click.echo("A new administrator account will be created for this email.")

    password = click.prompt("Password (12 characters minimum)", hide_input=True)
    confirmation = click.prompt("Confirm password", hide_input=True)
    if len(password) < 12 or len(password) > 128:
        raise click.ClickException("Password must be between 12 and 128 characters.")
    if password != confirmation:
        raise click.ClickException("Passwords do not match.")

    with sqlite3.connect(DATABASE) as connection:
        existing = connection.execute(
            "SELECT id FROM users WHERE email = ? COLLATE NOCASE", (email,)
        ).fetchone()
        if existing:
            connection.execute(
                "UPDATE users SET name = ?, password_hash = ?, is_admin = 1 WHERE id = ?",
                (name, generate_password_hash(password), existing[0]),
            )
            click.echo("Administrator account updated. Sign in at /login.")
        else:
            connection.execute(
                "INSERT INTO users (name, email, password_hash, is_admin) VALUES (?, ?, ?, 1)",
                (name, email, generate_password_hash(password)),
            )
            click.echo("Administrator account created. Sign in at /login.")


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
        g.db.execute("PRAGMA busy_timeout = 5000")
    return g.db


@app.teardown_appcontext
def close_db(_error=None):
    database = g.pop("db", None)
    if database is not None:
        database.close()


@app.after_request
def add_security_headers(response):
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    response.headers.setdefault(
        "Content-Security-Policy",
        "default-src 'self'; base-uri 'self'; form-action 'self'; "
        "frame-ancestors 'none'; object-src 'none'; img-src 'self' data:;",
    )
    if request.is_secure:
        response.headers.setdefault(
            "Strict-Transport-Security", "max-age=31536000; includeSubDomains"
        )
    return response


@app.before_request
def load_signed_in_user():
    user_id = session.get("user_id")
    g.current_user = None
    if user_id is not None:
        g.current_user = get_db().execute(
            "SELECT id, name, email, is_admin FROM users WHERE id = ?", (user_id,)
        ).fetchone()
        if g.current_user is None:
            session.clear()


@app.context_processor
def template_context():
    token = session.setdefault("_csrf_token", secrets.token_urlsafe(32))
    return {"csrf_token": token, "current_user": g.get("current_user")}


def valid_csrf_token():
    expected = session.get("_csrf_token", "")
    supplied = request.form.get("csrf_token", "")
    return bool(expected and supplied and secrets.compare_digest(expected, supplied))


def render_page(page, page_title, **context):
    return render_template(
        "index.html", page=page, page_title=page_title, **context
    )


@app.route("/")
def home():
    return render_page("home", "Home")


@app.route("/about")
def about():
    return render_page("about", "About")


@app.route("/services")
def services():
    return render_page("services", "Services")


@app.route("/projects")
def projects():
    items = get_db().execute(
        "SELECT id, title, summary, description, technologies FROM projects ORDER BY id"
    ).fetchall()
    return render_page("projects", "Projects", projects=items)


@app.route("/admin")
def admin():
    if not g.current_user or not g.current_user["is_admin"]:
        abort(403)
    database = get_db()
    enquiries = database.execute(
        """SELECT id, name, email, service, message, created_at
           FROM enquiries ORDER BY id DESC"""
    ).fetchall()
    items = database.execute(
        "SELECT id, title, summary, description, technologies FROM projects ORDER BY id"
    ).fetchall()
    return render_page("admin", "Owner Dashboard", enquiries=enquiries, projects=items)


@app.post("/admin/projects")
def add_project():
    if not g.current_user or not g.current_user["is_admin"]:
        abort(403)
    if not valid_csrf_token():
        abort(400)
    fields = {
        "title": request.form.get("title", "").strip(),
        "summary": request.form.get("summary", "").strip(),
        "description": request.form.get("description", "").strip(),
        "technologies": request.form.get("technologies", "").strip(),
    }
    if not all(fields.values()) or any(len(value) > 2000 for value in fields.values()):
        flash("Complete each project field and keep it under 2,000 characters.")
    else:
        get_db().execute(
            """INSERT INTO projects (title, summary, description, technologies)
               VALUES (:title, :summary, :description, :technologies)""",
            fields,
        )
        get_db().commit()
        flash("Project added.")
    return redirect(url_for("admin"))


@app.post("/admin/projects/<int:project_id>/delete")
def delete_project(project_id):
    if not g.current_user or not g.current_user["is_admin"]:
        abort(403)
    if not valid_csrf_token():
        abort(400)
    get_db().execute("DELETE FROM projects WHERE id = ?", (project_id,))
    get_db().commit()
    flash("Project removed.")
    return redirect(url_for("admin"))


@app.get("/contact")
def contact_page():
    allowed_services = {
        "Website Development",
        "Software Development",
        "Python Programming",
        "Other",
    }
    selected_service = request.args.get("service", "")
    if selected_service not in allowed_services:
        selected_service = ""
    return render_page(
        "contact", "Contact", selected_service=selected_service
    )


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        if not valid_csrf_token():
            abort(400)

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirmation = request.form.get("password_confirmation", "")

        if not name or len(name) > 100:
            flash("Enter your name (up to 100 characters).")
        elif not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email) or len(email) > 254:
            flash("Enter a valid email address.")
        elif len(password) < 12 or len(password) > 128:
            flash("Choose a password between 12 and 128 characters.")
        elif password != confirmation:
            flash("The passwords do not match.")
        else:
            try:
                cursor = get_db().execute(
                    "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                    (name, email, generate_password_hash(password)),
                )
                get_db().commit()
            except sqlite3.IntegrityError:
                flash("An account already exists for that email address.")
            else:
                session.clear()
                session["user_id"] = cursor.lastrowid
                flash("Your account has been created.")
                return redirect(url_for("home"))

    return render_page("register", "Create Account")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if not valid_csrf_token():
            abort(400)

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = get_db().execute(
            "SELECT id, password_hash, is_admin FROM users WHERE email = ?", (email,)
        ).fetchone()
        if user is None or not check_password_hash(user["password_hash"], password):
            flash("Email or password is incorrect.")
        else:
            session.clear()
            session["user_id"] = user["id"]
            flash("You are signed in.")
            return redirect(url_for("home"))

    return render_page("login", "Sign In")


@app.post("/logout")
def logout():
    if not valid_csrf_token():
        abort(400)
    session.clear()
    flash("You are signed out.")
    return redirect(url_for("home"))


@app.route("/contact", methods=["POST"])
def contact():
    if not valid_csrf_token():
        abort(400)

    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip().lower()
    service = request.form.get("service", "").strip()
    message = request.form.get("message", "").strip()

    if not all([name, email, service, message]):
        flash("Please complete all fields.")
    elif len(name) > 100 or len(email) > 254 or len(message) > 3000:
        flash("One or more fields are too long.")
    elif not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        flash("Please enter a valid email address.")
    elif service not in {
        "Website Development",
        "Software Development",
        "Python Programming",
        "Other",
    }:
        flash("Please select a valid service.")
    elif len(message) < 10:
        flash("Please provide at least 10 characters in your description.")
    else:
        user_id = g.current_user["id"] if g.current_user else None
        get_db().execute(
            """INSERT INTO enquiries (name, email, service, message, user_id)
               VALUES (?, ?, ?, ?, ?)""",
            (name, email, service, message, user_id),
        )
        get_db().commit()
        flash("Your enquiry was saved successfully.")

    return redirect(url_for("contact_page"))


if __name__ == "__main__":
    app.run(debug=False)
