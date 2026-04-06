import streamlit as st
import os
import time
import plotly.graph_objects as go
from collections import deque
import pandas as pd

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
            bilirubin_total = st.number_input("Bilirubin Total (mg/dL)", min_value=0.0, max_value=30.0, value=0.8, step=0.1)
            bilirubin_direct = st.number_input("Bilirubin Direct (mg/dL)", min_value=0.0, max_value=20.0, value=0.2, step=0.1)
            sgot = st.number_input("SGOT / AST (U/L)", min_value=0.0, max_value=1000.0, value=25.0, step=1.0)
            sgpt = st.number_input("SGPT / ALT (U/L)", min_value=0.0, max_value=1000.0, value=30.0, step=1.0)
            alkaline_phosphatase = st.number_input("Alkaline Phosphatase (U/L)", min_value=0.0, max_value=2000.0, value=90.0, step=1.0)
            creatinine = st.number_input("Creatinine (mg/dL)", min_value=0.0, max_value=20.0, value=0.9, step=0.1)

        with bc2:
            st.markdown("**Vitamins & Minerals**")
            vitamin_b12 = st.number_input("Vitamin B12 (pg/mL)", min_value=0.0, max_value=2000.0, value=400.0, step=1.0)
            vitamin_d = st.number_input("Vitamin D (ng/mL)", min_value=0.0, max_value=150.0, value=30.0, step=0.5)
            iron = st.number_input("Iron (μg/dL)", min_value=0.0, max_value=500.0, value=100.0, step=1.0)
            calcium = st.number_input("Calcium / Ca (mg/dL)", min_value=0.0, max_value=20.0, value=9.5, step=0.1)

        with bc3:
            st.markdown("**Complete Blood Count (CBC)**")
            hemoglobin = st.number_input("Hemoglobin (g/dL)", min_value=0.0, max_value=25.0, value=14.0, step=0.1)
            wbc = st.number_input("WBC (x10³/μL)", min_value=0.0, max_value=100.0, value=7.0, step=0.1)
            platelets = st.number_input("Platelets (x10³/μL)", min_value=0.0, max_value=2000.0, value=250.0, step=1.0)
            st.markdown("**Thyroid**")
            tsh = st.number_input("TSH (μIU/mL)", min_value=0.0, max_value=100.0, value=2.0, step=0.1)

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
    if "ecg_y" not in st.session_state:
        st.session_state.ecg_x = deque(maxlen=200)
        st.session_state.ecg_y = deque(maxlen=200)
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
        elapsed = time.time() - st.session_state.scan_started_time
        duration = 80
        import cv2
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        cap = cv2.VideoCapture(0)
        progress_bar = st.progress(0, text="Initializing Scan...")
        col1, col2 = st.columns([3, 1])
        with col1:
            video_placeholder = st.empty()
            chart_placeholder = st.empty()
        with col2:
            metrics_placeholder = st.empty()
            
        while elapsed < duration:
            current = time.time()
            elapsed = current - st.session_state.scan_started_time
            if elapsed >= duration:
                break
            pct = min(1.0, elapsed / duration)
            if pct < 0.30:
                phase_label = "🔍 SCANNING — Acquiring Signal..."
            elif pct < 0.75:
                phase_label = "⚡ CONVERGING — Calibrating Biomarkers..."
            else:
                phase_label = "🔒 LOCKED — Neural Sync Complete"
            progress_bar.progress(pct, text=f"{phase_label}  [{int(elapsed)}s / {duration}s]")
            ret, frame = cap.read()
            if ret:
                frame = cv2.flip(frame, 1)
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                faces = face_cascade.detectMultiScale(gray, 1.1, 4)
                for (x, y, w, h) in faces:
                    cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 156), 2)
                    cv2.putText(frame, "IMMONOTRACE NEURAL AI", (x, y-10), cv2.FONT_HERSHEY_PLAIN, 1.1, (0, 255, 156), 2)
                video_placeholder.image(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB), channels="RGB", use_container_width=True)

            vitals = st.session_state.simulator.generate_vitals()
            hr = vitals["hr"]
            dm = st.session_state.simulator.generate_dynamic_markers(
                elapsed, duration, st.session_state.patient_profile
            )
            new_y = st.session_state.simulator.get_ecg_point(hr, elapsed)
            st.session_state.ecg_x.append(st.session_state.ecg_x[-1] + 1)
            st.session_state.ecg_y.append(new_y)
            
            ecg_color = "#00ff9c" if dm.get("locked") else "#ffcc00"
            fig = go.Figure(data=go.Scatter(
                x=list(st.session_state.ecg_x),
                y=list(st.session_state.ecg_y),
                mode='lines',
                line=dict(color=ecg_color, width=1.8)
            ))
            fig.update_layout(
                plot_bgcolor='#111', paper_bgcolor='#111',
                margin=dict(l=0, r=0, t=0, b=0), height=140,
                xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                yaxis=dict(showgrid=False, zeroline=False, showticklabels=False, range=[-1.5, 1.5])
            )
            chart_placeholder.plotly_chart(fig, use_container_width=True)
            
            with metrics_placeholder.container():
                lock_icon = "🔒" if dm.get("locked") else "📡"
                st.caption(f"{lock_icon} {'Locked' if dm.get('locked') else 'Acquiring'}")
                st.metric("❤️ HR", f"{hr} bpm")
                st.metric("🩸 SpO₂", f"{vitals['spo2']}%")
                st.metric("🌡 Temp", f"{vitals['temp']}°C")
                st.write("---")
                st.caption("**Proteins**")
                st.metric("Hb", f"{dm.get('hb', '—')} g/dL")
                st.metric("ALP", f"{dm.get('alp', '—')} U/L")
                st.metric("TSH", f"{dm.get('tsh', '—')} μIU")
                st.write("---")
                st.caption("**Small Mol.**")
                st.metric("Bilirubin", f"{dm.get('bil', '—')} mg/dL")
                st.metric("Creatinine", f"{dm.get('cr', '—')} mg/dL")
                st.metric("Iron", f"{dm.get('fe', '—')} μg/dL")
                st.metric("Ca", f"{dm.get('ca', '—')} mg/dL")
            
            st.session_state.last_dynamic = dm
            time.sleep(0.1)
            
        cap.release()
        st.session_state.scan_completed = True

        dm_final = st.session_state.get("last_dynamic", {})
        raw = dm_final.get('raw_data', {})
        if raw:
            def sf(key, default):
                try:
                    return float(raw.get(key, default))
                except (TypeError, ValueError):
                    return float(default)
            st.session_state.patient_profile.blood_report = BloodReport(
                bilirubin_total=sf('Bilirubin_Total_mg_dL', 0.8),
                bilirubin_direct=sf('Bilirubin_Direct_mg_dL', 0.2),
                sgot=sf('SGOT_AST_U_L', 25),
                sgpt=sf('SGPT_ALT_U_L', 30),
                alkaline_phosphatase=sf('Alkaline_Phosphatase_U_L', 90),
                creatinine=sf('Creatinine_mg_dL', 0.9),
                vitamin_b12=sf('Vitamin_B12_pg_mL', 400),
                vitamin_d=sf('Vitamin_D_ng_mL', 30),
                iron=sf('Iron_ug_dL', 100),
                calcium=sf('Calcium_mg_dL', 9.5),
                hemoglobin=sf('Hemoglobin', 14.0),
                wbc=sf('WBC_x10_3_uL', 7.0),
                platelets=sf('Platelets_x10_3_uL', 250),
                tsh=sf('TSH_uIU_mL', 2.0)
            )
            st.session_state.patient_data = st.session_state.patient_profile.dict()

        final_vitals = st.session_state.simulator.generate_vitals()
        st.session_state.vitals_data = final_vitals
        v_model = Vitals(heart_rate=final_vitals['hr'], spo2=final_vitals['spo2'],
                         temperature=final_vitals['temp'])
        st.session_state.assessment = RiskAssessment.calculate_risk(
            st.session_state.patient_profile, v_model
        )
        st.success("✅ Neural Sync Complete — All Biomarkers Detected & Locked")
        if st.button("View Full Report"):
            navigate_to("report")

def render_report():
    st.markdown("<h2>Biomedical Analysis Report</h2>", unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Patient Profile")
        for k, v in st.session_state.patient_data.items():
            if k != "blood_report":
                st.write(f"**{k.replace('_', ' ').title()}:** {v}")
    with c2:
        st.subheader("Assessment Summary")
        a = st.session_state.assessment
        st.write(f"**Cardiac Status:** {a['cardiac_status']}")
        st.write(f"**Overall Risk:** {a['overall_risk_score']}")

    br = st.session_state.patient_data.get("blood_report")
    if br:
        st.write("---")
        st.subheader("🧬 Dynamic Biomarker Analysis")
        def flag(val, low, high):
            if val < low:
                return "🔵 Low"
            if val > high:
                return "🔴 High"
            return "🟢 Normal"

        protein_markers = [
            ("Hemoglobin (Hb)", br["hemoglobin"], "g/dL", 12, 17.5),
            ("Alkaline Phos (ALP)", br["alkaline_phosphatase"], "U/L", 44, 147),
            ("TSH (Peptide)", br["tsh"], "μIU/mL", 0.4, 4.0),
        ]
        small_mol_markers = [
            ("Bilirubin Total", br["bilirubin_total"], "mg/dL", 0.2, 1.2),
            ("Creatinine", br["creatinine"], "mg/dL", 0.6, 1.2),
            ("Iron", br["iron"], "μg/dL", 60, 170),
            ("Calcium (Ca)", br["calcium"], "mg/dL", 8.5, 10.5),
        ]
        
        cp, cs = st.columns(2)
        with cp:
            st.markdown("**Proteins & Enzymes**")
            st.dataframe(pd.DataFrame([(m[0], m[1], flag(m[1], m[3], m[4])) for m in protein_markers], columns=["Biomarker", "Value", "Status"]), use_container_width=True, hide_index=True)
        with cs:
            st.markdown("**Small Molecule Compounds**")
            st.dataframe(pd.DataFrame([(m[0], m[1], flag(m[1], m[3], m[4])) for m in small_mol_markers], columns=["Biomarker", "Value", "Status"]), use_container_width=True, hide_index=True)

    st.write("---")
    c1, c2 = st.columns(2)
    with c1:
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

def main():
    css_path = os.path.join(os.path.dirname(__file__), "assets", "styles.css")
    load_css(css_path)
    page = st.session_state.page
    if page == "welcome":
        render_welcome()
    elif page == "patient_form":
        render_patient_form()
    elif page == "device_connection":
        render_device_connection()
    elif page == "live_scan":
        render_live_scan()
    elif page == "report":
        render_report()

if __name__ == "__main__":
    main()
