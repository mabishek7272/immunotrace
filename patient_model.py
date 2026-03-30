from pydantic import BaseModel
from typing import Optional

class BloodReport(BaseModel):
    # Liver Function Tests
    bilirubin_total: float       # mg/dL  (normal: 0.2–1.2)
    bilirubin_direct: float      # mg/dL  (normal: 0.0–0.3)
    sgot: float                  # U/L    (normal: 10–40)
    sgpt: float                  # U/L    (normal: 7–56)
    alkaline_phosphatase: float  # U/L    (normal: 44–147)
    # Kidney Function
    creatinine: float            # mg/dL  (normal: 0.6–1.2)
    # Vitamins & Minerals
    vitamin_b12: float           # pg/mL  (normal: 200–900)
    vitamin_d: float             # ng/mL  (normal: 20–50)
    iron: float                  # μg/dL  (normal: 60–170)
    calcium: float               # mg/dL  (normal: 8.5–10.5)
    # CBC
    hemoglobin: float            # g/dL   (normal: M 13.5–17.5, F 12–15.5)
    wbc: float                   # x10³/μL (normal: 4.5–11.0)
    platelets: float             # x10³/μL (normal: 150–400)
    # Thyroid
    tsh: float                   # μIU/mL (normal: 0.4–4.0)

class PatientProfile(BaseModel):
    age: int
    gender: str
    height: float
    weight: float
    blood_group: str
    skin_color: str
    sport_person: bool
    sleep_quality: int  # 1-5
    physical_activity: int # 1-5
    smoker: bool
    alcoholic: bool
    medication: bool
    blood_report: Optional[BloodReport] = None

    @property
    def bmi(self) -> float:
        height_m = self.height / 100
        return self.weight / (height_m * height_m)

class Vitals(BaseModel):
    heart_rate: int
    spo2: int
    temperature: float
    optical_signal: Optional[int] = None

class RiskAssessment:
    @staticmethod
    def calculate_risk(patient: PatientProfile, vitals: Vitals) -> dict:
        assessment = {
            "cardiac_status": "Normal",
            "oxygen_saturation": "Healthy",
            "fatigue_index": "Low",
            "overall_risk_score": "LOW"
        }
        
        risk_points = 0
        
        # Cardiac Check
        if vitals.heart_rate > 95 or vitals.heart_rate < 50:
            assessment["cardiac_status"] = "Abnormal / Stress Risk"
            risk_points += 2
        elif vitals.heart_rate > 85:
            assessment["cardiac_status"] = "Elevated"
            risk_points += 1
            
        # SpO2 Check
        if vitals.spo2 < 92:
            assessment["oxygen_saturation"] = "Severe Deficiency"
            risk_points += 3
        elif vitals.spo2 < 95:
            assessment["oxygen_saturation"] = "Mild Deficiency"
            risk_points += 1
            
        # Fatigue
        if patient.sleep_quality < 2 or (patient.sleep_quality < 3 and patient.physical_activity > 4):
            assessment["fatigue_index"] = "High Risk"
            risk_points += 1
        elif patient.sleep_quality < 3:
            assessment["fatigue_index"] = "Moderate Risk"
            
        # Lifestyle multipliers
        if patient.smoker:
            risk_points += 1
        if patient.alcoholic:
            risk_points += 1
        if patient.bmi > 30:
            risk_points += 1
        if patient.age > 50:
            risk_points += 1

        # Final Score
        if risk_points >= 4:
            assessment["overall_risk_score"] = "HIGH"
        elif risk_points >= 2:
            assessment["overall_risk_score"] = "MODERATE"
            
        return assessment
