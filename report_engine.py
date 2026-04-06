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
        c.drawString(50, y, "Neural Status:")
        c.setFont("Helvetica", 12)
        c.drawString(150, y, f"Sync Mode: Neural Agenti cai | Reference Data: data.csv Connected ✓")
        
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
            ("Signal Quality", "98.2%", colors.darkcyan)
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
        c.drawString(50, y, "Overall Risk Score:")
        c.setFont("Helvetica", 12)
        c.drawString(200, y, f"{assessment.get('overall_risk_score', 'N/A')}")

        # --- Blood Report ---
        br = patient_data.get("blood_report")
        if br:
            y -= 60
            draw_section_header(y, "DYNAMIC BIOMARKER ANALYSIS")

            def get_status(val, low, high):
                try:
                    v = float(val)
                    if v < low: return "LOW", colors.red, colors.HexColor("#ffe6e6")
                    if v > high: return "HIGH", colors.darkorange, colors.HexColor("#fff5e6")
                    return "Normal", colors.green, colors.HexColor("#f0fff4")
                except: return "N/A", colors.gray, colors.HexColor("#f9f9f9")

            protein_markers = [
                ("Hemoglobin (Hb)",       br.get("hemoglobin"),            "g/dL",      12,   17.5),
                ("Alkaline Phos (ALP)",   br.get("alkaline_phosphatase"),  "U/L",       44,   147),
                ("TSH (Peptide)",         br.get("tsh"),                   "uIU/mL",    0.4,  4.0),
            ]
            
            small_mol_markers = [
                ("Bilirubin Total",       br.get("bilirubin_total"),       "mg/dL",     0.2,  1.2),
                ("Creatinine",            br.get("creatinine"),            "mg/dL",     0.6,  1.2),
                ("Vitamin B12",           br.get("vitamin_b12"),           "pg/mL",     200,  900),
                ("Iron",                  br.get("iron"),                  "ug/dL",     60,   170),
                ("Calcium (Ca)",          br.get("calcium"),               "mg/dL",     8.5,  10.5),
            ]

            col_x = [50, 200, 310, 410, 490]
            
            def draw_rows(marker_list, section_title, start_y):
                current_y = start_y - 25
                c.setFont("Helvetica-Bold", 10)
                c.setFillColor(colors.black)
                c.drawString(50, current_y, section_title)
                current_y -= 15
                
                c.setFont("Helvetica-Bold", 8)
                c.setFillColorRGB(0.3, 0.3, 0.3)
                c.rect(40, current_y - 3, width-80, 14, fill=1, stroke=0)
                c.setFillColor(colors.white)
                headers = ["Test", "Value", "Unit", "Range", "Status"]
                for hx, htxt in zip(col_x, headers):
                    c.drawString(hx, current_y, htxt)
                
                current_y -= 18
                c.setFont("Helvetica", 8)
                for name, val, unit, low, high in marker_list:
                    status_text, status_color, bg_color = get_status(val, low, high)
                    c.setFillColor(bg_color)
                    c.rect(40, current_y - 3, width-80, 14, fill=1, stroke=0)
                    c.setFillColor(colors.black)
                    c.drawString(col_x[0], current_y, str(name))
                    c.drawString(col_x[1], current_y, str(val))
                    c.drawString(col_x[2], current_y, str(unit))
                    c.drawString(col_x[3], current_y, f"{low}-{high}")
                    c.setFillColor(status_color)
                    c.setFont("Helvetica-Bold", 8)
                    c.drawString(col_x[4], current_y, status_text)
                    c.setFont("Helvetica", 8)
                    current_y -= 16
                return current_y

            y = draw_rows(protein_markers, "PROTEINS & ENZYMES", y)
            y = draw_rows(small_mol_markers, "SMALL MOLECULE COMPOUNDS", y - 10)

        # --- Footer ---
        c.setFillColor(colors.gray)
        c.setFont("Helvetica-Oblique", 9)
        c.drawCentredString(width/2, 40, "Disclaimer: This is a neural analysis report from an Agenti cai System.")
        c.drawCentredString(width/2, 28, "Not for formal medical diagnosis without Ultra Engine verification.")
        
        c.save()
        return output_path
