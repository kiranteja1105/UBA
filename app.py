from flask import Flask, render_template, request, redirect, url_for, session
import joblib
import pandas as pd
import mysql.connector
import json

app = Flask(__name__)
app.secret_key = "kpkiranteja@gmail.com"  # Needed for session

# Load model and encoders
model = joblib.load("model.pkl")
encoders = joblib.load("encoders.pkl")

# Database configuration
db_config = {
    "host": "localhost",
    "user": "root",
    "password": "root",  # <-- Replace with your password
    "database": "uba_shield"
}

def safe_label_encode(encoder, value):
    if value in encoder.classes_:
        return encoder.transform([value])[0]
    else:
        return -1

@app.route("/")
def home():
    return render_template("home.html")

@app.route("/login", methods=["GET", "POST"])
def index():
    usernames = encoders["username"].classes_.tolist()
    ips = encoders["ip_address"].classes_.tolist()
    statuses = encoders["status"].classes_.tolist()
    locations = encoders["location"].classes_.tolist()
    devices = encoders["device"].classes_.tolist()

    blocked_message = None

    if request.method == "POST":
        username = request.form["username"]
        # Check if user is blocked
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        cursor.execute("SELECT 1 FROM blocked_users WHERE username=%s", (username,))
        is_blocked = cursor.fetchone()
        cursor.close()
        conn.close()
        if is_blocked:
            blocked_message = "You have been blocked by the admin. Entry restricted."
            return render_template(
                "index.html",
                usernames=usernames,
                ips=ips,
                statuses=statuses,
                locations=locations,
                devices=devices,
                blocked_message=blocked_message
            )

        ip = request.form["ip"]
        status = request.form["status"]
        location = request.form["location"]
        device = request.form["device"]
        attempts = int(request.form["attempts"])

        input_data = {
            "username": safe_label_encode(encoders["username"], username),
            "ip_address": safe_label_encode(encoders["ip_address"], ip),
            "status": safe_label_encode(encoders["status"], status),
            "location": safe_label_encode(encoders["location"], location),
            "device": safe_label_encode(encoders["device"], device),
            "attempts_last_10m": attempts
        }

        input_df = pd.DataFrame([input_data])
        pred = model.predict(input_df)[0]
        prediction = encoders["label"].inverse_transform([pred])[0]

        session["result"] = {
            "username": username,
            "ip": ip,
            "status": status,
            "location": location,
            "device": device,
            "attempts": attempts,
            "prediction": prediction
        }

        # 🔴 INSERT INTO DATABASE
        try:
            conn = mysql.connector.connect(**db_config)
            cursor = conn.cursor()
            query = """
                INSERT INTO logins (username, ip_address, status, location, device, attempts, prediction)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
            values = (username, ip, status, location, device, attempts, prediction)
            cursor.execute(query, values)
            conn.commit()
            cursor.close()
            conn.close()
        except mysql.connector.Error as err:
            print("Database error:", err)

        return redirect(url_for("result"))

    return render_template(
        "index.html",
        usernames=usernames,
        ips=ips,
        statuses=statuses,
        locations=locations,
        devices=devices
    )



@app.route("/result")
def result():
    result_data = session.get("result", None)
    if not result_data:
        return redirect(url_for("index"))
    return render_template("result.html", data=result_data)

@app.route("/admin_login")
def admin_login():
    return render_template("admin_login.html")

@app.route('/admin_dashboard')
def admin_dashboard():
    # Fetch recent logins from 'logins' table
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM logins ORDER BY id DESC LIMIT 20")
    logins = cursor.fetchall()
    cursor.close()
    conn.close()
    # Fetch blocked users
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor()
    cursor.execute("SELECT username FROM blocked_users")
    blocked = set(row[0] for row in cursor.fetchall())
    cursor.close()
    conn.close()
    return render_template('admin_dashboard.html', logins=logins, blocked=blocked)

@app.route('/block_user', methods=['POST'])
def block_user():
    username = request.form['username']
    # Add username to blocked_users table if not already present
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor()
    cursor.execute("INSERT IGNORE INTO blocked_users (username) VALUES (%s)", (username,))
    conn.commit()
    cursor.close()
    conn.close()
    return redirect(url_for('admin_dashboard'))

@app.route('/unblock_user', methods=['POST'])
def unblock_user():
    username = request.form['username']
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM blocked_users WHERE username = %s", (username,))
    conn.commit()
    cursor.close()
    conn.close()
    return redirect(url_for('admin_dashboard'))
    return redirect(url_for('admin_dashboard'))
    username = request.form['username']
    # Add username to blocked_users table if not already present
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor()
    cursor.execute("INSERT IGNORE INTO blocked_users (username) VALUES (%s)", (username,))
    conn.commit()
    cursor.close()
    conn.close()
    return redirect(url_for('admin_dashboard'))

@app.route('/metrics')
def metrics():
    with open('metrics.json', 'r') as f:
        metrics_data = json.load(f)
    return render_template('metrics.html', metrics=metrics_data)

if __name__ == "__main__":
    app.run(debug=True)
