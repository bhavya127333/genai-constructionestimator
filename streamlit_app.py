import streamlit as st
import sqlite3
import math
import uuid
import requests

DB = "database.db"

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL = "granite:3.3-2b"


# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="Construction AI Planner",
    page_icon="🏗",
    layout="wide"
)


# ---------------- COLORFUL UI ----------------

st.markdown("""
<style>

body{
background: linear-gradient(135deg,#667eea,#764ba2);
}

.stApp{
background: linear-gradient(135deg,#667eea,#764ba2);
}

section[data-testid="stSidebar"]{
background: linear-gradient(180deg,#1e3c72,#2a5298);
color:white;
}

h1,h2,h3,h4,p,label{
color:white;
}

.card{
background: rgba(255,255,255,0.15);
padding:30px;
border-radius:15px;
text-align:center;
backdrop-filter: blur(8px);
box-shadow:0px 4px 15px rgba(0,0,0,0.3);
}

.stButton>button{
background:#ff6b6b;
color:white;
border-radius:10px;
height:40px;
width:100%;
font-weight:bold;
}

</style>
""", unsafe_allow_html=True)


# ---------------- DATABASE ----------------

def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS projects(
        id TEXT,
        username TEXT,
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


# ---------------- LOGIN FUNCTIONS ----------------

def register_user(username,password):
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute(
        "INSERT INTO users (username,password) VALUES (?,?)",
        (username,password)
    )

    conn.commit()
    conn.close()


def login_user(username,password):
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute(
        "SELECT * FROM users WHERE username=? AND password=?",
        (username,password)
    )

    user = c.fetchone()
    conn.close()

    return user


# ---------------- CALCULATION ----------------

def calculate(area,floors):

    total_area = area*floors

    workers = math.ceil(total_area/50)
    days = math.ceil(total_area/30)
    cost = total_area*1500

    return workers,days,cost


# ---------------- AI DESCRIPTION ----------------

def generate_description(area,floors):

    prompt=f"""
Describe a modern building design.

Area {area} sq yards
Floors {floors}

Explain architecture style and materials.
"""

    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model":MODEL,
                "prompt":prompt,
                "stream":False
            }
        )

        data=response.json()

        return data["response"]

    except:
        return "AI description unavailable"


# ---------------- SESSION ----------------

if "user" not in st.session_state:
    st.session_state.user=None


# ---------------- LOGIN PAGE ----------------

if st.session_state.user is None:

    st.title("🏗 Construction AI Planner")

    menu = st.selectbox(
        "Select Option",
        ["Login","Register"]
    )


    if menu=="Login":

        username=st.text_input("Username")
        password=st.text_input("Password",type="password")

        if st.button("Login"):

            user=login_user(username,password)

            if user:
                st.session_state.user=username
                st.success("Login successful")
                st.rerun()

            else:
                st.error("Invalid login")


    if menu=="Register":

        new_user=st.text_input("Create Username")
        new_pass=st.text_input("Create Password",type="password")

        if st.button("Register"):

            register_user(new_user,new_pass)
            st.success("User created successfully")


# ---------------- MAIN APP ----------------

else:

    st.sidebar.title("🏗 Construction AI")

    page=st.sidebar.radio(
        "Navigation",
        ["Dashboard","Create Project","Project History","Logout"]
    )

    st.sidebar.write("Logged in as:",st.session_state.user)


# ---------------- DASHBOARD ----------------

    if page=="Dashboard":

        st.title("📊 Construction Dashboard")

        conn=sqlite3.connect(DB)
        c=conn.cursor()

        c.execute(
            "SELECT COUNT(*) FROM projects WHERE username=?",
            (st.session_state.user,)
        )

        total=c.fetchone()[0]
        conn.close()

        col1,col2,col3=st.columns(3)

        with col1:
            st.markdown(f"""
            <div class="card">
            <h3>Total Projects</h3>
            <h1>{total}</h1>
            </div>
            """,unsafe_allow_html=True)

        with col2:
            st.markdown("""
            <div class="card">
            <h3>AI Planning</h3>
            <h1>Enabled</h1>
            </div>
            """,unsafe_allow_html=True)

        with col3:
            st.markdown("""
            <div class="card">
            <h3>System Status</h3>
            <h1>Active</h1>
            </div>
            """,unsafe_allow_html=True)


        st.subheader("🏗 Construction Gallery")

        col1,col2=st.columns(2)

        with col1:
            st.image("images/bg1.jpg")

        with col2:
            st.image("images/bg2.jpg")

        col3,col4=st.columns(2)

        with col3:
            st.image("images/bg3.jpg")

        with col4:
            st.image("images/bg4.jpg")


# ---------------- CREATE PROJECT ----------------

    if page=="Create Project":

        st.title("🏢 Create Construction Project")

        area=st.number_input("Area (sq yards)",min_value=1)
        floors=st.number_input("Number of Floors",min_value=1)

        if st.button("Generate Project Plan"):

            workers,days,cost=calculate(area,floors)

            description=generate_description(area,floors)

            pid=str(uuid.uuid4())

            conn=sqlite3.connect(DB)
            c=conn.cursor()

            c.execute(
                "INSERT INTO projects VALUES (?,?,?,?,?,?,?)",
                (
                    pid,
                    st.session_state.user,
                    area,
                    floors,
                    workers,
                    days,
                    cost
                )
            )

            conn.commit()
            conn.close()

            st.success("Project Generated")

            st.markdown(f"""
            <div class="card">
            <h3>Project Details</h3>
            <p>Workers Required: {workers}</p>
            <p>Estimated Days: {days}</p>
            <p>Total Cost: ₹{cost}</p>
            </div>
            """,unsafe_allow_html=True)

            st.subheader("AI Building Design")

            st.write(description)


# ---------------- PROJECT HISTORY ----------------

    if page=="Project History":

        st.title("📂 Project History")

        conn=sqlite3.connect(DB)
        c=conn.cursor()

        c.execute(
            "SELECT * FROM projects WHERE username=?",
            (st.session_state.user,)
        )

        data=c.fetchall()

        conn.close()

        for p in data:

            st.markdown(f"""
            <div class="card">
            <p><b>Project ID:</b> {p[0]}</p>
            <p><b>Area:</b> {p[2]}</p>
            <p><b>Floors:</b> {p[3]}</p>
            <p><b>Workers:</b> {p[4]}</p>
            <p><b>Days:</b> {p[5]}</p>
            <p><b>Cost:</b> ₹{p[6]}</p>
            </div>
            """,unsafe_allow_html=True)


# ---------------- LOGOUT ----------------

    if page=="Logout":

        st.session_state.user=None
        st.rerun()