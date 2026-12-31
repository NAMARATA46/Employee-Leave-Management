
from datetime import datetime
from functools import wraps

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash
)

from werkzeug.security import generate_password_hash, check_password_hash

from database import get_db_connection, create_table


app = Flask(__name__)

app.secret_key = "local-practice-secret-key-change-later"

create_table()


# =========================================
# EMPLOYEE LOGIN REQUIRED
# =========================================

def login_required(route_function):

    @wraps(route_function)
    def wrapper(*args, **kwargs):

        if "employee_id" not in session:
            return redirect(url_for("login"))

        return route_function(*args, **kwargs)

    return wrapper


# =========================================
# HR LOGIN REQUIRED
# =========================================

def hr_login_required(route_function):

    @wraps(route_function)
    def wrapper(*args, **kwargs):

        if "hr_id" not in session:
            return redirect(url_for("hr_login"))

        return route_function(*args, **kwargs)

    return wrapper


# =========================================
# HOME PAGE
# =========================================

@app.route("/")
def home():

    return render_template("index.html")


# =========================================
# EMPLOYEE REGISTRATION
# =========================================

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        employee_name = request.form.get("employee_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not employee_name or not email or not password:
            flash("Please fill in all fields.")
            return redirect(url_for("register"))

        if len(password) < 8:
            flash("Password must contain at least 8 characters.")
            return redirect(url_for("register"))

        connection = get_db_connection()

        existing_email = connection.execute(
            "SELECT id FROM employees WHERE email = ?",
            (email,)
        ).fetchone()

        if existing_email:
            connection.close()
            flash("Email already registered.")
            return redirect(url_for("register"))

        employee = connection.execute(
            "SELECT * FROM employees WHERE employee_name = ?",
            (employee_name,)
        ).fetchone()

        hashed_password = generate_password_hash(password)

        if employee:

            if employee["email"] or employee["password"]:
                connection.close()
                flash("This employee name is already registered.")
                return redirect(url_for("register"))

            connection.execute(
                """
                UPDATE employees
                SET email = ?, password = ?
                WHERE id = ?
                """,
                (email, hashed_password, employee["id"])
            )

        else:

            connection.execute(
                """
                INSERT INTO employees
                (employee_name, email, password)
                VALUES (?, ?, ?)
                """,
                (employee_name, email, hashed_password)
            )

        connection.commit()
        connection.close()

        flash("Registration successful. Please log in.")
        return redirect(url_for("login"))

    return render_template("register.html")


# =========================================
# EMPLOYEE LOGIN
# =========================================

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        connection = get_db_connection()

        employee = connection.execute(
            "SELECT * FROM employees WHERE email = ?",
            (email,)
        ).fetchone()

        connection.close()

        if employee and employee["password"]:

            if check_password_hash(employee["password"], password):

                session.clear()

                session["employee_id"] = employee["id"]
                session["employee_name"] = employee["employee_name"]

                return redirect(url_for("dashboard"))

        flash("Invalid email or password.")
        return redirect(url_for("login"))

    return render_template("login.html")


# =========================================
# EMPLOYEE LOGOUT
# =========================================

@app.route("/logout")
def logout():

    session.clear()

    flash("You have been logged out.")

    return redirect(url_for("login"))


# =========================================
# EMPLOYEE DASHBOARD
# =========================================

@app.route("/dashboard")
@login_required
def dashboard():

    connection = get_db_connection()

    employee = connection.execute(
        "SELECT * FROM employees WHERE id = ?",
        (session["employee_id"],)
    ).fetchone()

    if employee is None:
        connection.close()
        session.clear()
        return redirect(url_for("login"))

    employee_name = employee["employee_name"]

    stats = connection.execute(
        """
        SELECT
            COUNT(*) AS total_requests,
            SUM(CASE WHEN status = 'Pending' THEN 1 ELSE 0 END) AS pending,
            SUM(CASE WHEN status = 'Approved' THEN 1 ELSE 0 END) AS approved,
            SUM(CASE WHEN status = 'Rejected' THEN 1 ELSE 0 END) AS rejected
        FROM leave_applications
        WHERE employee_name = ?
        """,
        (employee_name,)
    ).fetchone()

    recent_applications = connection.execute(
        """
        SELECT *
        FROM leave_applications
        WHERE employee_name = ?
        ORDER BY id DESC
        LIMIT 5
        """,
        (employee_name,)
    ).fetchall()

    leave_balance = employee["leave_balance"]

    connection.close()

    return render_template(
        "dashboard.html",
        employee=employee,
        statistics=stats,
        leave_balance=leave_balance,
        recent_applications=recent_applications
    )


# =========================================
# APPLY FOR LEAVE
# =========================================

@app.route("/apply-leave", methods=["GET", "POST"])
@login_required
def apply_leave():

    connection = get_db_connection()

    employee = connection.execute(
        "SELECT * FROM employees WHERE id = ?",
        (session["employee_id"],)
    ).fetchone()

    if employee is None:
        connection.close()
        session.clear()
        return redirect(url_for("login"))

    if request.method == "POST":

        start_date = request.form.get("start_date", "")
        end_date = request.form.get("end_date", "")
        reason = request.form.get("reason", "").strip()

        if not start_date or not end_date or not reason:
            connection.close()
            flash("Please fill in all leave application fields.")
            return redirect(url_for("apply_leave"))

        try:
            start = datetime.strptime(start_date, "%Y-%m-%d").date()
            end = datetime.strptime(end_date, "%Y-%m-%d").date()

        except ValueError:
            connection.close()
            flash("Please enter valid dates.")
            return redirect(url_for("apply_leave"))

        if end < start:
            connection.close()
            flash("End date cannot be before start date.")
            return redirect(url_for("apply_leave"))

        total_days = (end - start).days + 1

        if total_days > employee["leave_balance"]:
            connection.close()
            flash("Insufficient leave balance.")
            return redirect(url_for("apply_leave"))

        connection.execute(
            """
            INSERT INTO leave_applications
            (
                employee_name,
                start_date,
                end_date,
                reason,
                status,
                total_days
            )
            VALUES (?, ?, ?, ?, 'Pending', ?)
            """,
            (
                employee["employee_name"],
                start_date,
                end_date,
                reason,
                total_days
            )
        )

        connection.commit()
        connection.close()

        flash("Leave application submitted successfully.")
        return redirect(url_for("leave_history"))

    leave_balance = employee["leave_balance"]

    connection.close()

    return render_template(
        "apply_leave.html",
        employee=employee,
        leave_balance=leave_balance
    )


# =========================================
# EMPLOYEE LEAVE HISTORY
# =========================================

@app.route("/leave-history")
@login_required
def leave_history():

    connection = get_db_connection()

    employee = connection.execute(
        "SELECT * FROM employees WHERE id = ?",
        (session["employee_id"],)
    ).fetchone()

    if employee is None:
        connection.close()
        session.clear()
        return redirect(url_for("login"))

    applications = connection.execute(
        """
        SELECT *
        FROM leave_applications
        WHERE employee_name = ?
        ORDER BY id DESC
        """,
        (employee["employee_name"],)
    ).fetchall()

    connection.close()

    return render_template(
        "leave_history.html",
        employee=employee,
        applications=applications
    )


# =========================================
# HR LOGIN
# =========================================

@app.route("/hr-login", methods=["GET", "POST"])
def hr_login():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        connection = get_db_connection()

        hr = connection.execute(
            "SELECT * FROM hr_users WHERE email = ?",
            (email,)
        ).fetchone()

        connection.close()

        if hr and check_password_hash(hr["password"], password):

            session.clear()

            session["hr_id"] = hr["id"]
            session["hr_name"] = hr["hr_name"]

            return redirect(url_for("hr_dashboard"))

        flash("Invalid HR email or password.")
        return redirect(url_for("hr_login"))

    return render_template("hr_login.html")


# =========================================
# HR LOGOUT
# =========================================

@app.route("/hr-logout")
def hr_logout():

    session.clear()

    flash("HR account logged out successfully.")

    return redirect(url_for("hr_login"))

# =========================================
# HR HOME DASHBOARD
# =========================================

@app.route("/hr")
@hr_login_required
def hr_dashboard():

    connection = get_db_connection()

    pending_count = connection.execute(
        "SELECT COUNT(*) FROM leave_applications WHERE status = 'Pending'"
    ).fetchone()[0]

    approved_count = connection.execute(
        "SELECT COUNT(*) FROM leave_applications WHERE status = 'Approved'"
    ).fetchone()[0]

    rejected_count = connection.execute(
        "SELECT COUNT(*) FROM leave_applications WHERE status = 'Rejected'"
    ).fetchone()[0]

    employee_count = connection.execute(
        "SELECT COUNT(*) FROM employees"
    ).fetchone()[0]

    connection.close()

    statistics = {
        "pending": pending_count,
        "approved": approved_count,
        "rejected": rejected_count,
        "employees": employee_count
    }

    return render_template(
        "hr_home.html",
        statistics=statistics
    )


# =========================================
# HR LEAVE APPLICATIONS
# =========================================

@app.route("/hr/leaves")
@hr_login_required
def hr_leave_applications():

    connection = get_db_connection()

    applications = connection.execute(
        """
        SELECT *
        FROM leave_applications
        ORDER BY id DESC
        """
    ).fetchall()

    connection.close()

    return render_template(
        "hr_dashboard.html",
        applications=applications
    )


# =========================================
# HR APPROVE / REJECT LEAVE
# =========================================

@app.route("/update-status/<int:leave_id>/<status>", methods=["POST"])
@hr_login_required
def update_status(leave_id, status):

    if status not in ["Approved", "Rejected"]:
        flash("Invalid leave status.")
        return redirect(url_for("hr_leave_applications"))

    connection = get_db_connection()

    application = connection.execute(
        """
        SELECT *
        FROM leave_applications
        WHERE id = ?
        """,
        (leave_id,)
    ).fetchone()

    if application is None:
        connection.close()
        flash("Leave application not found.")
        return redirect(url_for("hr_leave_applications"))

    if application["status"] != "Pending":
        connection.close()
        flash("This application has already been processed.")
        return redirect(url_for("hr_leave_applications"))

    if status == "Approved":

        employee = connection.execute(
            """
            SELECT *
            FROM employees
            WHERE employee_name = ?
            """,
            (application["employee_name"],)
        ).fetchone()

        if employee is None:
            connection.close()
            flash("Employee record not found.")
            return redirect(url_for("hr_leave_applications"))

        if employee["leave_balance"] < application["total_days"]:
            connection.close()
            flash("Insufficient employee leave balance.")
            return redirect(url_for("hr_leave_applications"))

        connection.execute(
            """
            UPDATE employees
            SET leave_balance = leave_balance - ?
            WHERE id = ?
            """,
            (application["total_days"], employee["id"])
        )

    connection.execute(
        """
        UPDATE leave_applications
        SET status = ?
        WHERE id = ?
        """,
        (status, leave_id)
    )

    connection.commit()
    connection.close()

    flash(f"Leave application {status.lower()} successfully.")

    return redirect(url_for("hr_leave_applications"))


# =========================================
# RUN FLASK APPLICATION
# =========================================

if __name__ == "__main__":

    app.run(debug=True)

