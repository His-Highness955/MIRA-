import streamlit as st
import datetime

# =====================================================================
# 3.3 SYSTEM ARCHITECTURE
# Client-Server Architecture:
# - Client Side (Frontend): Streamlit web application interface
# - Server Side (Backend): Handled by Streamlit's Python processing
# - Database: Session State used to simulate data storage
# =====================================================================

st.set_page_config(
    page_title="A mobile medicine remote application | BOUESTI CIS GROUP 8",
    page_icon="👩‍⚕️",
    layout="centered",
    initial_sidebar_state="collapsed"
)


if 'users_table' not in st.session_state:
    # Users Table (User ID, Name, Password, Role) + additional profile data
    st.session_state.users_table = {
        "D001": {"pwd": "123", "role": "Doctor", "name": "Dr. Smith", "age": "45", "condition": "N/A"},
        "P001": {"pwd": "123", "role": "Patient", "name": "John Doe", "age": "30", "condition": "Diabetes"}
    }
if 'medication_table' not in st.session_state:
    # Medication Table (Drug name, dosage, schedule)
    st.session_state.medication_table = []
if 'health_records_table' not in st.session_state:
    # Health Records Table (Vitals, readings, date)
    st.session_state.health_records_table = []
if 'consultation_table' not in st.session_state:
    # Consultation Table (Messages, prescriptions)
    st.session_state.consultation_table = []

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
        # 3.5.1 Input Design: Patient details (name, age, condition)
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
                    st.session_state.users_table[new_id] = {
                        "pwd": pwd_in, "role": role_in, "name": name_in, 
                        "age": age_in, "condition": cond_in
                    }
                    st.success("Account created successfully!")
                    navigate_to('login')
                else:
                    st.warning("Please fill in all required fields.")
        with col2:
            if st.button("Cancel", use_container_width=True):
                navigate_to('login')

# =====================================================================
# DASHBOARDS & LEVEL 1 DFD INTEGRATION
# =====================================================================
def patient_dashboard():
    # 3.5.2 Output Design: Alerts and notifications
    # Level 1 DFD: Notification System
    my_meds = [m for m in st.session_state.medication_table if m["p_id"] == st.session_state.current_user]
    if my_meds:
        st.warning("🔔 **Health Alert:** You have pending medication to take today.")

    st.title("Patient Dashboard")
    st.write(f"Welcome back, **{st.session_state.users_table[st.session_state.current_user]['name']}**")
    st.markdown("---")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        # Level 1 DFD: Health Monitoring Module
        if st.button("🩺\n\nLog Vitals", use_container_width=True): navigate_to('vitals_screen')
    with col2:
        # Level 1 DFD: Medication Management
        if st.button("💊\n\nMedications", use_container_width=True): navigate_to('reminder_screen')
    with col3:
        # Level 1 DFD: Consultation Module
        if st.button("💬\n\nConsultation", use_container_width=True): navigate_to('chat_screen')
    
    st.markdown("---")
    if st.button("Log Out", type="secondary"): logout()

def doctor_dashboard():
    st.title("Clinical Portal")
    st.write(f"Welcome, **{st.session_state.users_table[st.session_state.current_user]['name']}**")
    st.markdown("---")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        # 3.5.1 Input Design: Doctor prescriptions
        if st.button("✍️\n\nPrescribe", use_container_width=True): navigate_to('rx_screen')
    with col2:
        # 3.5.2 Output Design: Health reports
        if st.button("📊\n\nPatient Vitals", use_container_width=True): navigate_to('doc_vitals_screen')
    with col3:
        if st.button("💬\n\nConsultations", use_container_width=True): navigate_to('chat_screen')
    
    st.markdown("---")
    if st.button("Log Out", type="secondary"): logout()

# =====================================================================
# LEVEL 1 DFD: Health Monitoring Module
# =====================================================================
def vitals_screen():
    st.title("Log Daily Vitals")
    with st.container(border=True):
        # 3.5.1 Input Design: Health readings (blood pressure, sugar level)
        bp = st.text_input("Blood Pressure (e.g. 120/80)")
        sugar = st.text_input("Blood Sugar (mg/dL)")
        temp = st.text_input("Temperature (°C)")
        weight = st.text_input("Weight (kg)")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Submit Record", type="primary", use_container_width=True):
                st.session_state.health_records_table.append({
                    "uid": st.session_state.current_user, "bp": bp, "sugar": sugar,
                    "temp": temp, "weight": weight,
                    "date": datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
                })
                st.success("Vitals saved successfully!")
                navigate_to('patient_dash')
        with col2:
            if st.button("Back", use_container_width=True): navigate_to('patient_dash')

def doctor_vitals_screen():
    # 3.5.2 Output Design: Health reports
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
        # 3.5.1 Input Design: Doctor prescriptions & Medication schedule
        p_id = st.text_input("Patient ID (e.g. P001)")
        drug = st.text_input("Drug Name")
        dose = st.text_input("Dosage Instructions")
        sched = st.text_input("Time Schedule (e.g. Morning, Night)")
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("Send Prescription", type="primary", use_container_width=True):
                if p_id and drug:
                    st.session_state.medication_table.append({
                        "p_id": p_id, "drug": drug, "dose": dose, "sched": sched
                    })
                    st.success(f"Prescription sent to {p_id}!")
                    navigate_to('doctor_dash')
                else:
                    st.error("Patient ID and Drug Name are required.")
        with col2:
            if st.button("Cancel", use_container_width=True): navigate_to('doctor_dash')

def reminder_screen():
    # 3.5.2 Output Design: Medication reminders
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
        st.session_state.consultation_table.append({
            "uid": st.session_state.current_user,
            "role": st.session_state.user_role,
            "name": sender_name,
            "text": prompt
        })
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