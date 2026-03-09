from flask import Flask, render_template, request, redirect, session
import sqlite3
import requests
import math
import uuid

app = Flask(__name__)
app.secret_key = "construction_secret"

DB = "database.db"

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "granite:3.3-2b"


# ---------------- DATABASE ----------------

def init_db():

    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS projects(
    id TEXT PRIMARY KEY,
    area INTEGER,
    floors INTEGER,
    workers INTEGER,
    days INTEGER,
    cost INTEGER
    )
    """)

    conn.commit()
    conn.close()


init_db()


# ---------------- LOGIN PAGE ----------------

@app.route("/", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        if username == "admin" and password == "admin123":

            session["user"] = username
            return redirect("/dashboard")

    return render_template("login.html")


# ---------------- DASHBOARD ----------------

@app.route("/dashboard")
def dashboard():

    if "user" not in session:
        return redirect("/")

    return render_template("dashboard.html")


# ---------------- LOGOUT ----------------

@app.route("/logout")
def logout():

    session.pop("user", None)
    return redirect("/")


# ---------------- CALCULATE PROJECT ----------------

def calculate(area, floors):

    total_area = area * floors

    workers = math.ceil(total_area / 50)
    days = math.ceil(total_area / 30)
    cost = total_area * 1500

    return workers, days, cost


# ---------------- AI BUILDING DESCRIPTION ----------------

def generate_building_image(area, floors):

    prompt = f"""
Generate a realistic building design description.
Area {area} sq yards
Floors {floors}
Describe the architecture style.
"""

    try:

        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL,
                "prompt": prompt,
                "stream": False
            }
        )

        data = response.json()

        return data["response"]

    except:
        return "AI building design unavailable"


# ---------------- CREATE PROJECT ----------------

@app.route("/create", methods=["POST"])
def create():

    area = int(request.form["area"])
    floors = int(request.form["floors"])

    workers, days, cost = calculate(area, floors)

    image_prompt = generate_building_image(area, floors)

    pid = str(uuid.uuid4())

    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute("""
    INSERT INTO projects VALUES (?,?,?,?,?,?)
    """, (pid, area, floors, workers, days, cost))

    conn.commit()
    conn.close()

    return render_template(
        "result.html",
        area=area,
        floors=floors,
        workers=workers,
        days=days,
        cost=cost,
        image_prompt=image_prompt
    )


# ---------------- PROJECT HISTORY ----------------

@app.route("/history")
def history():

    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute("SELECT * FROM projects")

    data = c.fetchall()

    conn.close()

    return {"projects": data}


# ---------------- RUN SERVER ----------------

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
