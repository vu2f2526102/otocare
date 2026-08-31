from flask import Flask, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from db import get_db, init_app, init_db

app = Flask(__name__)
app.secret_key = "your-secret-key-here"  # CHANGE THIS in production

# Register DB teardown
init_app(app)

# Initialize database on first run
with app.app_context():
    init_db()


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        db = get_db()
        user = db.execute(
            "SELECT * FROM users WHERE username = ? OR email = ?", (username, username)
        ).fetchone()
        if user and check_password_hash(user["password_hash"], password):
            session["user_id"] = user["id"]
            session["role"] = user["role"]
            session["username"] = user["username"]
            flash("Logged in successfully!", "success")
            if user["role"] == "service_center":
                return redirect(url_for("sc_dashboard"))
            elif user["role"] == "admin":
                return redirect(url_for("admin_dashboard"))
            else:
                return redirect(url_for("customer_home"))
        else:
            flash("Invalid username or password", "error")
    return render_template("auth/login.html")


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]
        role = request.form["role"]  # 'customer' or 'service_center'

        db = get_db()
        # Check if user exists
        existing = db.execute(
            "SELECT id FROM users WHERE username = ? OR email = ?", (username, email)
        ).fetchone()
        if existing:
            flash("Username or email already taken", "error")
            return redirect(url_for("register"))

        hash = generate_password_hash(password)
        cur = db.execute(
            "INSERT INTO users (username, email, password_hash, role) VALUES (?, ?, ?, ?)",
            (username, email, hash, role),
        )
        user_id = cur.lastrowid

        if role == "service_center":
            name = request.form["sc_name"]
            address = request.form["sc_address"]
            phone = request.form["sc_phone"]
            db.execute(
                "INSERT INTO service_centers (user_id, name, address, phone) VALUES (?, ?, ?, ?)",
                (user_id, name, address, phone),
            )

        db.commit()
        flash("Registration successful! Please login.", "success")
        return redirect(url_for("login"))

    return render_template("auth/register.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("index"))


# Placeholder routes for dashboards
@app.route("/sc/dashboard")
def sc_dashboard():
    # Check if user is a service_center
    if "user_id" not in session or session["role"] != "service_center":
        flash("Please login as a service center.", "error")
        return redirect(url_for("login"))
    return "Service Center Dashboard (to be implemented)"


@app.route("/customer/home")
def customer_home():
    if "user_id" not in session or session["role"] != "customer":
        flash("Please login as a customer.", "error")
        return redirect(url_for("login"))
    return "Customer Home (to be implemented)"


@app.route("/admin/dashboard")
def admin_dashboard():
    if "user_id" not in session or session["role"] != "admin":
        flash("Please login as an admin.", "error")
        return redirect(url_for("login"))
    return "Admin Dashboard (to be implemented)"


@app.route("/browse")
def browse():
    # This will later show search results
    return "Search results page (to be implemented)"


if __name__ == "__main__":
    app.run(debug=True)
