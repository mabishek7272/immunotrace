# IMMONOTRACE – BioAnalyser

## Full Implementation Plan (Streamlit Version)

---

# 1. Project Overview

Immonotrace BioAnalyser is a biomedical monitoring prototype that connects to a custom ESP32 hardware device and generates a simulated health analysis report.

The system collects patient information, verifies hardware connectivity, performs a simulated biomedical scan, and produces a diagnostic report.

The application runs locally as a **desktop application packaged as a Windows x64 executable**.

---

# 2. System Architecture

```
Patient Data Input
        ↓
Device Connection Verification
        ↓
Face Detection + Device Scan
        ↓
Real-Time ECG Simulation + Vitals
        ↓
Biomedical Report Generation
```

---

# 3. Technology Stack

### Application Framework

Streamlit

### Programming Language

Python 3.10+

### Device Communication

PySerial

### Computer Vision

OpenCV

### Visualization

Plotly / Streamlit charts

### Data Handling

Pandas + NumPy

### Packaging

PyInstaller (Windows x64 executable)

---

# 4. Project Folder Structure

```
immonotrace_bioanalyser
│
├── app.py
├── device.py
├── ecg_simulator.py
├── report_engine.py
├── patient_model.py
│
├── assets
│   ├── logo.png
│   └── styles.css
│
├── requirements.txt
└── implementation.md
```

---

# 5. UI Design Theme

### Background

Dark Grey

```
#1c1c1c
```

### Panels

```
#262626
```

### Neon Highlight

```
#00ff9c
```

### Accent Glow

```
#0affc2
```

### Text Color

```
#e8fef5
```

### Font Style

Orbitron or Roboto Mono

---

# 6. Application Pages

The software has **five screens**.

1. Welcome Screen
2. Patient Information Form
3. Device Connection Screen
4. Live Scan Screen
5. Biomedical Report Screen

---

# 7. Screen 1 – Welcome

Title

```
IMMONOTRACE – BioAnalyser
```

Subtitle

```
Advanced Biomedical Monitoring System
```

Button

```
Start Analysis
```

Pressing the button moves to the patient information screen.

---

# 8. Screen 2 – Patient Information Form

Fields to collect:

Gender (Male / Female)
Age
Height
Weight
Blood Group
Skin Colour

Lifestyle indicators:

Sport/Gym Person (Yes/No)

Sleep Quality (1-5 scale)

Physical Activity Level (1-5 scale)

Health confirmations:

Smoker
Alcoholic
Under serious medication in last 3 months

When user clicks **Confirm Patient**, the application moves to the device connection page.

---

# 9. Screen 3 – Device Connection

Title

```
Connect Immonotrace Device
```

Button

```
Connect Device
```

The system performs:

```
USB serial port scan
↓
Send handshake request
↓
Wait for ESP32 response
```

If device detected:

```
Device Connected ✓
```

If not detected:

```
Device Not Detected
Check USB Cable
```

---

# 10. ESP32 Handshake Protocol

The ESP32 firmware must send a device identifier.

Example firmware output:

```
IMMONOTRACE_DEVICE
ALIVE
```

The Python backend checks for this string.

If detected → device verified.

---

# 11. Device Detection Logic

Python process:

```
Scan COM ports
↓
Attempt connection
↓
Read serial response
↓
Verify device ID
```

Example response from ESP32:

```
IMMONOTRACE_DEVICE
```

---

# 12. Screen 4 – Scan Interface

Layout

```
-------------------------------------
| Webcam Feed                       |
| Face Detection Window             |
-------------------------------------

-------------------------------------
| ECG Wave Monitor                  |
-------------------------------------

Heart Rate
SpO2
Temperature
Scan Timer
```

---

# 13. Camera Detection

Use:

OpenCV

Workflow:

```
Start webcam
↓
Detect face
↓
Face verified
↓
Start scan timer
```

If face detected:

```
Face Verified
Starting Scan
```

---

# 14. ECG Simulation

An animated waveform simulates ECG activity.

Pattern example:

```
baseline → spike → drop → wave
```

Update interval:

```
50 milliseconds
```

Heart rate displayed:

```
70–90 BPM (randomized)
```

---

# 15. Biomedical Vitals

Displayed values:

Heart Rate (BPM)
SpO₂ (%)
Body Temperature (°C)
Optical Signal Level

Data sources:

```
ESP32 serial data
or
Simulated values
```

---

# 16. Scan Duration

Scan time:

```
1 minute 20 seconds
```

During scanning:

* ECG animation running
* vital numbers updating
* progress indicator active

---

# 17. Report Generation Logic

Report generation uses:

Age
Gender
Activity Level
Sleep Quality
Smoking Status
Alcohol Status
Vital signs

Example rule set:

```
HR > 95 → Cardiac stress risk
SpO2 < 95 → Oxygen deficiency
Sleep score < 2 → Fatigue risk
```

---

# 18. Example Generated Report

```
Immonotrace Biomedical Report

Patient Profile
----------------
Age: 24
Gender: Male
Activity Level: Moderate

Vitals
-------
Heart Rate: 82 bpm
SpO2: 97%
Temperature: 36.8°C

Assessment
-----------
Cardiac Status: Normal
Oxygen Saturation: Healthy
Fatigue Index: Moderate

Overall Risk Score
-------------------
LOW
```

---

# 19. Report Screen

Sections displayed:

Patient Profile
Vitals Summary
Risk Assessment
Recommendations

Buttons:

```
Download PDF
Start New Scan
```

---

# 20. Serial Communication Example

ESP32 data format example:

```
HR:78
SpO2:97
Temp:36.6
Optical:1200
```

Streamlit reads this using PySerial.

---

# 21. Fail-Safe Simulation Mode

If ESP32 is not detected:

```
Simulation Mode Activated
```

The system generates realistic biomedical values.

This ensures the demo never fails.

---

# 22. Packaging to Windows EXE

Install PyInstaller

```
pip install pyinstaller
```

Build executable

```
pyinstaller --onefile app.py
```

Output location

```
dist/app.exe
```

Rename to

```
Immonotrace.exe
```

---

# 23. Demo Presentation Flow

1. Launch Immonotrace software
2. Enter patient information
3. Connect device
4. Verify device detection
5. Face recognition begins
6. Biomedical scan starts
7. ECG animation runs
8. Vitals update in real time
9. Final biomedical report generated

This demonstrates a complete biomedical analysis workflow.

---

# 24. Future Upgrades

AI health prediction models
Cloud patient database
Mobile companion app
Multiple device monitoring
Remote diagnostics

---

# End of Implementation Plan
