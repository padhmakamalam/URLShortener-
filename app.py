from flask import Flask, request, redirect, render_template, url_for
import sqlite3
import string
import random

app = Flask(__name__)
DB_NAME = "database.db"


# ---------- DATABASE SETUP ----------
def init_db():
    """Creates the database table if it doesn't already exist."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS urls (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            short_code TEXT UNIQUE NOT NULL,
            original_url TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


# ---------- HELPER FUNCTIONS ----------
def generate_short_code(length=6):
    """Generates a random short code, e.g. 'aB3xZ9'."""
    characters = string.ascii_letters + string.digits
    return ''.join(random.choice(characters) for _ in range(length))


def save_url(short_code, original_url):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO urls (short_code, original_url) VALUES (?, ?)",
        (short_code, original_url)
    )
    conn.commit()
    conn.close()


def get_original_url(short_code):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT original_url FROM urls WHERE short_code = ?",
        (short_code,)
    )
    result = cursor.fetchone()
    conn.close()
    return result[0] if result else None


# ---------- ROUTES ----------
@app.route("/", methods=["GET"])
def home():
    return render_template("index.html")


@app.route("/shorten", methods=["POST"])
def shorten_url():
    """API endpoint: accepts a long URL and returns a short one."""
    original_url = request.form.get("original_url")

    if not original_url:
        return render_template("index.html", error="Please enter a URL.")

    # Add http:// if the user forgot to type it
    if not original_url.startswith(("http://", "https://")):
        original_url = "http://" + original_url

    short_code = generate_short_code()
    save_url(short_code, original_url)

    short_url = request.host_url + short_code
    return render_template("index.html", short_url=short_url)


@app.route("/<short_code>")
def redirect_to_url(short_code):
    """Redirect route: takes the short code and sends user to original URL."""
    original_url = get_original_url(short_code)

    if original_url:
        return redirect(original_url)
    else:
        return "Short URL not found!", 404


# ---------- RUN THE APP ----------
if __name__ == "__main__":
    init_db()
    app.run(debug=True)
