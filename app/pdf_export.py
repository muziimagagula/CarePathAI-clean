from fpdf import FPDF

class PDF(FPDF):
    def header(self):
        self.set_font("Helvetica", 'B', 16)
        self.cell(0, 10, "CarePath AI Diagnosis", ln=True, align="C")

def generate_pdf(result, risk, advice, images=None):
    pdf = PDF()
    pdf.add_page()

    # Add Unicode font
    pdf.add_font("DejaVu", "", "DejaVuSans.ttf", uni=True)
    pdf.set_font("DejaVu", "", 12)

    pdf.multi_cell(0, 10, result)
    pdf.ln(5)
    pdf.multi_cell(0, 10, f"Risk Level: {risk}")
    pdf.multi_cell(0, 10, f"Advice: {advice}")

    if images:
        for img in images:
            pdf.image(img, w=100)

    pdf_path = "diagnosis.pdf"
    pdf.output(pdf_path)
    return pdf_path