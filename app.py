# ------------------- Imports -------------------
import streamlit as st
import pandas as pd
import pickle
import numpy as np
import sqlite3
from streamlit_option_menu import option_menu
# ------------------- Page config -------------------
st.set_page_config(
    page_title="Smart Healthcare",
    page_icon="🩺",
    layout="wide"
)
# ------------------- Global styles -------------------
def inject_global_css():
    st.markdown("""
    <style>
    body, .stApp {
        background: linear-gradient(135deg, #E3F2FD, #E1F5FE);
        color: #0D47A1;
        font-family: 'Segoe UI', sans-serif;}
    .card {
        background: #ffffff;
        border-radius: 12px;
        padding: 15px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
        text-align: center;
        margin-bottom: 20px; }
    .doctor-name {
        font-weight: bold;
        color: #1565C0;
        margin-top: 8px; }
    .doctor-info {
        font-size: 13px;
        color: #424242; }
    .btn-primary .stButton>button {
        background: linear-gradient(135deg, #42A5F5, #29B6F6);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 8px 16px;
        font-weight: bold; }
    </style>
    """, unsafe_allow_html=True)
# ------------------- Database Connection -------------------
def get_db_connection():
    conn = sqlite3.connect("healthcare.db")
    conn.row_factory = sqlite3.Row
    return conn
# ------------------- Initialize Database -------------------
def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Patient table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Patient (
        id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT,password TEXT)""")
    # Doctor table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Doctor (
        id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT,password TEXT)""")
    # Appointment table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Appointment (
        id INTEGER PRIMARY KEY AUTOINCREMENT,date TEXT,time TEXT,
        patient_id INTEGER,doctor_id INTEGER,
        FOREIGN KEY(patient_id) REFERENCES Patient(id),
        FOREIGN KEY(doctor_id) REFERENCES Doctor(id)
    )
    """)
    # Prediction table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Prediction (
        id INTEGER PRIMARY KEY AUTOINCREMENT,disease TEXT,result TEXT,
        timestamp TEXT,patient_id INTEGER,doctor_id INTEGER,
        FOREIGN KEY(patient_id) REFERENCES Patient(id),
        FOREIGN KEY(doctor_id) REFERENCES Doctor(id))""")
    # Admin table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS Admin (
        id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT,password TEXT)""")
    conn.commit()
    conn.close()
# Call init_db at startup
init_db()
# ------------------- Load ML models -------------------
def load_models():
    models = {}
    try:
        models["heart"] = pickle.load(open("trained_models/heart_disease_model.pkl", "rb"))
    except:
        pass
    try:
        models["diabetes"] = pickle.load(open("trained_models/diabetes_disease_model.pkl", "rb"))
        models["diabetes_scaler"] = pickle.load(open("trained_models/diabetes_scalar.pkl", "rb"))
    except:
        pass
    try:
        models["parkinsons"] = pickle.load(open("trained_models/parkinsons_disease_model.pkl", "rb"))
        models["parkinsons_scaler"] = pickle.load(open("trained_models/parkinsons_scaler.pkl", "rb"))
    except:
        pass
    return models
# Load models globally
MODELS = load_models()
# ------------------- Authentication (SQLite) -------------------
def authenticate(user_type, username, password):
    conn = get_db_connection()
    cursor = conn.cursor()

    if user_type == "Patient":
        cursor.execute("SELECT * FROM Patient WHERE name=? AND password=?", (username, password))
    elif user_type == "Doctor":
        cursor.execute("SELECT * FROM Doctor WHERE name=? AND password=?", (username, password))
    else:  # Admin
        cursor.execute("SELECT * FROM Admin WHERE name=? AND password=?", (username, password))

    user = cursor.fetchone()
    conn.close()
    return user is not None
# ------------------- Signup -------------------
def signup(user_type, username, password, confirm_password):
    if password != confirm_password:
        st.error("❌ Passwords do not match.")
        return False
    conn = get_db_connection()
    cursor = conn.cursor()
    if user_type == "Patient":
        cursor.execute("SELECT * FROM Patient WHERE name=?", (username,))
        existing = cursor.fetchone()
        if existing:
            st.error("⚠️ Patient already exists. Please login.")
            conn.close()
            return False
        cursor.execute("INSERT INTO Patient (name, password) VALUES (?, ?)", (username, password))
    elif user_type == "Doctor":
        cursor.execute("SELECT * FROM Doctor WHERE name=?", (username,))
        existing = cursor.fetchone()
        if existing:
            st.error("⚠️ Doctor already exists. Please login.")
            conn.close()
            return False
        cursor.execute("INSERT INTO Doctor (name, password) VALUES (?, ?)", (username, password))
    else:  # Admin
        cursor.execute("SELECT * FROM Admin WHERE name=?", (username,))
        existing = cursor.fetchone()
        if existing:
            st.error("⚠️ Admin already exists. Please login.")
            conn.close()
            return False
        cursor.execute("INSERT INTO Admin (name, password) VALUES (?, ?)", (username, password))
    conn.commit()
    conn.close()
    st.success("✅ Signup successful! Please login now.")
    return True
# ------------------- Session state -------------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.user_type = None
    st.session_state.username = None
def logout():
    # Clear session state and rerun immediately
    st.session_state.clear()
    st.rerun()
# ------------------- Login Page -------------------
def login_page():
    st.title("🔑 Smart Healthcare Login / Signup")
    # Choose login type
    user_type = st.radio("Login as:", ["Patient", "Doctor", "Admin"], horizontal=True)
    option = st.radio("Choose Action:", ["Login", "Signup"], horizontal=True)
    username = st.text_input(f"{user_type} Name")
    password = st.text_input("Password", type="password")
    if option == "Login":
        if st.button("Login"):
            if authenticate(user_type, username, password):
                st.session_state.logged_in = True
                st.session_state.user_type = user_type
                st.session_state.username = username
                st.rerun()   # 🚀 Immediately rerun so router loads correct page
            else:
                st.error("❌ Invalid credentials.")
    else:  # Signup
        confirm_password = st.text_input("Re-enter Password", type="password")
        if st.button("Signup"):
            if signup(user_type, username, password, confirm_password):
                # After signup, redirect immediately to correct page
                st.session_state.logged_in = True
                st.session_state.user_type = user_type
                st.session_state.username = username
                st.rerun()
# ------------------- Patient Page -------------------
def patient_page():
    st.title("👩‍⚕️ Patient Dashboard")

    # Tabs for Appointments and Predictions
    tab = option_menu(
        "Patient Options",
        ["📝 Appointments", "🔬 Disease Prediction"],
        icons=["calendar", "activity"],
        orientation="horizontal"
    )
    # ---------------- Appointment Section ----------------
    if tab == "📝 Appointments":
        st.header("📝 Book an Appointment")

        with st.form("appointment_form"):
            name = st.text_input("Full Name")
            age = st.number_input("Age", min_value=1, max_value=120)
            gender = st.selectbox("Gender", ["Male", "Female", "Other"])
            contact = st.text_input("Contact Number")
            email = st.text_input("Email")
            address = st.text_area("Address")
            symptoms = st.text_area("Describe your symptoms")
            # ---------------- Upload Previous Reports ----------------
            st.subheader("📂 Upload Previous Reports")
            report_file = st.file_uploader("Upload one report (PDF/Image)", type=["pdf", "png", "jpg", "jpeg"])
            # ---------------- Doctor Selection ----------------
            st.subheader("👨‍⚕️ Choose Doctor")
            doctors = [
                {"img": "image7.png", "name": "Dr. Arjun Kumar", "info": "Cardiologist | 10+ years"},
                {"img": "image3.png", "name": "Dr. Priya Sharma", "info": "Neurologist | 8+ years"},
                {"img": "image5.png", "name": "Dr. Ramesh Rao", "info": "ENT Specialist | 12+ years"},
                {"img": "image6.png", "name": "Dr. Sneha Patel", "info": "Orthopedic | 9+ years"},
                {"img": "image4.png", "name": "Dr. Vivek Menon", "info": "Dermatologist | 7+ years"},
                {"img": "image2.png", "name": "Dr. Kavita Iyer", "info": "General Physician | 15+ years"},
            ]
            # Display doctors in 2 rows with images and details
            for i in range(0, len(doctors), 3):
                cols = st.columns(3)
                for j, col in enumerate(cols):
                    if i+j < len(doctors):
                        doc = doctors[i+j]
                        with col:
                            st.markdown("<div class='card'>", unsafe_allow_html=True)
                            try:
                                st.image(doc["img"], width=160)
                            except:
                                st.write("📷 Photo not available")
                            st.markdown(f"<div class='doctor-name'>{doc['name']}</div>", unsafe_allow_html=True)
                            st.markdown(f"<div class='doctor-info'>{doc['info']}</div>", unsafe_allow_html=True)
                            st.markdown("</div>", unsafe_allow_html=True)
            # Radio button list after images
            doctor_choice = st.radio("Select Doctor", [doc["name"] for doc in doctors])
            appointment_date = st.date_input("Select Date")
            appointment_time = st.selectbox("Select Time Slot", ["10:00 AM", "2:00 PM", "6:00 PM"])
            submitted = st.form_submit_button("Book Appointment")
            if submitted and doctor_choice:
                conn = get_db_connection()
                cursor = conn.cursor()
                # Insert patient if not already exists
                cursor.execute("SELECT id FROM Patient WHERE name=?", (name,))
                patient = cursor.fetchone()
                if patient:
                    patient_id = patient["id"]
                else:
                    cursor.execute(
                        "INSERT INTO Patient (name, password) VALUES (?, ?)",
                        (name, "patient123") )
                    patient_id = cursor.lastrowid
                # Insert doctor if not already exists
                cursor.execute("SELECT id FROM Doctor WHERE name=?", (doctor_choice,))
                doctor = cursor.fetchone()
                if doctor:
                    doctor_id = doctor["id"]
                else:
                    cursor.execute(
                        "INSERT INTO Doctor (name, password) VALUES (?, ?)",
                        (doctor_choice, "doctor123"))
                    doctor_id = cursor.lastrowid
                # Save appointment
                cursor.execute(
                    "INSERT INTO Appointment (date, time, patient_id, doctor_id) VALUES (?, ?, ?, ?)",
                    (str(appointment_date), appointment_time, patient_id, doctor_id))
                appointment_id = cursor.lastrowid
                # Save uploaded report if provided
                if report_file is not None:
                    cursor.execute(
                        "INSERT INTO Prediction (disease, result, timestamp, patient_id, doctor_id) VALUES (?, ?, datetime('now'), ?, ?)",
                        ("Uploaded Report", report_file.name, patient_id, doctor_id) )
                conn.commit()
                conn.close()
                st.success(f"✅ Appointment booked with {doctor_choice} on {appointment_date} at {appointment_time}")
        if st.button("Logout"):
            logout()
            # ---------------- Prediction Section ----------------
    elif tab == "🔬 Disease Prediction":
        st.header("🔬 Disease Prediction Models")

        selected = option_menu(
            'Prediction Tools',
            ['❤️ Heart', '🩸 Diabetes', '🧠 Parkinson’s'],
            icons=['heart', 'droplet', 'person'],
            default_index=0,
            orientation="horizontal"
        )
        # ---------------- Heart Prediction ----------------
        if selected == "❤️ Heart":
            st.subheader("❤️ Heart Disease Prediction")
            col1, col2 = st.columns(2)
            with col1:
                age = st.number_input("Age", min_value=1, max_value=120, step=1)
                gender = st.selectbox("Gender [Male=1, Female=0]", [0, 1])
                cp = st.selectbox("Chest Pain Type", [0, 1, 2, 3])
                trestbps = st.number_input("Resting Blood Pressure", min_value=80, max_value=200, step=1)
                chol = st.number_input("Serum Cholesterol", min_value=100, max_value=600, step=1)
                fbs = st.selectbox("Fasting Blood Sugar > 120 mg/dl (0/1)", [0, 1])
            with col2:
                restecg = st.selectbox("Resting ECG Results", [0, 1, 2])
                thalach = st.number_input("Max Heart Rate Achieved", min_value=60, max_value=220, step=1)
                exang = st.selectbox("Exercise Induced Angina (0/1)", [0, 1])
                oldpeak = st.number_input("ST Depression (Oldpeak)", min_value=0.0, max_value=10.0, step=0.1)
                slope = st.selectbox("Slope of Peak Exercise ST Segment", [0, 1, 2])
                ca = st.selectbox("Number of Major Vessels (0-3)", [0, 1, 2, 3])
                thal = st.selectbox("Thal (0=Normal, 1=Fixed, 2=Reversible, 3=Other)", [0, 1, 2, 3])
            if st.button("📊 Get Heart Result"):
                prediction = MODELS["heart"].predict([[age, gender, cp, trestbps, chol,
                                                       fbs, restecg, thalach, exang,
                                                       oldpeak, slope, ca, thal]])
                if prediction[0] == 1:
                    st.error("🚨 Heart Disease Detected")
                else:
                    st.success("🟢 No Heart Disease")
        # ---------------- Diabetes Prediction ----------------
        elif selected == "🩸 Diabetes":
            st.subheader("🩸 Diabetes Prediction")
            col1, col2 = st.columns(2)
            with col1:
                Pregnancies = st.number_input("Number of Pregnancies", min_value=0, max_value=20, step=1)
                Glucose = st.number_input("Glucose Level", min_value=0, max_value=300, step=1)
                BloodPressure = st.number_input("Blood Pressure Level", min_value=0, max_value=200, step=1)
                SkinThickness = st.number_input("Skin Thickness Level", min_value=0, max_value=100, step=1)
            with col2:
                Insulin = st.number_input("Insulin Level", min_value=0, max_value=900, step=1)
                BMI = st.number_input("Body Mass Index", min_value=0.0, max_value=70.0, step=0.1)
                DiabetesPedigree = st.number_input("Diabetes Pedigree Function", min_value=0.0, max_value=3.0, step=0.01)
                Age = st.number_input("Age", min_value=1, max_value=120, step=1)
            if st.button("📊 Get Diabetes Result"):
                input_data = np.array([[Pregnancies, Glucose, BloodPressure,
                                        SkinThickness, Insulin, BMI,
                                        DiabetesPedigree, Age]], dtype=float)
                scaled = MODELS["diabetes_scaler"].transform(input_data)
                prediction = MODELS["diabetes"].predict(scaled)
                if prediction[0] == 1:
                    st.error("🚨 Diabetes Detected")
                else:
                    st.success("🟢 No Diabetes")
        # ---------------- Parkinson’s Prediction ----------------
        elif selected == "🧠 Parkinson’s":
            st.subheader("🧠 Parkinson’s Disease Prediction")
            col1, col2 = st.columns(2)
            with col1:
                MDVP_Fo_Hz = st.number_input("MDVP:Fo(Hz)", min_value=0.0, max_value=300.0, step=0.1)
                MDVP_Fhi_Hz = st.number_input("MDVP:Fhi(Hz)", min_value=0.0, max_value=400.0, step=0.1)
                MDVP_Flo_Hz = st.number_input("MDVP:Flo(Hz)", min_value=0.0, max_value=300.0, step=0.1)
                MDVP_Jitter = st.number_input("MDVP:Jitter(%)", min_value=0.0, max_value=1.0, step=0.001)
                MDVP_Jitter_Abs = st.number_input("MDVP:Jitter(Abs)", min_value=0.0, max_value=1.0, step=0.0001)
                MDVP_RAP = st.number_input("MDVP:RAP", min_value=0.0, max_value=1.0, step=0.001)
                MDVP_PPQ = st.number_input("MDVP:PPQ", min_value=0.0, max_value=1.0, step=0.001)
                Jitter_DDP = st.number_input("Jitter:DDP", min_value=0.0, max_value=1.0, step=0.001)
                MDVP_Shimmer = st.number_input("MDVP:Shimmer", min_value=0.0, max_value=1.0, step=0.001)
                MDVP_Shimmer_dB = st.number_input("MDVP:Shimmer(dB)", min_value=0.0, max_value=10.0, step=0.01)
            with col2:
                Shimmer_APQ3 = st.number_input("Shimmer:APQ3", min_value=0.0, max_value=1.0, step=0.001)
                Shimmer_APQ5 = st.number_input("Shimmer:APQ5", min_value=0.0, max_value=1.0, step=0.001)
                MDVP_APQ = st.number_input("MDVP:APQ", min_value=0.0, max_value=1.0, step=0.001)
                Shimmer_DDA = st.number_input("Shimmer:DDA", min_value=0.0, max_value=1.0, step=0.001)
                NHR = st.number_input("NHR", min_value=0.0, max_value=1.0, step=0.001)
                HNR = st.number_input("HNR", min_value=0.0, max_value=50.0, step=0.1)
                RPDE = st.number_input("RPDE", min_value=0.0, max_value=1.0, step=0.001)
                DFA = st.number_input("DFA", min_value=0.0, max_value=1.0, step=0.001)
                spread1 = st.number_input("spread1", min_value=-10.0, max_value=10.0, step=0.01)
                spread2 = st.number_input("spread2", min_value=-10.0, max_value=10.0, step=0.01)
                D2 = st.number_input("D2", min_value=0.0, max_value=10.0, step=0.01)
                PPE = st.number_input("PPE", min_value=0.0, max_value=1.0, step=0.001)
            if st.button("📊 Get Parkinson’s Result"):
                input_data = np.array([[MDVP_Fo_Hz, MDVP_Fhi_Hz, MDVP_Flo_Hz,
                                        MDVP_Jitter, MDVP_Jitter_Abs, MDVP_RAP,
                                        MDVP_PPQ, Jitter_DDP, MDVP_Shimmer,
                                        MDVP_Shimmer_dB, Shimmer_APQ3, Shimmer_APQ5,
                                        MDVP_APQ, Shimmer_DDA, NHR, HNR,
                                        RPDE, DFA, spread1, spread2,
                                        D2, PPE]], dtype=float)
                scaled = MODELS["parkinsons_scaler"].transform(input_data)
                prediction = MODELS["parkinsons"].predict(scaled)
                if prediction[0] == 1:
                    st.error("🚨 Parkinson’s Disease Detected")
                else:
                    st.success("🟢 No Parkinson’s Disease")
        # Logout button for predictions section
        if st.button("Logout"):
            logout()
# ------------------- Doctor Page -------------------
def doctor_page():
    st.sidebar.success(f"Welcome Dr. {st.session_state.username} 👨‍⚕️")
    if st.sidebar.button("Logout"):
        logout()
    selected = option_menu(
        'Doctor Options',
        ['❤️ Heart Prediction', '🩸 Diabetes Prediction', '🧠 Parkinson’s Prediction', '📅 View Appointments'],
        icons=['heart', 'droplet', 'person', 'calendar'],
        default_index=0,
        orientation="vertical"
    )
    # ---------------- Heart Prediction ----------------
    if selected == "❤️ Heart Prediction":
        st.title("❤️ Heart Disease Prediction")
        col1, col2 = st.columns(2)
        with col1:
            age = st.number_input("Age", min_value=1, max_value=120, step=1)
            gender = st.selectbox("Gender [Male=1, Female=0]", [0, 1])
            cp = st.selectbox("Chest Pain Type", [0, 1, 2, 3])
            trestbps = st.number_input("Resting Blood Pressure", min_value=80, max_value=200, step=1)
            chol = st.number_input("Serum Cholesterol", min_value=100, max_value=600, step=1)
            fbs = st.selectbox("Fasting Blood Sugar > 120 mg/dl (0/1)", [0, 1])
        with col2:
            restecg = st.selectbox("Resting ECG Results", [0, 1, 2])
            thalach = st.number_input("Max Heart Rate Achieved", min_value=60, max_value=220, step=1)
            exang = st.selectbox("Exercise Induced Angina (0/1)", [0, 1])
            oldpeak = st.number_input("ST Depression (Oldpeak)", min_value=0.0, max_value=10.0, step=0.1)
            slope = st.selectbox("Slope of Peak Exercise ST Segment", [0, 1, 2])
            ca = st.selectbox("Number of Major Vessels (0-3)", [0, 1, 2, 3])
            thal = st.selectbox("Thal (0=Normal, 1=Fixed, 2=Reversible, 3=Other)", [0, 1, 2, 3])
        if st.button("📊 Get Result"):
            prediction = MODELS["heart"].predict([[age, gender, cp, trestbps, chol,
                                                   fbs, restecg, thalach, exang,
                                                   oldpeak, slope, ca, thal]])
            if prediction[0] == 1:
                result = "Heart Disease Detected"
                st.error("🚨 Heart Disease Detected")
            else:
                result = "No Heart Disease"
                st.success("🟢 No Heart Disease")
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO Prediction (disease, result, timestamp, patient_id, doctor_id) VALUES (?, ?, datetime('now'), ?, ?)",
                ("Heart", result, None, None)
            )
            conn.commit()
            conn.close()
    # ---------------- Diabetes Prediction ----------------
    if selected == "🩸 Diabetes Prediction":
        st.title("🩸 Diabetes Prediction")
        col1, col2 = st.columns(2)
        with col1:
            Pregnancies = st.number_input("Number of Pregnancies", min_value=0, max_value=20, step=1)
            Glucose = st.number_input("Glucose Level", min_value=0, max_value=300, step=1)
            BloodPressure = st.number_input("Blood Pressure Level", min_value=0, max_value=200, step=1)
            SkinThickness = st.number_input("Skin Thickness Level", min_value=0, max_value=100, step=1)
        with col2:
            Insulin = st.number_input("Insulin Level", min_value=0, max_value=900, step=1)
            BMI = st.number_input("Body Mass Index", min_value=0.0, max_value=70.0, step=0.1)
            DiabetesPedigree = st.number_input("Diabetes Pedigree Function", min_value=0.0, max_value=3.0, step=0.01)
            Age = st.number_input("Age", min_value=1, max_value=120, step=1)
        if st.button("📊 Get Result"):
            input_data = np.array([[Pregnancies, Glucose, BloodPressure,
                                    SkinThickness, Insulin, BMI,
                                    DiabetesPedigree, Age]], dtype=float)
            scaled = MODELS["diabetes_scaler"].transform(input_data)
            prediction = MODELS["diabetes"].predict(scaled)
            if prediction[0] == 1:
                result = "Diabetes Detected"
                st.error("🚨 Diabetes Detected")
            else:
                result = "No Diabetes"
                st.success("🟢 No Diabetes")
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO Prediction (disease, result, timestamp, patient_id, doctor_id) VALUES (?, ?, datetime('now'), ?, ?)",
                ("Diabetes", result, None, None)
            )
            conn.commit()
            conn.close()
    # ---------------- Parkinson’s Prediction ----------------
    if selected == "🧠 Parkinson’s Prediction":
        st.title("🧠 Parkinson’s Disease Prediction")
        col1, col2 = st.columns(2)
        with col1:
            MDVP_Fo_Hz = st.number_input("MDVP:Fo(Hz)", min_value=0.0, max_value=300.0, step=0.1)
            MDVP_Fhi_Hz = st.number_input("MDVP:Fhi(Hz)", min_value=0.0, max_value=400.0, step=0.1)
            MDVP_Flo_Hz = st.number_input("MDVP:Flo(Hz)", min_value=0.0, max_value=300.0, step=0.1)
            MDVP_Jitter = st.number_input("MDVP:Jitter(%)", min_value=0.0, max_value=1.0, step=0.001)
            MDVP_Jitter_Abs = st.number_input("MDVP:Jitter(Abs)", min_value=0.0, max_value=1.0, step=0.0001)
            MDVP_RAP = st.number_input("MDVP:RAP", min_value=0.0, max_value=1.0, step=0.001)
            MDVP_PPQ = st.number_input("MDVP:PPQ", min_value=0.0, max_value=1.0, step=0.001)
            Jitter_DDP = st.number_input("Jitter:DDP", min_value=0.0, max_value=1.0, step=0.001)
            MDVP_Shimmer = st.number_input("MDVP:Shimmer", min_value=0.0, max_value=1.0, step=0.001)
            MDVP_Shimmer_dB = st.number_input("MDVP:Shimmer(dB)", min_value=0.0, max_value=10.0, step=0.01)
        with col2:
            Shimmer_APQ3 = st.number_input("Shimmer:APQ3", min_value=0.0, max_value=1.0, step=0.001)
            Shimmer_APQ5 = st.number_input("Shimmer:APQ5", min_value=0.0, max_value=1.0, step=0.001)
            MDVP_APQ = st.number_input("MDVP:APQ", min_value=0.0, max_value=1.0, step=0.001)
            Shimmer_DDA = st.number_input("Shimmer:DDA", min_value=0.0, max_value=1.0, step=0.001)
            NHR = st.number_input("NHR", min_value=0.0, max_value=1.0, step=0.001)
            HNR = st.number_input("HNR", min_value=0.0, max_value=50.0, step=0.1)
            RPDE = st.number_input("RPDE", min_value=0.0, max_value=1.0, step=0.001)
            DFA = st.number_input("DFA", min_value=0.0, max_value=1.0, step=0.001)
            spread1 = st.number_input("spread1", min_value=-10.0, max_value=10.0, step=0.01)
            spread2 = st.number_input("spread2", min_value=-10.0, max_value=10.0, step=0.01)
            D2 = st.number_input("D2", min_value=0.0, max_value=10.0, step=0.01)
            PPE = st.number_input("PPE", min_value=0.0, max_value=1.0, step=0.001)
        if st.button("📊 Get Result"):
            input_data = np.array([[MDVP_Fo_Hz, MDVP_Fhi_Hz, MDVP_Flo_Hz,
                                    MDVP_Jitter, MDVP_Jitter_Abs, MDVP_RAP,
                                    MDVP_PPQ, Jitter_DDP, MDVP_Shimmer,
                                    MDVP_Shimmer_dB, Shimmer_APQ3, Shimmer_APQ5,
                                    MDVP_APQ, Shimmer_DDA, NHR, HNR,
                                    RPDE, DFA, spread1, spread2,
                                    D2, PPE]], dtype=float)

            scaled = MODELS["parkinsons_scaler"].transform(input_data)
            prediction = MODELS["parkinsons"].predict(scaled)
            if prediction[0] == 1:
                result = "Parkinson’s Disease Detected"
                st.error("🚨 Parkinson’s Disease Detected")
            else:
                result = "No Parkinson’s Disease"
                st.success("🟢 No Parkinson’s Disease")
            # Save prediction in DB
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO Prediction (disease, result, timestamp, patient_id, doctor_id) VALUES (?, ?, datetime('now'), ?, ?)",
                ("Parkinson’s", result, None, None))
            conn.commit()
            conn.close()

    # ---------------- View Appointments ----------------
    if selected == "📅 View Appointments":
        st.title("📅 Patient Appointments")

        conn = get_db_connection()
        cursor = conn.cursor()

        # Find the logged-in doctor's ID
        cursor.execute("SELECT id FROM Doctor WHERE name=?", (st.session_state.username,))
        doctor = cursor.fetchone()

        if doctor:
            doctor_id = doctor[0]
            cursor.execute("""
                SELECT Appointment.id, Appointment.date, Appointment.time,
                       Patient.name AS patient_name, Doctor.name AS doctor_name
                FROM Appointment
                JOIN Patient ON Appointment.patient_id = Patient.id
                JOIN Doctor ON Appointment.doctor_id = Doctor.id
                WHERE Appointment.doctor_id = ?
            """, (doctor_id,))
            appointments = cursor.fetchall()
        else:
            appointments = []
        conn.close()
        if appointments:
            df = pd.DataFrame(appointments, columns=["ID", "Date", "Time", "Patient", "Doctor"])
            st.dataframe(df)
        else:
            st.info("No appointments found for you yet.")

# ------------------- Admin Page -------------------
def admin_page():
    st.sidebar.success(f"Welcome Admin {st.session_state.username} 🛡️")
    if st.sidebar.button("Logout"):
        logout()
    selected = option_menu(
        'Admin Options',
        ['👥 Patients', '👨‍⚕️ Doctors', '📅 Appointments', '🔬 Predictions'],
        icons=['people', 'person', 'calendar', 'activity'],
        default_index=0,
        orientation="vertical"
    )
    conn = get_db_connection()
    cursor = conn.cursor()

    # ---------------- Patients ----------------
    if selected == "👥 Patients":
        st.title("👥 Manage Patients")
        tabs = st.tabs(["View", "Add", "Modify", "Remove"])
        with tabs[0]:
            cursor.execute("SELECT id, name, password FROM Patient")
            patients = cursor.fetchall()
            if patients:
                df = pd.DataFrame(patients, columns=["ID", "Name", "Password"])
                st.dataframe(df)
            else:
                st.info("No patients found.")
        with tabs[1]:
            with st.form("add_patient_form"):
                name = st.text_input("Patient Name")
                password = st.text_input("Password", type="password")
                submitted = st.form_submit_button("Add Patient")
                if submitted and name and password:
                    cursor.execute("INSERT INTO Patient (name, password) VALUES (?, ?)", (name, password))
                    conn.commit()
                    st.success(f"Do you want to Add Patient :{name} ")
        with tabs[2]:
            cursor.execute("SELECT id, name FROM Patient")
            patients = cursor.fetchall()
            if patients:
                patient_dict = {p[1]: p[0] for p in patients}
                with st.form("modify_patient_form"):
                    choice = st.selectbox("Select Patient", list(patient_dict.keys()))
                    new_name = st.text_input("New Name")
                    new_password = st.text_input("New Password", type="password")
                    submitted = st.form_submit_button("Update Patient")
                    if submitted and new_name and new_password:
                        cursor.execute("UPDATE Patient SET name=?, password=? WHERE id=?",
                                       (new_name, new_password, patient_dict[choice]))
                        conn.commit()
                        st.success(f"Do you Want to Update the  Patient : {choice}")
            else:
                st.info("No patients found.")
        with tabs[3]:
            cursor.execute("SELECT id, name FROM Patient")
            patients = cursor.fetchall()
            if patients:
                patient_dict = {p[1]: p[0] for p in patients}
                with st.form("remove_patient_form"):
                    choice = st.selectbox("Select Patient to Remove", list(patient_dict.keys()))
                    submitted = st.form_submit_button("Remove Patient")
                    if submitted:
                        cursor.execute("DELETE FROM Patient WHERE id=?", (patient_dict[choice],))
                        conn.commit()
                        st.success(f"Do you Want to Remove Patient :{choice}")
            else:
                st.info("No patients found.")
    # ---------------- Doctors ----------------
    elif selected == "👨‍⚕️ Doctors":
        st.title("👨‍⚕️ Manage Doctors")
        tabs = st.tabs(["View", "Add", "Modify", "Remove"])
        with tabs[0]:
            cursor.execute("SELECT id, name, password FROM Doctor")
            doctors = cursor.fetchall()
            if doctors:
                df = pd.DataFrame(doctors, columns=["ID", "Name", "Password"])
                st.dataframe(df)
            else:
                st.info("No doctors found.")
        with tabs[1]:
            with st.form("add_doctor_form"):
                name = st.text_input("Doctor Name")
                password = st.text_input("Password", type="password")
                submitted = st.form_submit_button("Add Doctor")
                if submitted and name and password:
                    cursor.execute("INSERT INTO Doctor (name, password) VALUES (?, ?)", (name, password))
                    conn.commit()
                    st.success(f"Doctor {name} added successfully!")
        with tabs[2]:
            cursor.execute("SELECT id, name FROM Doctor")
            doctors = cursor.fetchall()
            if doctors:
                doctor_dict = {d[1]: d[0] for d in doctors}
                with st.form("modify_doctor_form"):
                    choice = st.selectbox("Select Doctor", list(doctor_dict.keys()))
                    new_name = st.text_input("New Name")
                    new_password = st.text_input("New Password", type="password")
                    submitted = st.form_submit_button("Update Doctor")
                    if submitted and new_name and new_password:
                        cursor.execute("UPDATE Doctor SET name=?, password=? WHERE id=?",
                                       (new_name, new_password, doctor_dict[choice]))
                        conn.commit()
                        st.success(f"Doctor {choice} updated successfully!")
            else:
                st.info("No doctors found.")
        with tabs[3]:
            cursor.execute("SELECT id, name FROM Doctor")
            doctors = cursor.fetchall()
            if doctors:
                doctor_dict = {d[1]: d[0] for d in doctors}
                with st.form("remove_doctor_form"):
                    choice = st.selectbox("Select Doctor to Remove", list(doctor_dict.keys()))
                    submitted = st.form_submit_button("Remove Doctor")
                    if submitted:
                        cursor.execute("DELETE FROM Doctor WHERE id=?", (doctor_dict[choice],))
                        conn.commit()
                        st.success(f"Doctor {choice} removed successfully!")
            else:
                st.info("No doctors found.")
    # ---------------- Appointments ----------------
    elif selected == "📅 Appointments":
        st.title("📅 All Appointments")
        cursor.execute("""
            SELECT Appointment.id, Appointment.date, Appointment.time,
                   Patient.name AS patient_name, Doctor.name AS doctor_name
            FROM Appointment
            JOIN Patient ON Appointment.patient_id = Patient.id
            JOIN Doctor ON Appointment.doctor_id = Doctor.id
        """)
        appointments = cursor.fetchall()
        if appointments:
            df = pd.DataFrame(appointments, columns=["ID", "Date", "Time", "Patient", "Doctor"])
            st.dataframe(df)
        else:
            st.info("No appointments found.")

    # ---------------- Predictions ----------------
    elif selected == "🔬 Predictions":
        st.title("🔬 Manage Predictions")
        tabs = st.tabs(["View", "Add", "Modify", "Remove"])

        with tabs[0]:
            cursor.execute("""
                SELECT Prediction.id, Prediction.disease, Prediction.result, Prediction.timestamp,
                       Patient.name AS patient_name, Doctor.name AS doctor_name
                FROM Prediction
                LEFT JOIN Patient ON Prediction.patient_id = Patient.id
                LEFT JOIN Doctor ON Prediction.doctor_id = Doctor.id
            """)
            predictions = cursor.fetchall()
            if predictions:
                df = pd.DataFrame(predictions, columns=["ID", "Disease", "Result", "Timestamp", "Patient", "Doctor"])
                st.dataframe(df)
            else:
                st.info("No predictions found.")

        with tabs[1]:
            with st.form("add_prediction_form"):
                disease = st.text_input("Disease")
                result = st.text_input("Result")
                submitted = st.form_submit_button("Add Prediction")
                if submitted and disease and result:
                    cursor.execute("INSERT INTO Prediction (disease, result, timestamp) VALUES (?, ?, datetime('now'))",
                                   (disease, result))
                    conn.commit()
                    st.success("Prediction added successfully!")
        with tabs[2]:
            cursor.execute("SELECT id, disease FROM Prediction")
            preds = cursor.fetchall()
            if preds:
                pred_dict = {p[1]: p[0] for p in preds}
                with st.form("modify_prediction_form"):
                    choice = st.selectbox("Select Prediction", list(pred_dict.keys()))
                    new_disease = st.text_input("New Disease")
                    new_result = st.text_input("New Result")
                    submitted = st.form_submit_button("Update Prediction")
                    if submitted and new_disease and new_result:
                        cursor.execute("UPDATE Prediction SET disease=?, result=? WHERE id=?",
                                       (new_disease, new_result, pred_dict[choice]))
                        conn.commit()
                        st.success(f"Prediction {choice} updated successfully!")
            else:
                st.info("No predictions found.")

        with tabs[3]:
            cursor.execute("SELECT id, disease FROM Prediction")
            preds = cursor.fetchall()
            if preds:
                pred_dict = {p[1]: p[0] for p in preds}
                with st.form("remove_prediction_form"):
                    choice = st.selectbox("Select Prediction to Remove", list(pred_dict.keys()))
                    submitted = st.form_submit_button("Remove Prediction")
                    if submitted:
                        cursor.execute("DELETE FROM Prediction WHERE id=?", (pred_dict[choice],))
                        conn.commit()
                        st.success(f"Prediction {choice} removed successfully!")
            else:
                st.info("No predictions found.")
    conn.close()
# ------------------- Router -------------------
inject_global_css()  # apply global styles
if not st.session_state.logged_in:
    # Show login/signup page if not logged in
    login_page()
else:
    # Show patient, doctor, or admin page depending on user type
    if st.session_state.user_type == "Patient":
        patient_page()   # Patient Dashboard (Appointments + Predictions)
    elif st.session_state.user_type == "Doctor":
        doctor_page()    # Doctor Prediction Tools + View Appointments
    elif st.session_state.user_type == "Admin":
        admin_page()     # Admin Dashboard

                      