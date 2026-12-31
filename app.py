import os
import sqlite3
import uuid

from flask import (
    Flask, render_template, request,
    redirect, url_for, flash, send_from_directory, session
)
from werkzeug.utils import secure_filename
from difflib import SequenceMatcher
from werkzeug.security import check_password_hash
from PIL import Image, UnidentifiedImageError


app = Flask(__name__)

app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024
app.secret_key = os.environ.get(
    "SECRET_KEY",
    "campusconnect-development-key-change-before-deployment"
)

ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD_HASH = os.environ.get("ADMIN_PASSWORD_HASH")

print("ADMIN PASSWORD HASH CONFIGURED:", bool(ADMIN_PASSWORD_HASH))

# Upload folder
UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

DATABASE = "campusconnect.db"
print("DATABASE PATH:", os.path.abspath(DATABASE))

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}


# -----------------------------------------
# Calculate similarity between lost and found items
# -----------------------------------------

def calculate_similarity(lost_item, found_item):

    name_score = SequenceMatcher(
        None,
        (lost_item["item_name"] or "").lower(),
        (found_item["item_name"] or "").lower()
    ).ratio()

    category_score = (
        1 if (lost_item["category"] or "").lower()
        == (found_item["category"] or "").lower() else 0
    )

    location_score = SequenceMatcher(
        None,
        (lost_item["location"] or "").lower(),
        (found_item["location"] or "").lower()
    ).ratio()

    description_score = SequenceMatcher(
        None,
        (lost_item["description"] or "").lower(),
        (found_item["description"] or "").lower()
    ).ratio()

    final_score = (
        name_score * 0.50
        + category_score * 0.20
        + location_score * 0.20
        + description_score * 0.10
    )

    return final_score


# -----------------------------------------
# Check image file type
# -----------------------------------------

def allowed_file(filename):

    if not filename or "." not in filename:
        return False

    extension = filename.rsplit(".", 1)[1].lower()

    return extension in ALLOWED_EXTENSIONS


# -----------------------------------------
# Create database and tables
# -----------------------------------------

def init_db():

    connection = sqlite3.connect(DATABASE)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            report_type TEXT NOT NULL,
            item_name TEXT NOT NULL,
            category TEXT NOT NULL,
            location TEXT NOT NULL,
            item_date TEXT NOT NULL,
            description TEXT NOT NULL,
            image TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS claims (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_id INTEGER NOT NULL,
            student_name TEXT NOT NULL,
            student_email TEXT NOT NULL,
            ownership_proof TEXT NOT NULL,
            status TEXT DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (item_id) REFERENCES items(id)
        )
    """)

    # Add recovery status to existing items table
    columns = connection.execute(
        "PRAGMA table_info(items)"
    ).fetchall()

    column_names = [column[1] for column in columns]

    if "status" not in column_names:

        connection.execute("""
            ALTER TABLE items
            ADD COLUMN status TEXT DEFAULT 'Active'
        """)

    # Create notifications table independently
    connection.execute("""
        CREATE TABLE IF NOT EXISTS notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_id INTEGER NOT NULL,
            message TEXT NOT NULL,
            is_read INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (item_id) REFERENCES items(id)
        )
    """)

    connection.commit()
    connection.close()


# -----------------------------------------
# Homepage
# -----------------------------------------

@app.route("/")
def home():

    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row

    items = connection.execute(
        "SELECT * FROM items ORDER BY id DESC"
    ).fetchall()

    connection.close()

    return render_template("index.html", items=items)


# -----------------------------------------
# Smart Lost and Found Matching
# -----------------------------------------

@app.route("/smart-matches")
def smart_matches():

    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row

    lost_items = connection.execute("""
        SELECT * FROM items
        WHERE report_type = 'Lost'
        AND status = 'Active'
    """).fetchall()

    found_items = connection.execute("""
        SELECT * FROM items
        WHERE report_type = 'Found'
        AND status = 'Active'
    """).fetchall()

    matches = []
    seen_pairs = set()

    # Compare every lost item with every found item
    for lost in lost_items:

        for found in found_items:

            score = calculate_similarity(
                lost,
                found
            )

            if score >= 0.60:

                pair = (lost["id"], found["id"])

                if pair not in seen_pairs:

                    seen_pairs.add(pair)

                    matches.append({
                        "lost": lost,
                        "found": found,
                        "score": round(score * 100)
                    })

                    # Create notification for the lost item
                    message = (
                        f"Possible match found for your lost item: "
                        f"{lost['item_name']} at {found['location']}."
                    )

                    existing_notification = connection.execute(
                        """
                        SELECT id FROM notifications
                        WHERE item_id = ? AND message = ?
                        """,
                        (lost["id"], message)
                    ).fetchone()

                    if not existing_notification:

                        connection.execute(
                            """
                            INSERT INTO notifications
                            (item_id, message)
                            VALUES (?, ?)
                            """,
                            (lost["id"], message)
                        )

    connection.commit()
    connection.close()

    return render_template(
        "smart_matches.html",
        matches=matches
    )


# -----------------------------------------
# Display notifications
# -----------------------------------------

@app.route("/notifications")
def view_notifications():

    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row

    notifications = connection.execute("""
        SELECT * FROM notifications
        ORDER BY id DESC
    """).fetchall()

    connection.close()

    return render_template(
        "notifications.html",
        notifications=notifications
    )


# -----------------------------------------
# Mark notification as read
# -----------------------------------------

@app.route(
    "/mark-notification-read/<int:notification_id>",
    methods=["POST"]
)
def mark_notification_read(notification_id):

    connection = sqlite3.connect(DATABASE)

    connection.execute(
        "UPDATE notifications SET is_read = 1 WHERE id = ?",
        (notification_id,)
    )

    connection.commit()
    connection.close()

    return redirect(url_for("view_notifications"))


# -----------------------------------------
# Submit lost or found report
# -----------------------------------------

@app.route("/submit-report", methods=["POST"])
def submit_report():

    report_type = request.form.get("reportType", "").strip()
    item_name = request.form.get("itemName", "").strip()
    category = request.form.get("category", "").strip()
    location = request.form.get("location", "").strip()
    item_date = request.form.get("itemDate", "").strip()
    description = request.form.get("description", "").strip()

    if not all([
        report_type, item_name, category,
        location, item_date, description
    ]):

        flash("Please fill in all required fields.")
        return redirect(url_for("home") + "#report")

    if report_type not in {"Lost", "Found"}:

        flash("Please select a valid report type.")
        return redirect(url_for("home") + "#report")

    image_name = None
    image = request.files.get("itemImage")

    # Process image only when an image is uploaded
    if image and image.filename:

        if not allowed_file(image.filename):

            flash("Please upload a JPG, PNG or WEBP image.")
            return redirect(url_for("home") + "#report")

        try:

            image.stream.seek(0)
            uploaded_image = Image.open(image.stream)
            uploaded_image.verify()

            if uploaded_image.format not in ["JPEG", "PNG", "WEBP"]:

                flash("Invalid image format.")
                return redirect(url_for("home") + "#report")

            image.stream.seek(0)

        except (UnidentifiedImageError, OSError):

            flash("The uploaded file is not a valid image.")
            return redirect(url_for("home") + "#report")

        safe_name = secure_filename(image.filename)
        image_name = f"{uuid.uuid4().hex}_{safe_name}"

        image.save(
            os.path.join(app.config["UPLOAD_FOLDER"], image_name)
        )

    connection = sqlite3.connect(DATABASE)

    connection.execute("""
        INSERT INTO items
        (report_type, item_name, category, location,
         item_date, description, image)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        report_type, item_name, category, location,
        item_date, description, image_name
    ))

    connection.commit()
    connection.close()

    flash("Your report has been submitted successfully!")

    return redirect(url_for("home") + "#items")


# -----------------------------------------
# Submit an item claim
# -----------------------------------------

@app.route("/submit-claim", methods=["POST"])
def submit_claim():

    print("SUBMIT CLAIM ROUTE REACHED")

    item_id = request.form.get("item_id", "").strip()
    student_name = request.form.get("student_name", "").strip()
    student_email = request.form.get("student_email", "").strip()
    ownership_proof = request.form.get("ownership_proof", "").strip()

    if not all([
        item_id, student_name,
        student_email, ownership_proof
    ]):

        flash("Please complete all claim details.")
        return redirect(url_for("home") + "#items")

    connection = sqlite3.connect(DATABASE)

    item = connection.execute(
        """
        SELECT id FROM items
        WHERE id = ? AND report_type = 'Found'
        """,
        (item_id,)
    ).fetchone()

    print("CLAIM CHECK:", item_id, student_email)

    if item is None:

        connection.close()

        flash("This found item is not available for claiming.")
        return redirect(url_for("home") + "#items")

    # Prevent duplicate claims from the same student
    print("DEBUG ITEM ID:", item_id)
    print("DEBUG STUDENT EMAIL:", student_email)

    existing_claim = connection.execute(
        """
        SELECT id FROM claims
        WHERE item_id = ?
        AND LOWER(student_email) = LOWER(?)
        """,
        (item_id, student_email)
    ).fetchone()

    print("DEBUG EXISTING CLAIM:", existing_claim)

    if existing_claim:

        connection.close()

        flash("You have already submitted a claim for this item.")
        return redirect(url_for("home") + "#items")

    connection.execute("""
        INSERT INTO claims
        (item_id, student_name, student_email, ownership_proof)
        VALUES (?, ?, ?, ?)
    """, (
        item_id, student_name,
        student_email, ownership_proof
    ))

    connection.commit()
    connection.close()

    flash("Your claim has been submitted successfully!")

    return redirect(url_for("home") + "#items")


# -----------------------------------------
# Display uploaded photographs
# -----------------------------------------

@app.route("/uploads/<filename>")
def uploaded_file(filename):

    return send_from_directory(
        app.config["UPLOAD_FOLDER"],
        filename
    )


# -----------------------------------------
# Admin Login
# -----------------------------------------

@app.route("/admin-login", methods=["GET", "POST"])
def admin_login():

    if request.method == "POST":

        username = request.form.get("username", "")
        password = request.form.get("password", "")

        if (
            username == ADMIN_USERNAME
            and ADMIN_PASSWORD_HASH
            and check_password_hash(ADMIN_PASSWORD_HASH, password)
        ):

            session["admin_logged_in"] = True

            flash("Admin login successful!")

            return redirect(url_for("admin_dashboard"))

        flash("Invalid username or password.")

    return render_template("admin_login.html")


# -----------------------------------------
# Admin Dashboard
# -----------------------------------------

@app.route("/admin-dashboard")
def admin_dashboard():

    if not session.get("admin_logged_in"):

        flash("Please login as admin first.")
        return redirect(url_for("admin_login"))

    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row

    claims = connection.execute("""
        SELECT claims.*, items.item_name,
               items.category, items.location
        FROM claims
        JOIN items ON claims.item_id = items.id
        ORDER BY claims.id DESC
    """).fetchall()

    # Dashboard statistics
    total_reports = connection.execute(
        "SELECT COUNT(*) FROM items"
    ).fetchone()[0]

    lost_items = connection.execute(
        "SELECT COUNT(*) FROM items WHERE report_type = 'Lost'"
    ).fetchone()[0]

    found_items = connection.execute(
        "SELECT COUNT(*) FROM items WHERE report_type = 'Found'"
    ).fetchone()[0]

    pending_claims = connection.execute(
        "SELECT COUNT(*) FROM claims WHERE status = 'Pending'"
    ).fetchone()[0]

    connection.close()

    return render_template(
        "admin_dashboard.html",
        claims=claims,
        total_reports=total_reports,
        lost_items=lost_items,
        found_items=found_items,
        pending_claims=pending_claims
    )


# -----------------------------------------
# Approve or Reject a Claim
# -----------------------------------------

@app.route("/update-claim/<int:claim_id>", methods=["POST"])
def update_claim(claim_id):

    if not session.get("admin_logged_in"):

        flash("Please login as admin first.")
        return redirect(url_for("admin_login"))

    status = request.form.get("status")

    if status not in {"Approved", "Rejected"}:

        flash("Invalid claim status.")
        return redirect(url_for("admin_dashboard"))

    connection = sqlite3.connect(DATABASE)

    connection.execute(
        "UPDATE claims SET status = ? WHERE id = ?",
        (status, claim_id)
    )

    connection.commit()
    connection.close()

    flash(f"Claim {status.lower()} successfully!")

    return redirect(url_for("admin_dashboard"))


# -----------------------------------------
# Admin Logout
# -----------------------------------------

@app.route("/admin-logout", methods=["POST"])
def admin_logout():

    session.pop("admin_logged_in", None)

    flash("You have logged out successfully!")

    return redirect(url_for("home"))


# -----------------------------------------
# Mark item as recovered
# -----------------------------------------

@app.route("/mark-recovered/<int:item_id>", methods=["POST"])
def mark_recovered(item_id):

    if not session.get("admin_logged_in"):

        flash("Please login as admin first.")
        return redirect(url_for("admin_login"))

    connection = sqlite3.connect(DATABASE)

    connection.execute(
        "UPDATE items SET status = 'Recovered' WHERE id = ?",
        (item_id,)
    )

    connection.commit()
    connection.close()

    flash("Item marked as recovered successfully!")

    return redirect(url_for("admin_dashboard"))


# -----------------------------------------
# Initialize database
# -----------------------------------------

init_db()


if __name__ == "__main__":
    app.run(debug=True)