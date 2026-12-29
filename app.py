from flask import Flask, render_template, request, redirect, url_for
from database import get_db_connection, create_table

app = Flask(__name__)

# Create database table when application starts
create_table()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


@app.route("/leave-history")
def leave_history():

    connection = get_db_connection()

    applications = connection.execute(
        "SELECT * FROM leave_applications ORDER BY id DESC"
    ).fetchall()

    connection.close()

    return render_template(
        "leave_history.html",
        applications=applications
    )


@app.route("/apply-leave", methods=["GET", "POST"])
def apply_leave():

    if request.method == "POST":

        employee_name = request.form.get("employee_name")
        start_date = request.form.get("start_date")
        end_date = request.form.get("end_date")
        reason = request.form.get("reason")

        connection = get_db_connection()

        connection.execute(
            """
            INSERT INTO leave_applications
            (employee_name, start_date, end_date, reason)
            VALUES (?, ?, ?, ?)
            """,
            (employee_name, start_date, end_date, reason)
        )

        connection.commit()
        connection.close()

        return "Leave Request Saved Successfully!"

    return render_template("apply_leave.html")


@app.route("/hr-dashboard")
def hr_dashboard():

    connection = get_db_connection()

    applications = connection.execute(
        "SELECT * FROM leave_applications ORDER BY id DESC"
    ).fetchall()

    connection.close()

    return render_template(
        "hr_dashboard.html",
        applications=applications
    )


@app.route("/update-status/<int:application_id>/<status>", methods=["POST"])
def update_status(application_id, status):

    if status not in ["Approved", "Rejected"]:
        return "Invalid status", 400

    connection = get_db_connection()

    connection.execute(
        "UPDATE leave_applications SET status = ? WHERE id = ?",
        (status, application_id)
    )

    connection.commit()
    connection.close()

    return redirect(url_for("hr_dashboard"))


if __name__ == "__main__":
    app.run(debug=True)
