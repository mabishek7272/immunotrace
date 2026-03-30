from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from reportlab.lib import colors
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
        
        y -= 25
        c.setFont("Helvetica-Bold", 12)
        c.drawString(50, y, "Nutrition:")
        c.setFont("Helvetica", 12)
        c.drawString(150, y, f"Protein: {patient_data.get('protein_level', 'N/A')} g/dL | Minerals: {patient_data.get('minerals_level', 'N/A')}% | Vitamins: {patient_data.get('vitamins_level', 'N/A')}%")
        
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
        
        # --- Blood Report ---
        br = patient_data.get("blood_report")
        if br:
            y -= 60
            draw_section_header(y, "BLOOD REPORT ANALYSIS")

            blood_rows = [
                ("Bilirubin Total",      br.get("bilirubin_total", "N/A"),      "mg/dL",    0.2,  1.2),
                ("Bilirubin Direct",     br.get("bilirubin_direct", "N/A"),     "mg/dL",    0.0,  0.3),
                ("SGOT / AST",           br.get("sgot", "N/A"),                 "U/L",      10,   40),
                ("SGPT / ALT",           br.get("sgpt", "N/A"),                 "U/L",      7,    56),
                ("Alkaline Phosphatase", br.get("alkaline_phosphatase", "N/A"), "U/L",      44,   147),
                ("Creatinine",           br.get("creatinine", "N/A"),           "mg/dL",    0.6,  1.2),
                ("Vitamin B12",          br.get("vitamin_b12", "N/A"),          "pg/mL",    200,  900),
                ("Vitamin D",            br.get("vitamin_d", "N/A"),            "ng/mL",    20,   50),
                ("Iron",                 br.get("iron", "N/A"),                 "ug/dL",    60,   170),
                ("Calcium (Ca)",         br.get("calcium", "N/A"),              "mg/dL",    8.5,  10.5),
                ("Hemoglobin",           br.get("hemoglobin", "N/A"),           "g/dL",     12,   17.5),
                ("WBC",                  br.get("wbc", "N/A"),                  "x10e3/uL", 4.5,  11.0),
                ("Platelets",            br.get("platelets", "N/A"),            "x10e3/uL", 150,  400),
                ("TSH",                  br.get("tsh", "N/A"),                  "uIU/mL",   0.4,  4.0),
            ]

            col_x = [50, 200, 310, 410, 490]
            headers = ["Test Name", "Your Value", "Unit", "Normal Range", "Status"]

            y -= 35
            c.setFont("Helvetica-Bold", 9)
            c.setFillColorRGB(0.2, 0.2, 0.2)
            c.rect(40, y - 5, width - 80, 18, fill=1, stroke=0)
            c.setFillColor(colors.white)
            for hx, htxt in zip(col_x, headers):
                c.drawString(hx, y, htxt)

            c.setFont("Helvetica", 9)
            for name, val, unit, low, high in blood_rows:
                y -= 20
                if y < 80:
                    c.showPage()
                    y = height - 60

                try:
                    v = float(val)
                    if v < low:
                        status = "LOW"
                        row_color = colors.HexColor("#ffe6e6")
                        status_color = colors.red
                    elif v > high:
                        status = "HIGH"
                        row_color = colors.HexColor("#fff5e6")
                        status_color = colors.darkorange
                    else:
                        status = "Normal"
                        row_color = colors.HexColor("#f0fff4")
                        status_color = colors.green
                except (ValueError, TypeError):
                    status = "N/A"
                    row_color = colors.HexColor("#f9f9f9")
                    status_color = colors.gray

                c.setFillColor(row_color)
                c.rect(40, y - 5, width - 80, 18, fill=1, stroke=0)
                c.setFillColor(colors.black)
                c.drawString(col_x[0], y, str(name))
                c.drawString(col_x[1], y, str(val))
                c.drawString(col_x[2], y, str(unit))
                c.drawString(col_x[3], y, f"{low} - {high}")
                c.setFillColor(status_color)
                c.setFont("Helvetica-Bold", 9)
                c.drawString(col_x[4], y, status)
                c.setFont("Helvetica", 9)

        # --- Footer ---
        c.setFillColor(colors.gray)
        c.setFont("Helvetica-Oblique", 9)
        c.drawCentredString(width/2, 40, "Disclaimer: This is a neural analysis report from an Agenti cai System.")
        c.drawCentredString(width/2, 28, "Not for formal medical diagnosis without Ultra Engine verification.")
        
        c.save()
        return output_path
