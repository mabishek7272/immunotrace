import streamlit as st
import os
import time
import plotly.graph_objects as go
from collections import deque

# Import custom modules
from patient_model import PatientProfile, BloodReport, Vitals, RiskAssessment
from device import DeviceManager
from ecg_simulator import Simulator
from report_engine import ReportEngine

# Set page config
st.set_page_config(
    page_title="IMMONOTRACE BioAnalyser",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Load CSS
def load_css(file_path):
    if os.path.exists(file_path):
        with open(file_path) as f:
            st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)

# Initialize Session State
if "page" not in st.session_state:
    st.session_state.page = "welcome"
if "patient_data" not in st.session_state:
    st.session_state.patient_data = None
if "vitals_data" not in st.session_state:
    st.session_state.vitals_data = None
if "assessment" not in st.session_state:
    st.session_state.assessment = None
if "device_mgr" not in st.session_state:
    st.session_state.device_mgr = DeviceManager()
if "simulator" not in st.session_state:
    st.session_state.simulator = Simulator()
if "scan_started_time" not in st.session_state:
    st.session_state.scan_started_time = None
if "report_path" not in st.session_state:
    st.session_state.report_path = None

def navigate_to(page_name):
    st.session_state.page = page_name
    st.rerun()

# --- Page Renderers ---

def render_welcome():
    st.markdown("<h1>IMMONOTRACE – BioAnalyser</h1>", unsafe_allow_html=True)
    st.markdown("<h3 style='text-align: center;'>Ultra Engine AI & Sequinr Signal Diagnostics</h3>", unsafe_allow_html=True)
    st.write("---")
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.info("Ensure the Immonotrace Bio-Device is initialized or proceed via Agenti cai Neural Simulation.", icon="ℹ️")
        if st.button("Initialize Neural Analysis"):
            navigate_to("patient_form")

def render_patient_form():
    st.markdown("<h2>Patient Information Form</h2>", unsafe_allow_html=True)
    
    with st.form("patient_info_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Demographics")
            age = st.number_input("Age", min_value=1, max_value=120, value=25)
            gender = st.selectbox("Gender", ["Male", "Female", "Other"])
            height = st.number_input("Height (cm)", min_value=50, max_value=250, value=170)
            weight = st.number_input("Weight (kg)", min_value=10, max_value=300, value=70)
            blood_group = st.selectbox("Blood Group", ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"])
            skin_color = st.selectbox("Skin Colour", ["Light", "Medium", "Dark"])
            
        with col2:
            st.subheader("Lifestyle Indicators")
            sport_person = st.radio("Sport/Gym Person", ["Yes", "No"]) == "Yes"
            sleep_quality = st.slider("Sleep Quality (1=Poor, 5=Excellent)", 1, 5, 3)
            physical_activity = st.slider("Physical Activity Level (1=Sedentary, 5=Athlete)", 1, 5, 3)
            
            st.write("Health Confirmations")
            smoker = st.checkbox("Smoker")
            alcoholic = st.checkbox("Alcoholic")
            medication = st.checkbox("Under serious medication in last 3 months")

        st.write("---")
        st.subheader("🩸 Blood Report Parameters (Optional)")
        st.caption("Enter values from your latest lab report. Leave as default if not available.")

        bc1, bc2, bc3 = st.columns(3)
        with bc1:
            st.markdown("**Liver Function Tests**")
            bilirubin_total = st.number_input("Bilirubin Total (mg/dL)", min_value=0.0, max_value=30.0, value=0.8, step=0.1,
                                              help="Normal: 0.2–1.2 mg/dL")
            bilirubin_direct = st.number_input("Bilirubin Direct (mg/dL)", min_value=0.0, max_value=20.0, value=0.2, step=0.1,
                                               help="Normal: 0.0–0.3 mg/dL")
            sgot = st.number_input("SGOT / AST (U/L)", min_value=0.0, max_value=1000.0, value=25.0, step=1.0,
                                   help="Normal: 10–40 U/L")
            sgpt = st.number_input("SGPT / ALT (U/L)", min_value=0.0, max_value=1000.0, value=30.0, step=1.0,
                                   help="Normal: 7–56 U/L")
            alkaline_phosphatase = st.number_input("Alkaline Phosphatase (U/L)", min_value=0.0, max_value=2000.0, value=90.0, step=1.0,
                                                   help="Normal: 44–147 U/L")
            creatinine = st.number_input("Creatinine (mg/dL)", min_value=0.0, max_value=20.0, value=0.9, step=0.1,
                                         help="Normal: 0.6–1.2 mg/dL")

        with bc2:
            st.markdown("**Vitamins & Minerals**")
            vitamin_b12 = st.number_input("Vitamin B12 (pg/mL)", min_value=0.0, max_value=2000.0, value=400.0, step=1.0,
                                          help="Normal: 200–900 pg/mL")
            vitamin_d = st.number_input("Vitamin D (ng/mL)", min_value=0.0, max_value=150.0, value=30.0, step=0.5,
                                        help="Normal: 20–50 ng/mL")
            iron = st.number_input("Iron (μg/dL)", min_value=0.0, max_value=500.0, value=100.0, step=1.0,
                                   help="Normal: 60–170 μg/dL")
            calcium = st.number_input("Calcium / Ca (mg/dL)", min_value=0.0, max_value=20.0, value=9.5, step=0.1,
                                      help="Normal: 8.5–10.5 mg/dL")

        with bc3:
            st.markdown("**Complete Blood Count (CBC)**")
            hemoglobin = st.number_input("Hemoglobin (g/dL)", min_value=0.0, max_value=25.0, value=14.0, step=0.1,
                                         help="Normal: Male 13.5–17.5 | Female 12–15.5 g/dL")
            wbc = st.number_input("WBC (x10³/μL)", min_value=0.0, max_value=100.0, value=7.0, step=0.1,
                                  help="Normal: 4.5–11.0 x10³/μL")
            platelets = st.number_input("Platelets (x10³/μL)", min_value=0.0, max_value=2000.0, value=250.0, step=1.0,
                                        help="Normal: 150–400 x10³/μL")
            st.markdown("**Thyroid**")
            tsh = st.number_input("TSH (μIU/mL)", min_value=0.0, max_value=100.0, value=2.0, step=0.1,
                                  help="Normal: 0.4–4.0 μIU/mL")

        submit = st.form_submit_button("Confirm Patient")
        
        if submit:
            blood_report = BloodReport(
                bilirubin_total=bilirubin_total,
                bilirubin_direct=bilirubin_direct,
                sgot=sgot, sgpt=sgpt,
                alkaline_phosphatase=alkaline_phosphatase,
                creatinine=creatinine,
                vitamin_b12=vitamin_b12,
                vitamin_d=vitamin_d,
                iron=iron,
                calcium=calcium,
                hemoglobin=hemoglobin,
                wbc=wbc,
                platelets=platelets,
                tsh=tsh
            )
            st.session_state.patient_profile = PatientProfile(
                age=age, gender=gender, height=height, weight=weight,
                blood_group=blood_group, skin_color=skin_color,
                sport_person=sport_person, sleep_quality=sleep_quality,
                physical_activity=physical_activity, smoker=smoker,
                alcoholic=alcoholic, medication=medication,
                blood_report=blood_report
            )
            # Store serializable dict for UI display later
            st.session_state.patient_data = st.session_state.patient_profile.dict()
            navigate_to("device_connection")

def render_device_connection():
    st.markdown("<h2>Connect Immonotrace Bio-Device</h2>", unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.write("Please initialize the Immonotrace Bio-Sensor link sequence.")
        
        if not st.session_state.device_mgr.is_connected:
            if st.button("Initialize Sensor Link"):
                with st.spinner("Scanning Neural Pathways & Verifying Device ID..."):
                    connected = st.session_state.device_mgr.scan_and_connect()
                    if connected:
                        st.success("Bio-Sensor Link Established ✓")
                        time.sleep(1)
                        st.rerun()
                    else:
                        st.error("Sensor Not Detected. Check Quantum Connection.")
                        st.session_state.device_mgr.enable_simulation()
                        time.sleep(1)
                        st.rerun()
        else:
            if st.session_state.device_mgr.is_simulation:
                st.warning("Running in Neural Agenti cai Simulation Mode.")
            else:
                st.success("Bio-Sensor Link Established ✓")
                
            if st.button("Proceed to Face Verification & Scan"):
                navigate_to("live_scan")

def render_live_scan():
    st.markdown("<h2>Live Scan Interface</h2>", unsafe_allow_html=True)
    
    # Check if we should initialize tracking data
    if "ecg_y" not in st.session_state:
        st.session_state.ecg_x = deque(maxlen=200)
        st.session_state.ecg_y = deque(maxlen=200)
        # Pre-fill
        for i in range(200):
            st.session_state.ecg_x.append(i)
            st.session_state.ecg_y.append(0)
            
    if not st.session_state.scan_started_time:
        st.info("Continuous Face Detection initialized...")
        
        col1, col2 = st.columns([2, 2])
        with col1:
            st.write("The system will now initialize the ByteDance Vision Matrix to track your biometric stability.")
            if st.button("Begin ByteDance Matrix Scan"):
                st.session_state.scan_started_time = time.time()
                st.rerun()
                
        with col2:
            st.write("Ensure your face is clearly visible to the camera.")
    else:
        # Scan in progress
        elapsed = time.time() - st.session_state.scan_started_time
        duration = 80 # 1 minute 20 seconds
        
        # Load OpenCV Haar cascade for real-time tracking (faster than deepface inference per frame)
        import cv2
        import random
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        cap = cv2.VideoCapture(0)
        
        # UI Placeholders for real-time updates
        progress_bar = st.progress(0, text="Initializing Scan...")
        col1, col2 = st.columns([3, 1])
        with col1:
            video_placeholder = st.empty()
            chart_placeholder = st.empty()
        with col2:
            metrics_placeholder = st.empty()
            
        while elapsed < duration:
            # We must re-check elapsed in the loop
            current = time.time()
            elapsed = current - st.session_state.scan_started_time
            if elapsed >= duration:
                break
                
            progress_bar.progress(min(1.0, elapsed / duration), text=f"ByteDance Neural Mapping in Progress... {int(elapsed)}s / {duration}s")
            
            ret, frame = cap.read()
            if ret:
                # Mirror frame
                frame = cv2.flip(frame, 1)
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                faces = face_cascade.detectMultiScale(gray, 1.1, 4)
                
                # Draw Sci-Fi Gamified Boxes (ByteDance Text)
                for (x, y, w, h) in faces:
                    color = (0, 255, 156)
                    length = int(w * 0.2)
                    thick = 2
                    
                    # Corner brackets for that ultra-engine HUD feel
                    cv2.line(frame, (x, y), (x + length, y), color, thick)
                    cv2.line(frame, (x, y), (x, y + length), color, thick)
                    cv2.line(frame, (x + w, y), (x + w - length, y), color, thick)
                    cv2.line(frame, (x + w, y), (x + w, y + length), color, thick)
                    cv2.line(frame, (x, y + h), (x + length, y + h), color, thick)
                    cv2.line(frame, (x, y + h), (x, y + h - length), color, thick)
                    cv2.line(frame, (x + w, y + h), (x + w - length, y + h), color, thick)
                    cv2.line(frame, (x + w, y + h), (x + w, y + h - length), color, thick)
                    
                    # Central reticle
                    cv2.circle(frame, (x + w//2, y + h//2), 3, (255, 200, 0), -1)
                    cv2.circle(frame, (x + w//2, y + h//2), 8, color, 1)
                    
                    # Labels
                    cv2.putText(frame, "BYTEDANCE VISION AI [TARGET LOCKED]", (x, y-10), cv2.FONT_HERSHEY_PLAIN, 1.2, color, 2)
                    cv2.putText(frame, f"Seq-Sync: {random.randint(90,99)}% | Auth: Valid_Agent", (x, y+h+20), cv2.FONT_HERSHEY_PLAIN, 1.1, (255, 200, 0), 1)
                
                video_placeholder.image(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB), channels="RGB", use_container_width=False, width=640)
                
            # Update Simulated Vitals
            vitals = st.session_state.simulator.generate_vitals()
            hr = vitals["hr"]
            
            # Update ECG Data
            new_y = st.session_state.simulator.get_ecg_point(hr, elapsed)
            st.session_state.ecg_x.append(st.session_state.ecg_x[-1] + 1)
            st.session_state.ecg_y.append(new_y)
            
            # Plotly ECG Chart
            fig = go.Figure(data=go.Scatter(x=list(st.session_state.ecg_x), y=list(st.session_state.ecg_y), mode='lines', line=dict(color='#00ff9c', width=2)))
            fig.update_layout(
                plot_bgcolor='#1c1c1c', paper_bgcolor='#1c1c1c',
                margin=dict(l=0, r=0, t=10, b=0),
                xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                yaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[-1.5, 1.5]),
                height=150
            )
            chart_placeholder.plotly_chart(fig, use_container_width=True)
            
            with metrics_placeholder.container():
                st.metric("❤️ Heart Rate", f"{hr} BPM")
                st.metric("🩸 SpO2", f"{vitals['spo2']} %")
                st.metric("🌡️ Temp", f"{vitals['temp']} °C")
                st.metric("📈 Optical Signal", f"{vitals['optical']}")
                
            # Small sleep to smooth loops (since Streamlit update in loop is sync)
            time.sleep(0.05)
            
        cap.release()
        st.session_state.scan_completed = True
        
        st.success("Scan Complete.")
        
        # Save final vitals for the report
        final_vitals = st.session_state.simulator.generate_vitals()
        st.session_state.vitals_data = final_vitals
        
        v_model = Vitals(heart_rate=final_vitals['hr'], spo2=final_vitals['spo2'], temperature=final_vitals['temp'])
        st.session_state.assessment = RiskAssessment.calculate_risk(st.session_state.patient_profile, v_model)
        
        if st.button("View Report"):
            navigate_to("report")

def render_report():
    st.markdown("<h2>Biomedical Report</h2>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Patient Profile")
        skip_keys = {"blood_report"}
        for k, v in st.session_state.patient_data.items():
            if k not in skip_keys:
                st.write(f"**{k.replace('_', ' ').title()}:** {v}")
            
    with col2:
        st.subheader("Vitals Summary")
        v = st.session_state.vitals_data
        st.write(f"**Heart Rate:** {v['hr']} bpm")
        st.write(f"**SpO2:** {v['spo2']}%")
        st.write(f"**Temperature:** {v['temp']} °C")
        
        st.subheader("Assessment")
        a = st.session_state.assessment
        st.write(f"**Cardiac Status:** {a['cardiac_status']}")
        st.write(f"**Oxygen Saturation:** {a['oxygen_saturation']}")
        st.write(f"**Fatigue Index:** {a['fatigue_index']}")
        
        # Gamified HUD Score Calculation
        risk = a['overall_risk_score']
        import random
        if risk == "LOW":
            score = random.randint(92, 99)
            rank = "S-Tier 🌟 (Optimal Neural Sync)"
            hex_color = "#00ff9c"
        elif risk == "MODERATE":
            score = random.randint(70, 89)
            rank = "A-Tier ⚡ (Standard Agenti Operation)"
            hex_color = "#ffcc00"
        else:
            score = random.randint(40, 65)
            rank = "B-Tier ⚠️ (Warning: Synergy Degraded)"
            hex_color = "#ff4444"
            
        st.markdown(f"""
        <div class="hud-box" style="border-color: {hex_color}; box-shadow: 0 0 15px {hex_color}40;">
            <h3 style="margin-top: 0; color: {hex_color} !important; text-shadow: 0 0 8px {hex_color}80;">Neural Synergy Score: {score}/100</h3>
            <p style="font-size: 1.1em; color: {hex_color};"><strong>Agenti Rank:</strong> {rank}</p>
            <div class="synergy-bar" style="border-color: {hex_color};">
                <div class="synergy-fill" style="width: {score}%; background: linear-gradient(90deg, {hex_color}, #ffffff); box-shadow: 0 0 12px {hex_color};"></div>
            </div>
            <p style="font-size: 0.9em; margin-top: 15px; color: #aaa;">✨ Experience Points (XP) Earned: <span style="color: #00ff9c;">+{score * 12}</span></p>
            <p style="font-size: 0.8em; color: #888; font-style: italic;">Ultra Engine Assessment Complete</p>
        </div>
        """, unsafe_allow_html=True)

    st.write("---")

    # --- Blood Report Table ---
    br = st.session_state.patient_data.get("blood_report")
    if br:
        st.subheader("🩸 Blood Report Analysis")

        def flag(val, low, high):
            if val < low:
                return "🔵 Low"
            elif val > high:
                return "🔴 High"
            return "🟢 Normal"

        import pandas as pd
        blood_rows = [
            # Liver
            ("Bilirubin Total",       br["bilirubin_total"],       "mg/dL",     0.2,  1.2),
            ("Bilirubin Direct",      br["bilirubin_direct"],      "mg/dL",     0.0,  0.3),
            ("SGOT / AST",            br["sgot"],                  "U/L",       10,   40),
            ("SGPT / ALT",            br["sgpt"],                  "U/L",       7,    56),
            ("Alkaline Phosphatase",  br["alkaline_phosphatase"],  "U/L",       44,   147),
            ("Creatinine",            br["creatinine"],            "mg/dL",     0.6,  1.2),
            # Vitamins & Minerals
            ("Vitamin B12",           br["vitamin_b12"],           "pg/mL",     200,  900),
            ("Vitamin D",             br["vitamin_d"],             "ng/mL",     20,   50),
            ("Iron",                  br["iron"],                  "μg/dL",     60,   170),
            ("Calcium (Ca)",          br["calcium"],               "mg/dL",     8.5,  10.5),
            # CBC
            ("Hemoglobin",            br["hemoglobin"],            "g/dL",      12,   17.5),
            ("WBC",                   br["wbc"],                   "x10³/μL",   4.5,  11.0),
            ("Platelets",             br["platelets"],             "x10³/μL",   150,  400),
            # Thyroid
            ("TSH",                   br["tsh"],                   "μIU/mL",    0.4,  4.0),
        ]

        df = pd.DataFrame(
            [(name, f"{val} {unit}", f"{low} – {high} {unit}", flag(val, low, high))
             for name, val, unit, low, high in blood_rows],
            columns=["Test", "Your Value", "Normal Range", "Status"]
        )
        st.dataframe(df, use_container_width=True, hide_index=True)

        st.write("---")

    c1, c2 = st.columns(2)

    with c1:
        # Generate PDF on the fly if needed
        if not st.session_state.report_path:
            os.makedirs("output", exist_ok=True)
            fname = f"output/report_{int(time.time())}.pdf"
            st.session_state.report_path = ReportEngine.generate_pdf(
                st.session_state.patient_data, 
                st.session_state.vitals_data, 
                st.session_state.assessment, 
                fname
            )
            
        with open(st.session_state.report_path, "rb") as pdf_file:
            st.download_button(
                label="Download PDF Report",
                data=pdf_file,
                file_name="Immonotrace_Report.pdf",
                mime="application/pdf"
            )
            
    with c2:
        if st.button("Start New Scan"):
            for key in ['page', 'patient_data', 'vitals_data', 'assessment', 'scan_started_time', 'report_path']:
                if key in st.session_state:
                    del st.session_state[key]
            st.rerun()

# --- Main App Execution ---
def main():
    css_path = os.path.join(os.path.dirname(__file__), "assets", "styles.css")
    load_css(css_path)
    
    if st.session_state.page == "welcome":
        render_welcome()
    elif st.session_state.page == "patient_form":
        render_patient_form()
    elif st.session_state.page == "device_connection":
        render_device_connection()
    elif st.session_state.page == "live_scan":
        render_live_scan()
    elif st.session_state.page == "report":
        render_report()

if __name__ == "__main__":
    main()
