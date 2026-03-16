import math
import random
import time
from typing import Tuple

class Simulator:
    def __init__(self):
        self.start_time = time.time()
        self.base_hr = random.randint(70, 85)
        self.base_spo2 = random.randint(96, 99)
        self.base_temp = random.uniform(36.4, 37.1)
        
        # ECG parameters
        self.phase = 0.0
        
    def generate_vitals(self) -> dict:
        """Generate slightly fluctuating vitals for realism."""
        current_time = time.time()
        
        # Add slight wander
        hr_wander = math.sin(current_time * 0.1) * 3 + random.uniform(-1, 1)
        spo2_wander = 0 if random.random() > 0.1 else random.uniform(-1, 0)
        temp_wander = math.sin(current_time * 0.05) * 0.1
        
        return {
            "hr": int(self.base_hr + hr_wander),
            "spo2": int(max(90, min(100, self.base_spo2 + spo2_wander))),
            "temp": round(self.base_temp + temp_wander, 1),
            "optical": random.randint(1100, 1300)
        }
        
    def get_ecg_point(self, hr: int, current_time: float) -> float:
        """
        Generate a single Y-value for the animated ECG wave.
        This provides a stylized P-QRS-T complex simulation.
        """
        # Calculate beat duration based on Heart Rate
        beat_duration = 60.0 / hr
        
        # Determine where we are in the current beat cycle (0.0 to 1.0)
        cycle_position = (current_time % beat_duration) / beat_duration
        
        # Baseline noise
        y = random.uniform(-0.05, 0.05)
        
        # P wave
        if 0.1 < cycle_position < 0.2:
            p_pos = (cycle_position - 0.1) / 0.1 # 0 to 1
            y += 0.15 * math.sin(p_pos * math.pi)
            
        # QRS complex
        elif 0.3 < cycle_position < 0.4:
            qrs_pos = (cycle_position - 0.3) / 0.1 # 0 to 1
            if qrs_pos < 0.2: # Q
                y -= 0.2 * math.sin((qrs_pos / 0.2) * math.pi)
            elif qrs_pos < 0.6: # R (steep spike)
                y += 1.0 * math.sin(((qrs_pos - 0.2) / 0.4) * math.pi)
            else: # S
                y -= 0.3 * math.sin(((qrs_pos - 0.6) / 0.4) * math.pi)
                
        # T wave
        elif 0.5 < cycle_position < 0.7:
            t_pos = (cycle_position - 0.5) / 0.2 # 0 to 1
            y += 0.25 * math.sin(t_pos * math.pi)
            
        return y
