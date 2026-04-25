import streamlit as st
import datetime
import sqlite3

# =====================================================================
# DATABASE SETUP (Added for Persistence)
# =====================================================================
def init_db():
    conn = sqlite3.connect('medical_system.db')
    c = conn.cursor()
    # Create Users Table
    c.execute('''CREATE TABLE IF NOT EXISTS users 
                 (uid TEXT PRIMARY KEY, pwd TEXT, role TEXT, name TEXT, age TEXT, condition TEXT)''')
    # Create Medication Table
    c.execute('''CREATE TABLE IF NOT EXISTS meds 
                 (p_id TEXT, drug TEXT, dose TEXT, sched TEXT)''')
    # Create Health Records Table
    c.execute('''CREATE TABLE IF NOT EXISTS records 
                 (uid TEXT, bp TEXT, sugar TEXT, temp TEXT, weight TEXT, date TEXT)''')
    # Create Consultation Table
    c.execute('''CREATE TABLE IF NOT EXISTS chats 
                 (uid TEXT, role TEXT, name TEXT, text TEXT)''')
    
    # Add default users if table is empty
    c.execute("SELECT COUNT(*) FROM users")
    if c.fetchone()[0] == 0:
        c.execute("INSERT INTO users VALUES ('D001', '123', 'Doctor', 'Dr. Smith', '45', 'N/A')")
        c.execute("INSERT INTO users VALUES ('P001', '123', 'Patient', 'John Doe', '30', 'Diabetes')")
    
    conn.commit()
    conn.close()

# Helper function to load data into session state
def load_data_from_db():
    conn = sqlite3.connect('medical_system.db')
    c = conn.cursor()
    
    # Load Users
    c.execute("SELECT * FROM users")
    st.session_state.users_table = {row[0]: {"pwd": row[1], "role": row[2], "name": row[3], "age": row[4], "condition": row[5]} for row in c.fetchall()}
    
    # Load Meds
    c.execute("SELECT * FROM meds")
    st.session_state.medication_table = [{"p_id": row[0], "drug": row[1], "dose": row[2], "sched": row[3]} for row in c.fetchall()]
    
    # Load Records
    c.execute("SELECT * FROM records")
    st.session_state.health_records_table = [{"uid": row[0], "bp": row[1], "sugar": row[2], "temp": row[3], "weight": row[4], "date": row[5]} for row in c.fetchall()]
    
    # Load Chats
    c.execute("SELECT * FROM chats")
    st.session_state.consultation_table = [{"uid": row[0], "role": row[1], "name": row[2], "text": row[3]} for row in c.fetchall()]
    
    conn.close()

# Initialize DB and Load Data
init_db()
if 'users_table' not in st.session_state:
    load_data_from_db()

# =====================================================================
# 3.3 SYSTEM ARCHITECTURE
# Client-Server Architecture:
# - Client Side (Frontend): Streamlit web application interface
# - Server Side (Backend): Handled by Streamlit's Python processing
# - Database: SQLite (medical_system.db)
# =====================================================================

st.set_page_config(
    page_title="A mobile medicine remote application | BOUESTI CIS GROUP 8",
    page_icon="👩‍⚕️",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# --- APP ROUTING STATE ---
if 'current_user' not in st.session_state: st.session_state.current_user = None
if 'user_role' not in st.session_state: st.session_state.user_role = None
if 'page' not in st.session_state: st.session_state.page = 'login'

def navigate_to(page_name):
    st.session_state.page = page_name
    st.rerun()

def logout():
    st.session_state.current_user = None
    st.session_state.user_role = None
    navigate_to('login')

# =====================================================================
# LEVEL 1 DFD: User Registration/Login
# =====================================================================
def login_screen():
    st.title("👩‍⚕️ A mobile medicine remote application")
    st.markdown("**Remote Health Monitoring System**")
    st.markdown("---")
    
    with st.container(border=True):
        st.subheader("Login")
        uid = st.text_input("User ID (e.g. P001 or D001)")
        pwd = st.text_input("Password", type="password")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Sign In", use_container_width=True, type="primary"):
                if uid in st.session_state.users_table and st.session_state.users_table[uid]["pwd"] == pwd:
                    st.session_state.current_user = uid
                    st.session_state.user_role = st.session_state.users_table[uid]["role"]
                    if st.session_state.user_role == "Doctor":
                        navigate_to('doctor_dash')
                    else:
                        navigate_to('patient_dash')
                else:
                    st.error("❌ Invalid ID or Password")
        with col2:
            if st.button("Create New Account", use_container_width=True):
                navigate_to('register')
                

def register_screen():
    st.title("Account Registration")
    with st.container(border=True):
        new_id = st.text_input("Create User ID (e.g. P002 or D001)")
        name_in = st.text_input("Full Name")
        age_in = st.text_input("Age")
        cond_in = st.text_input("Medical Condition (or N/A)")
        role_in = st.selectbox("Role", ["Patient", "Doctor"])
        pwd_in = st.text_input("Create Password", type="password")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Register", type="primary", use_container_width=True):
                if new_id and name_in and pwd_in:
                    # Save to Session State
                    st.session_state.users_table[new_id] = {
                        "pwd": pwd_in, "role": role_in, "name": name_in, 
                        "age": age_in, "condition": cond_in
                    }
                    # Save to Database
                    conn = sqlite3.connect('medical_system.db')
                    c = conn.cursor()
                    c.execute("INSERT OR REPLACE INTO users VALUES (?, ?, ?, ?, ?, ?)", 
                              (new_id, pwd_in, role_in, name_in, age_in, cond_in))
                    conn.commit()
                    conn.close()
                    
                    st.success("Account created successfully!")
                    navigate_to('login')
                else:
                    st.warning("Please fill in all required fields.")
        with col2:
            if st.button("Cancel", use_container_width=True):
                navigate_to('login')

# =====================================================================
# DASHBOARDS
# =====================================================================
def patient_dashboard():
    my_meds = [m for m in st.session_state.medication_table if m["p_id"] == st.session_state.current_user]
    if my_meds:
        st.warning("🔔 **Health Alert:** You have pending medication to take today.")

    st.title("Patient Dashboard")
    st.write(f"Welcome back, **{st.session_state.users_table[st.session_state.current_user]['name']}**")
    st.markdown("---")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("🩺\n\nLog Vitals", use_container_width=True): navigate_to('vitals_screen')
    with col2:
        if st.button("💊\n\nMedications", use_container_width=True): navigate_to('reminder_screen')
    with col3:
        if st.button("💬\n\nConsultation", use_container_width=True): navigate_to('chat_screen')
    
    st.markdown("---")
    if st.button("Log Out", type="secondary"): logout()

def doctor_dashboard():
    st.title("Clinical Portal")
    st.write(f"Welcome, **{st.session_state.users_table[st.session_state.current_user]['name']}**")
    st.markdown("---")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("✍️\n\nPrescribe", use_container_width=True): navigate_to('rx_screen')
    with col2:
        if st.button("📊\n\nPatient Vitals", use_container_width=True): navigate_to('doc_vitals_screen')
    with col3:
        if st.button("💬\n\nConsultations", use_container_width=True): navigate_to('chat_screen')
    
    st.markdown("---")
    if st.button("Log Out", type="secondary"): logout()

# =====================================================================
# Health Monitoring
# =====================================================================
def vitals_screen():
    st.title("Log Daily Vitals")
    with st.container(border=True):
        bp = st.text_input("Blood Pressure (e.g. 120/80)")
        sugar = st.text_input("Blood Sugar (mg/dL)")
        temp = st.text_input("Temperature (°C)")
        weight = st.text_input("Weight (kg)")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Submit Record", type="primary", use_container_width=True):
                date_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
                # Save to State
                st.session_state.health_records_table.append({
                    "uid": st.session_state.current_user, "bp": bp, "sugar": sugar,
                    "temp": temp, "weight": weight, "date": date_str
                })
                # Save to DB
                conn = sqlite3.connect('medical_system.db')
                c = conn.cursor()
                c.execute("INSERT INTO records VALUES (?, ?, ?, ?, ?, ?)", 
                          (st.session_state.current_user, bp, sugar, temp, weight, date_str))
                conn.commit()
                conn.close()
                
                st.success("Vitals saved successfully!")
                navigate_to('patient_dash')
        with col2:
            if st.button("Back", use_container_width=True): navigate_to('patient_dash')

def doctor_vitals_screen():
    st.title("Patient Health Reports")
    if not st.session_state.health_records_table:
        st.info("No health records submitted yet.")
    else:
        for rec in reversed(st.session_state.health_records_table):
            with st.container(border=True):
                st.markdown(f"**Patient ID:** {rec['uid']} | 🕒 {rec['date']}")
                st.markdown(f"🩸 **BP:** {rec['bp']} | 🍬 **Sugar:** {rec['sugar']} mg/dL")
                st.markdown(f"🌡️ **Temp:** {rec['temp']} °C | ⚖️ **Weight:** {rec['weight']} kg")
    
    if st.button("Back to Dashboard"): navigate_to('doctor_dash')

# =====================================================================
# Medication Management
# =====================================================================
def prescription_screen():
    st.title("Issue Prescription")
    with st.container(border=True):
        p_id = st.text_input("Patient ID (e.g. P001)")
        drug = st.text_input("Drug Name")
        dose = st.text_input("Dosage Instructions")
        sched = st.text_input("Time Schedule (e.g. Morning, Night)")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Send Prescription", type="primary", use_container_width=True):
                if p_id and drug:
                    # Save to State
                    st.session_state.medication_table.append({
                        "p_id": p_id, "drug": drug, "dose": dose, "sched": sched
                    })
                    # Save to DB
                    conn = sqlite3.connect('medical_system.db')
                    c = conn.cursor()
                    c.execute("INSERT INTO meds VALUES (?, ?, ?, ?)", (p_id, drug, dose, sched))
                    conn.commit()
                    conn.close()
                    
                    st.success(f"Prescription sent to {p_id}!")
                    navigate_to('doctor_dash')
                else:
                    st.error("Patient ID and Drug Name are required.")
        with col2:
            if st.button("Cancel", use_container_width=True): navigate_to('doctor_dash')

def reminder_screen():
    st.title("My Medications")
    my_meds = [m for m in st.session_state.medication_table if m["p_id"] == st.session_state.current_user]
    if not my_meds:
        st.info("You have no active prescriptions.")
    else:
        for med in my_meds:
            with st.container(border=True):
                st.subheader(f"💊 {med['drug']}")
                st.write(f"**Dosage:** {med['dose']}")
                st.write(f"**Schedule:** {med['sched']}")
                
    if st.button("Back to Dashboard"): navigate_to('patient_dash')

# =====================================================================
# Consultation Module
# =====================================================================
def chat_screen():
    st.title("💬 Telemedicine Consultation")
    with st.container(height=400, border=True):
        if not st.session_state.consultation_table:
            st.info("Start a consultation below.")
        for msg in st.session_state.consultation_table[-20:]:
            avatar = "🩺" if msg["role"] == "Doctor" else "👤"
            with st.chat_message(name="ai" if msg["role"] == "Doctor" else "human", avatar=avatar):
                st.markdown(f"**{msg['name']}:** {msg['text']}")

    prompt = st.chat_input("Type a message...")
    if prompt:
        sender_name = st.session_state.users_table[st.session_state.current_user]['name']
        # Save to State
        st.session_state.consultation_table.append({
            "uid": st.session_state.current_user, "role": st.session_state.user_role,
            "name": sender_name, "text": prompt
        })
        # Save to DB
        conn = sqlite3.connect('medical_system.db')
        c = conn.cursor()
        c.execute("INSERT INTO chats VALUES (?, ?, ?, ?)", 
                  (st.session_state.current_user, st.session_state.user_role, sender_name, prompt))
        conn.commit()
        conn.close()
        st.rerun()

    st.markdown("---")
    dash_target = 'doctor_dash' if st.session_state.user_role == "Doctor" else 'patient_dash'
    if st.button("Exit Chat", type="primary"): navigate_to(dash_target)

# --- PAGE ROUTING LOGIC ---
if st.session_state.page == 'login': login_screen()
elif st.session_state.page == 'register': register_screen()
elif st.session_state.page == 'patient_dash': patient_dashboard()
elif st.session_state.page == 'doctor_dash': doctor_dashboard()
elif st.session_state.page == 'vitals_screen': vitals_screen()
elif st.session_state.page == 'doc_vitals_screen': doctor_vitals_screen()
elif st.session_state.page == 'rx_screen': prescription_screen()
elif st.session_state.page == 'reminder_screen': reminder_screen()
elif st.session_state.page == 'chat_screen': chat_screen()
