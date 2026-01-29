import streamlit as st
import pandas as pd
import numpy as np
import joblib
import os
import csv
import datetime
import pickle
import sqlite3

# Admin password will be read from Streamlit secrets or environment variable
# Set ADMIN_PASSWORD in Streamlit Cloud secrets or as an environment variable locally

# DB persistence for predictions
DB_PATH = os.environ.get('PREDICTIONS_DB', 'predictions.db')

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS predictions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        timestamp TEXT,
        age INTEGER,
        sex INTEGER,
        cp INTEGER,
        trestbps INTEGER,
        chol INTEGER,
        thalach INTEGER,
        BMI REAL,
        smoking INTEGER,
        physical_activity INTEGER,
        risk_score REAL,
        risk_level TEXT
    )''')
    conn.commit()
    conn.close()


def insert_prediction(row):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''INSERT INTO predictions (timestamp, age, sex, cp, trestbps, chol, thalach, BMI, smoking, physical_activity, risk_score, risk_level)
                 VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''', (
                 row['timestamp'], row['age'], row['sex'], row['cp'], row['trestbps'], row['chol'], row['thalach'], row['BMI'], row['smoking'], row['physical_activity'], row['risk_score'], row['risk_level']))
    conn.commit()
    conn.close()


def fetch_recent(n=100):
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query(f"SELECT timestamp, age, sex, cp, trestbps, chol, thalach, BMI, smoking, physical_activity, risk_score, risk_level FROM predictions ORDER BY id DESC LIMIT {n}", conn)
    conn.close()
    if df.empty:
        return pd.DataFrame()
    return df

# Ensure DB exists
init_db()


# Load model and scaler with graceful handling and uploader fallback
model = None
scaler = None

try:
    model = joblib.load("health_risk_model.pkl")
    scaler = joblib.load("scaler.pkl")
except Exception:
    st.warning("Model or scaler files not found in the workspace. You can upload them below.")
    uploaded_model = st.file_uploader("Upload trained model (.pkl)", type=["pkl"])
    uploaded_scaler = st.file_uploader("Upload scaler (.pkl)", type=["pkl"])
    if uploaded_model is not None and uploaded_scaler is not None:
        try:
            model = joblib.load(uploaded_model)
            scaler = joblib.load(uploaded_scaler)
            st.success("Model and scaler loaded successfully.")
        except Exception as e:
            st.error(f"Failed to load uploaded files: {e}")

# If model or scaler are still missing, provide a lightweight demo fallback for UI testing
if model is None or scaler is None:
    st.info("No model/scaler found — using a demo model and identity scaler for testing. Replace with real .pkl files for production use.")

    class DummyScaler:
        def transform(self, X):
            # Return numeric numpy array; no scaling for demo
            return np.array(X, dtype=float)

    class DemoModel:
        def predict_proba(self, X):
            # Simple heuristic-based probability using BMI, cholesterol, and blood pressure
            arr = np.array(X, dtype=float)
            bmi = arr[:, 6]
            chol = arr[:, 4]
            bp = arr[:, 3]
            score = 0.5 * (bmi / 40) + 0.3 * (chol / 400) + 0.2 * (bp / 200)
            score = np.clip(score, 0, 1)
            return np.vstack([1 - score, score]).T

    model = DemoModel()
    scaler = DummyScaler()

st.set_page_config(page_title="VITALSENSE-X", layout="centered")

# Admin login in the sidebar
admin_password = st.secrets.get("ADMIN_PASSWORD") if hasattr(st, 'secrets') else None
admin_password = admin_password or os.environ.get("ADMIN_PASSWORD")

st.sidebar.header("Admin Login")
_admin_pass_input = st.sidebar.text_input("Password", type="password")
admin_logged_in = False
if _admin_pass_input:
    if admin_password and _admin_pass_input == admin_password:
        admin_logged_in = True
        st.sidebar.success("Authenticated as admin")
    else:
        st.sidebar.error("Incorrect password")

# Admin panel (visible only to authenticated admin)
if admin_logged_in:
    st.sidebar.subheader("Admin Panel")
    uploaded_model_admin = st.sidebar.file_uploader("Upload model (.pkl)", type=["pkl"] , key='admin_model')
    uploaded_scaler_admin = st.sidebar.file_uploader("Upload scaler (.pkl)", type=["pkl"], key='admin_scaler')
    if st.sidebar.button("Replace model and scaler"):
        if uploaded_model_admin and uploaded_scaler_admin:
            try:
                with open("health_risk_model.pkl", "wb") as f:
                    f.write(uploaded_model_admin.getvalue())
                with open("scaler.pkl", "wb") as f:
                    f.write(uploaded_scaler_admin.getvalue())
                # Try loading with joblib, fall back to pickle
                try:
                    model = joblib.load("health_risk_model.pkl")
                except Exception:
                    with open("health_risk_model.pkl", "rb") as f:
                        model = pickle.load(f)
                try:
                    scaler = joblib.load("scaler.pkl")
                except Exception:
                    with open("scaler.pkl", "rb") as f:
                        scaler = pickle.load(f)
                st.sidebar.success("Model and scaler replaced and loaded.")
            except Exception as e:
                st.sidebar.error(f"Failed to replace files: {e}")
        else:
            st.sidebar.warning("Please provide both model and scaler files.")

    st.sidebar.markdown("---")
    if st.sidebar.button("Show recent predictions"):
        dfp = fetch_recent(100)
        if not dfp.empty:
            st.sidebar.dataframe(dfp)
            csv_bytes = dfp.to_csv(index=False).encode('utf-8')
            st.sidebar.download_button("Download CSV", csv_bytes, file_name="predictions.csv", mime="text/csv")
        else:
            st.sidebar.info("No predictions logged yet.")

st.title("VITALSENSE-X: Health Risk Prediction System")

st.markdown("Enter your health details below to get a personalized risk assessment:")

# User Inputs
age = st.number_input("Age", 20, 90, 30)
sex = st.selectbox("Sex", ["Male", "Female"])
cp = st.selectbox("Chest Pain Type (0–3)", [0,1,2,3])
trestbps = st.number_input("Resting Blood Pressure", 90, 200, 120)
chol = st.number_input("Cholesterol", 100, 400, 180)
thalach = st.number_input("Max Heart Rate", 70, 220, 150)
BMI = st.number_input("BMI", 15.0, 40.0, 25.0)
smoking = st.selectbox("Smoking (Yes=1 / No=0)", [0,1])
physical_activity = st.selectbox("Physical Activity (0=Low,1=Medium,2=High)", [0,1,2])

# Convert categorical
sex = 1 if sex=="Male" else 0

# Predict button
if st.button("Predict Risk"):
    input_data = pd.DataFrame([[
        age, sex, cp, trestbps, chol, thalach, BMI, smoking, physical_activity
    ]], columns=['age','sex','cp','trestbps','chol','thalach','BMI','smoking','physical_activity'])
    
    # Scale input
    input_scaled = scaler.transform(input_data)
    
    # Prediction
    risk_prob = model.predict_proba(input_scaled)[:,1][0]
    risk_score = round(risk_prob*100,2)
    
    # Risk category
    if risk_score < 30:
        risk_level = "Low Risk"
    elif risk_score < 70:
        risk_level = "Medium Risk"
    else:
        risk_level = "High Risk"
    
    # Log prediction to DB (for admin review)
    try:
        row = {
            'timestamp': datetime.datetime.utcnow().isoformat(),
            'age': age,
            'sex': sex,
            'cp': cp,
            'trestbps': trestbps,
            'chol': chol,
            'thalach': thalach,
            'BMI': BMI,
            'smoking': smoking,
            'physical_activity': physical_activity,
            'risk_score': risk_score,
            'risk_level': risk_level
        }
        insert_prediction(row)
    except Exception as e:
        st.error(f"Failed to log prediction: {e}")
    
    # Recommendations
    def generate_recommendations(row, risk_level):
        tips = []
        # Use iloc to access the first (and only) row reliably
        bmi = row.iloc[0]['BMI']
        chol_val = row.iloc[0]['chol']
        trestbps_val = row.iloc[0]['trestbps']
        smoking_val = row.iloc[0]['smoking']

        if bmi > 30:
            tips.append("Reduce BMI through exercise and diet.")
        if chol_val > 240:
            tips.append("High cholesterol. Reduce saturated fats.")
        if trestbps_val > 140:
            tips.append("High blood pressure. Manage stress and reduce salt.")
        if smoking_val == 1:
            tips.append("Quit smoking to lower risk.")
        if risk_level == "High Risk":
            tips.append("Consult a healthcare professional for evaluation.")
        if not tips:
            tips.append("Maintain a healthy lifestyle and regular checkups.")
        return tips
    
    recommendations = generate_recommendations(input_data, risk_level)
    
    # Display results
    st.subheader(f"Health Risk Score: {risk_score} / 100")
    st.subheader(f"Risk Level: {risk_level}")
    st.write("### Personalized Recommendations:")
    for tip in recommendations:
        st.write("-", tip)