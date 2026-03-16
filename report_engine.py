from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib import colors
import os
import datetime

class ReportEngine:
    @staticmethod
    def generate_pdf(patient_data: dict, vitals: dict, assessment: dict, output_path: str):
        c = canvas.Canvas(output_path, pagesize=letter)
        width, height = letter
        
        # --- Header ---
        c.setFillColorRGB(0.12, 0.14, 0.16)
        c.rect(0, height - 100, width, 100, fill=1, stroke=0)
        c.setFillColorRGB(0.0, 1.0, 0.61) # Neon green
        c.setFont("Helvetica-Bold", 28)
        c.drawString(40, height - 50, "IMMONOTRACE")
        
        c.setFillColorRGB(0.9, 0.9, 0.9)
        c.setFont("Helvetica", 14)
        c.drawString(40, height - 75, "Advanced Biomedical Analysis Report")
        
        c.setFillColorRGB(0.6, 0.6, 0.6)
        c.setFont("Helvetica", 10)
        c.drawString(width - 180, height - 50, f"Date: {datetime.datetime.now().strftime('%Y-%m-%d')}")
        c.drawString(width - 180, height - 65, f"Time: {datetime.datetime.now().strftime('%H:%M:%S')}")
        
        # Helper for section headers
        def draw_section_header(y, title):
            c.setFillColorRGB(0.2, 0.2, 0.2)
            c.rect(40, y-5, width-80, 25, fill=1, stroke=0)
            c.setFillColorRGB(0.0, 1.0, 0.61)
            c.setFont("Helvetica-Bold", 14)
            c.drawString(50, y, title)
            
        # --- Patient Profile ---
        y = height - 150
        draw_section_header(y, "PATIENT PROFILE")
        
        y -= 30
        c.setFillColor(colors.black)
        c.setFont("Helvetica-Bold", 12)
        c.drawString(50, y, "Demographics:")
        c.setFont("Helvetica", 12)
        c.drawString(150, y, f"Age: {patient_data.get('age', 'N/A')} | Gender: {patient_data.get('gender', 'N/A')} | Blood Group: {patient_data.get('blood_group', 'N/A')}")
        
        y -= 25
        c.setFont("Helvetica-Bold", 12)
        c.drawString(50, y, "Physical Data:")
        c.setFont("Helvetica", 12)
        c.drawString(150, y, f"Height: {patient_data.get('height', 'N/A')} cm | Weight: {patient_data.get('weight', 'N/A')} kg")
        
        y -= 25
        c.setFont("Helvetica-Bold", 12)
        c.drawString(50, y, "Lifestyle:")
        c.setFont("Helvetica", 12)
        c.drawString(150, y, f"Smoker: {'Yes' if patient_data.get('smoker') else 'No'} | Active: {'Yes' if patient_data.get('sport_person') else 'No'}")
        
        # --- Vitals ---
        y -= 60
        draw_section_header(y, "REAL-TIME VITALS SCANNED")
        
        y -= 30
        c.setFillColor(colors.black)
        
        # Grid for vitals
        metrics = [
            ("Heart Rate", f"{vitals.get('hr', 'N/A')} BPM", colors.tomato),
            ("Blood Oxygen", f"{vitals.get('spo2', 'N/A')} %", colors.royalblue),
            ("Temperature", f"{vitals.get('temp', 'N/A')} °C", colors.darkorange),
            ("Optical Signal", f"{vitals.get('optical', 'N/A')}", colors.darkcyan)
        ]
        
        x_offs = 50
        for title, val, color in metrics:
            c.setStrokeColor(colors.lightgrey)
            c.setFillColorRGB(0.96, 0.96, 0.96)
            c.rect(x_offs, y-40, 110, 60, fill=1, stroke=1)
            
            c.setFillColor(colors.black)
            c.setFont("Helvetica-Bold", 10)
            c.drawCentredString(x_offs + 55, y-15, title)
            
            c.setFillColor(color)
            c.setFont("Helvetica-Bold", 18)
            c.drawCentredString(x_offs + 55, y-33, val)
            
            x_offs += 125
            
        # --- Risk Assessment ---
        y -= 100
        draw_section_header(y, "DIAGNOSTIC EVALUATION")
        
        y -= 35
        c.setFillColor(colors.black)
        c.setFont("Helvetica-Bold", 12)
        c.drawString(50, y, "Cardiac Status:")
        c.setFont("Helvetica", 12)
        c.drawString(200, y, f"{assessment.get('cardiac_status', 'N/A')}")
        
        y -= 25
        c.setFont("Helvetica-Bold", 12)
        c.drawString(50, y, "Oxygen Saturation:")
        c.setFont("Helvetica", 12)
        c.drawString(200, y, f"{assessment.get('oxygen_saturation', 'N/A')}")
        
        y -= 25
        c.setFont("Helvetica-Bold", 12)
        c.drawString(50, y, "Fatigue Index:")
        c.setFont("Helvetica", 12)
        c.drawString(200, y, f"{assessment.get('fatigue_index', 'N/A')}")
        
        # --- Overall Risk Score ---
        y -= 70
        risk = assessment.get('overall_risk_score', 'UNKNOWN')
        bg_color = colors.HexColor('#e6ffe6') if risk == "LOW" else colors.HexColor('#fff0e6') if risk == "MODERATE" else colors.HexColor('#ffe6e6')
        border_color = colors.green if risk == "LOW" else colors.orange if risk == "MODERATE" else colors.red
        
        c.setFillColor(bg_color)
        c.setStrokeColor(border_color)
        c.setLineWidth(2)
        c.rect(40, y-40, width - 80, 60, fill=1, stroke=1)
        
        c.setFillColor(border_color)
        c.setFont("Helvetica-Bold", 16)
        c.drawString(60, y-15, "OVERALL RISK SCORE:")
        
        c.setFont("Helvetica-Bold", 26)
        c.drawString(300, y-18, risk)
        
        # --- Footer ---
        c.setFillColor(colors.gray)
        c.setFont("Helvetica-Oblique", 9)
        c.drawCentredString(width/2, 40, "Disclaimer: This is a neural analysis report from an Agenti cai System.")
        c.drawCentredString(width/2, 28, "Not for formal medical diagnosis without Ultra Engine verification.")
        
        c.save()
        return output_path
