import math
import random
import time
import os
import hashlib
import pandas as pd
from typing import Dict, Any

class Simulator:
    """
    Neural Bio-Simulation Engine v2.
    Each instance is seeded by the patient profile, ensuring every patient
    gets a UNIQUE, deterministic, yet dynamically animated scan result.
    """

    def __init__(self):
        self.start_time = time.time()
        self.base_hr = random.randint(65, 90)
        self.base_spo2 = random.randint(95, 100)
        self.base_temp = random.uniform(36.2, 37.2)

        # Target row selected once per session
        self._target_row: dict = {}
        self._seed = random.randint(0, 99999)

        # Load patient database
        self.df: pd.DataFrame | None = None
        csv_path = os.path.join(os.path.dirname(__file__), "data.csv")
        try:
            if os.path.exists(csv_path):
                raw = pd.read_csv(csv_path)
                # Strip surrounding quotes from column names and string values
                raw.columns = [c.strip('" ') for c in raw.columns]
                for col in raw.columns:
                    if raw[col].dtype == object:
                        raw[col] = raw[col].str.strip('" ')
                self.df = raw
        except Exception as e:
            print(f"[Simulator] CSV load error: {e}")

        self.phase = 0.0

    # ------------------------------------------------------------------
    # PRIVATE HELPERS
    # ------------------------------------------------------------------

    def _pick_target(self, profile: Any) -> dict:
        """
        Pick ONE target row per patient, seeded by patient age + gender
        so every unique profile gets a unique clinical reference.
        """
        if self._target_row:
            return self._target_row  # already picked

        if self.df is None or self.df.empty:
            return {}

        age = getattr(profile, 'age', 30)
        gender = getattr(profile, 'gender', 'Male')

        # Try gender + age bracket first
        subset = self.df[
            (self.df['Age'].astype(float) >= age - 8) &
            (self.df['Age'].astype(float) <= age + 8)
        ]
        if 'Gender' in self.df.columns:
            gender_subset = subset[subset['Gender'].str.strip().str.lower() == gender.lower()]
            if not gender_subset.empty:
                subset = gender_subset

        if subset.empty:
            subset = self.df

        # Deterministic seed from profile hash so result is stable within a session
        seed_str = f"{age}{gender}{self._seed}"
        seed_int = int(hashlib.md5(seed_str.encode()).hexdigest(), 16) % len(subset)
        self._target_row = subset.iloc[seed_int].to_dict()
        return self._target_row

    @staticmethod
    def _safe_float(val: Any, default: float) -> float:
        try:
            return float(val)
        except (TypeError, ValueError):
            return default

    # ------------------------------------------------------------------
    # PUBLIC API
    # ------------------------------------------------------------------

    def generate_vitals(self) -> Dict[str, Any]:
        """Smoothly oscillating vitals tied to real time."""
        t = time.time()
        hr_wander = math.sin(t * 0.08) * 3 + math.sin(t * 0.31) * 1.5 + random.gauss(0, 0.5)
        spo2_drop = 0 if random.random() > 0.05 else random.uniform(-1.5, 0)
        temp_wander = math.sin(t * 0.04) * 0.12 + random.gauss(0, 0.02)

        return {
            "hr":     int(max(50, min(120, self.base_hr + hr_wander))),
            "spo2":   int(max(90, min(100, self.base_spo2 + spo2_drop))),
            "temp":   round(self.base_temp + temp_wander, 1),
            "optical": random.randint(1050, 1350),
        }

    def generate_dynamic_markers(
        self, elapsed: float, total_duration: float, profile: Any
    ) -> Dict[str, Any]:
        """
        Per-patient dynamic biomarker stream.

        Phase 1 (0–30%): wide noise, scanning effect
        Phase 2 (30–70%): narrowing convergence
        Phase 3 (70–100%): locked-on with micro-jitter

        Each marker oscillates slightly around its converging target
        using a sine wave with unique frequency — giving a 'live reading' feel.
        """
        target_row = self._pick_target(profile)
        t = time.time()

        # --- Extract targets from data.csv row ---
        hb  = self._safe_float(target_row.get('Hemoglobin'), 14.0)
        alp = self._safe_float(target_row.get('Alkaline_Phosphatase_U_L'), 90.0)
        tsh = self._safe_float(target_row.get('TSH_uIU_mL'), 2.0)
        bil = self._safe_float(target_row.get('Bilirubin_Total_mg_dL'), 0.8)
        cr  = self._safe_float(target_row.get('Creatinine_mg_dL'), 0.9)
        fe  = self._safe_float(target_row.get('Iron_ug_dL'), 100.0)
        ca  = self._safe_float(target_row.get('Calcium_mg_dL'), 9.5)
        b12 = self._safe_float(target_row.get('Vitamin_B12_pg_mL'), 400.0)
        vd  = self._safe_float(target_row.get('Vitamin_D_ng_mL'), 30.0)
        wbc = self._safe_float(target_row.get('WBC_x10_3_uL'), 7.0)
        plt_val = self._safe_float(target_row.get('Platelets_x10_3_uL'), 250.0)
        sgot = self._safe_float(target_row.get('SGOT_AST_U_L'), 25.0)
        sgpt = self._safe_float(target_row.get('SGPT_ALT_U_L'), 30.0)
        bil_d = self._safe_float(target_row.get('Bilirubin_Direct_mg_dL'), 0.2)

        progress = min(1.0, elapsed / total_duration)

        def converge(target: float, spread: float, freq: float, phase_offset: float = 0.0) -> float:
            """
            Animated convergence:
            - noise reduces as progress increases
            - unique oscillation per marker via freq/phase_offset
            """
            noise_amp = spread * max(0.01, (1.0 - progress) ** 1.5)
            sine_drift = noise_amp * 0.4 * math.sin(t * freq + phase_offset)
            gaussian_noise = random.gauss(0, noise_amp * 0.3)
            raw = target + sine_drift + gaussian_noise
            # Clamp to a clinically sensible band (±40% of target)
            return max(target * 0.6, min(target * 1.4, raw))

        # Compute live readings
        live = {
            # Proteins & Enzymes
            "hb":   round(converge(hb,   hb * 0.25,   0.7,  0.0),  1),
            "alp":  round(converge(alp,  alp * 0.3,   0.43, 1.2),  1),
            "tsh":  round(converge(tsh,  tsh * 0.4,   0.55, 2.5),  2),
            # Small Molecules
            "bil":  round(converge(bil,  bil * 0.5,   0.9,  0.3),  2),
            "bil_d":round(converge(bil_d,bil_d * 0.6, 0.62, 0.7),  2),
            "cr":   round(converge(cr,   cr * 0.35,   0.8,  1.8),  2),
            "fe":   round(converge(fe,   fe * 0.3,    0.38, 0.9),  1),
            "ca":   round(converge(ca,   ca * 0.15,   0.51, 1.5),  1),
            "b12":  round(converge(b12,  b12 * 0.35,  0.29, 2.1),  1),
            "vd":   round(converge(vd,   vd * 0.3,    0.44, 0.5),  1),
            "sgot": round(converge(sgot, sgot * 0.3,  0.66, 1.1),  1),
            "sgpt": round(converge(sgpt, sgpt * 0.3,  0.72, 0.4),  1),
            "wbc":  round(converge(wbc,  wbc * 0.25,  0.35, 1.7),  1),
            "plt":  round(converge(plt_val, plt_val * 0.2, 0.28, 0.8), 1),
        }

        live["raw_data"]  = target_row
        live["progress"]  = progress
        live["locked"]    = progress >= 0.75  # markers "lock" in last 25%

        return live


    def get_ecg_point(self, hr: int, current_time: float) -> float:
        """Realistic P-QRS-T complex with RR interval variation."""
        # slight RR variation using sinus arrhythmia model
        rr_variation = 1.0 + 0.04 * math.sin(current_time * 0.15)
        beat_duration = (60.0 / hr) * rr_variation
        cycle_position = (current_time % beat_duration) / beat_duration

        y = random.gauss(0, 0.018)  # baseline wander

        if 0.08 < cycle_position < 0.18:       # P wave
            p = (cycle_position - 0.08) / 0.10
            y += 0.14 * math.sin(p * math.pi)
        elif 0.28 < cycle_position < 0.40:      # QRS
            qrs = (cycle_position - 0.28) / 0.12
            if qrs < 0.18:                       # Q dip
                y -= 0.22 * math.sin((qrs / 0.18) * math.pi)
            elif qrs < 0.62:                     # R spike
                y += 1.05 * math.sin(((qrs - 0.18) / 0.44) * math.pi)
            else:                                # S notch
                y -= 0.28 * math.sin(((qrs - 0.62) / 0.38) * math.pi)
        elif 0.48 < cycle_position < 0.70:      # T wave
            t = (cycle_position - 0.48) / 0.22
            y += 0.26 * math.sin(t * math.pi)

        return y
