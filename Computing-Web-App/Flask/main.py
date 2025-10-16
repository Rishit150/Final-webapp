from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
import os

app = Flask(__name__)
app.secret_key = "supersecretkey"

# Database path
DB_PATH = os.path.join(os.path.dirname(__file__), "database", "data_source.db")

# ------------------------------
# Database Connection Helper
# ------------------------------


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# ------------------------------
# Root Redirect
# ------------------------------
@app.route("/")
def root():
    return redirect(url_for("signin"))


# ------------------------------
# Sign-In Page
# ------------------------------
@app.route("/signin", methods=["GET", "POST"])
def signin():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM "User Info"
            WHERE "Username" = ? AND "Password" = ?
        """, (username, password))
        user = cursor.fetchone()
        conn.close()

        if user:
            session["full_name"] = user["Full Name"]
            session["username"] = user["Username"]
            return redirect(url_for("homepage"))
        else:
            error = "Invalid username or password."
            return render_template("signin.html", error=error)

    return render_template("signin.html")


# ------------------------------
# Sign-Up Page
# ------------------------------
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        full_name = request.form.get("full_name")
        username = request.form.get("username")
        email = request.form.get("email")
        password = request.form.get("password")

        if not all([full_name, username, email, password]):
            error = "Please fill in all fields."
            return render_template("signup.html", error=error)

        conn = get_db()
        cursor = conn.cursor()
        try:
            cursor.execute(
                (
                    "INSERT INTO \"User Info\" "
                    "(\"Full Name\", \"Username\", \"Email\", \"Password\") "
                    "VALUES (?, ?, ?, ?)"
                ),
                (full_name, username, email, password)
            )
            conn.commit()

            # Auto-login new user
            session["full_name"] = full_name
            session["username"] = username

        except sqlite3.Error as e:
            conn.close()
            return render_template("signup.html", error=f"Database error: {e}")

        conn.close()
        return redirect(url_for("homepage"))

    return render_template("signup.html")


# ------------------------------
# Homepage
# ------------------------------
@app.route("/homepage")
def homepage():
    full_name = session.get("full_name", "User")
    return render_template("partials/homepage.html", full_name=full_name)


# ------------------------------
# Friends Page
# ------------------------------
# ------------------------------
# Friends Page (Simple Version)
# ------------------------------

@app.route("/friends")
def friends():
    # Hardcoded friends
    friends_list = [
        {"name": "Charlie", "status": "Online"},
        {"name": "Alice", "status": "Offline"},
        {"name": "Bob", "status": "Online"},
        {"name": "Eve", "status": "Offline"},
    ]
    return render_template("friends/friends.html", friends_list=friends_list)


# ------------------------------
# Group Chat (Generic)
# ------------------------------
@app.route("/chat/<group_name>", methods=["GET", "POST"])
def group_chat(group_name):
    if "username" not in session:
        return redirect(url_for("signin"))

    conn = get_db()
    cursor = conn.cursor()

    if request.method == "POST":
        message = request.form.get("message")
        username = session.get("username")
        if message:
            cursor.execute("""
                INSERT INTO Messages (group_name, username, message)
                VALUES (?, ?, ?)
            """, (group_name, username, message))
            conn.commit()

    # Load messages for this group
    cursor.execute("""
        SELECT username, message, timestamp
        FROM Messages
        WHERE group_name = ?
        ORDER BY timestamp ASC
    """, (group_name,))
    messages = cursor.fetchall()
    conn.close()

    return render_template(
        "groups/group_chat.html",
        group_name=group_name.title(),
        messages=messages
    )


# ------------------------------
# Settings Page
# ------------------------------
@app.route("/settings")
def settings():
    return render_template("settings/settings.html")


# ------------------------------
# Logout
# ------------------------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("signin"))


# ------------------------------
# Run App
# ------------------------------
if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5100)
