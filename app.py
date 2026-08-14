from flask import Flask, render_template, request, redirect, url_for
from flask_socketio import SocketIO, join_room, emit
import os

app = Flask(__name__)

# SocketIO setup
socketio = SocketIO(app, cors_allowed_origins="*")

# Temporary appointment storage
appointments = []


# =========================
# HOME PAGE
# =========================
@app.route("/")
def home():
    return render_template("home.html")


# =========================
# USER PANEL
# =========================
@app.route("/user", methods=["GET", "POST"])
def user_panel():

    if request.method == "POST":

        appointment = {
            "name": request.form["name"],
            "mobile": request.form["mobile"],
            "date": request.form["date"],
            "time": request.form["time"],
            "purpose": request.form["purpose"],
            "status": "Pending"
        }

        appointments.append(appointment)

        return redirect(url_for("user_panel"))

    return render_template(
        "user.html",
        appointments=appointments
    )


# =========================
# ADMIN LOGIN
# =========================
@app.route("/admin", methods=["GET", "POST"])
def admin_login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        if username == "admin" and password == "ayush@420":
            return redirect(url_for("admin_panel"))

        return "Wrong Username or Password!"

    return render_template("admin_login.html")


# =========================
# ADMIN DASHBOARD
# =========================
@app.route("/admin/dashboard")
def admin_panel():

    return render_template(
        "admin.html",
        appointments=appointments
    )


# =========================
# ACCEPT APPOINTMENT
# =========================
@app.route("/accept/<int:index>")
def accept_appointment(index):

    if 0 <= index < len(appointments):
        appointments[index]["status"] = "Accepted"

    return redirect(url_for("admin_panel"))


# =========================
# REJECT APPOINTMENT
# =========================
@app.route("/reject/<int:index>")
def reject_appointment(index):

    if 0 <= index < len(appointments):
        appointments[index]["status"] = "Rejected"

    return redirect(url_for("admin_panel"))


# =========================
# CALL ROOM
# =========================
@app.route("/call/<int:index>")
def call_room(index):

    if 0 <= index < len(appointments):

        appointment = appointments[index]

        if appointment["status"] == "Accepted":

            return render_template(
                "call.html",
                appointment=appointment,
                room=str(index)
            )

    return "Call is not available. Appointment must be accepted first."


# =========================
# SOCKET: JOIN CALL ROOM
# =========================
@socketio.on("join")
def on_join(data):

    room = data["room"]

    join_room(room)

    emit(
        "user_joined",
        {"message": "Another user joined the call"},
        to=room
    )


# =========================
# SOCKET: WEBRTC SIGNALING
# =========================
@socketio.on("signal")
def handle_signal(data):

    room = data["room"]

    emit(
        "signal",
        data,
        to=room,
        include_self=False
    )


# =========================
# RUN APP
# =========================
if __name__ == "__main__":

    port = int(os.environ.get("PORT", 5000))

    socketio.run(
        app,
        host="0.0.0.0",
        port=port,
        debug=False,
        allow_unsafe_werkzeug=True
    )