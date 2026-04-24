from fpdf import FPDF
import os

class CyberGuardPDF(FPDF):
    def header(self):
        self.set_font('Helvetica', 'B', 15)
        self.cell(0, 10, 'CyberGuard System Documentation', 0, 1, 'C')
        self.ln(10)

    def footer(self):
        self.set_y(-15)
        self.set_font('Helvetica', 'I', 8)
        self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')

def create_dfd_pdf():
    pdf = CyberGuardPDF()
    pdf.add_page()
    pdf.set_font('Helvetica', '', 12)

    # Title Section
    pdf.set_font('Helvetica', 'B', 16)
    pdf.cell(0, 10, 'Data Flow Diagram (DFD) Report', 0, 1, 'L')
    pdf.set_font('Helvetica', '', 10)
    pdf.cell(0, 10, 'Generated on 2026-02-15', 0, 1, 'L')
    pdf.ln(10)

    # Introduction
    pdf.set_font('Helvetica', 'B', 14)
    pdf.cell(0, 10, '1. System Overview', 0, 1, 'L')
    pdf.set_font('Helvetica', '', 12)
    pdf.multi_cell(0, 10, (
        "CyberGuard is an AI-powered platform designed to detect and mitigate cyberbullying. "
        "The system utilizes a Python-based Flask backend, a SQLite database for persistence, "
        "and a Scikit-learn machine learning model for content classification."
    ))
    pdf.ln(5)

    # Core Data Flow
    pdf.set_font('Helvetica', 'B', 14)
    pdf.cell(0, 10, '2. High-Level Data Flow', 0, 1, 'L')
    pdf.set_font('Helvetica', '', 12)
    pdf.multi_cell(0, 10, (
        "- User submits content via the Frontend UI.\n"
        "- Flask Backend processes the request and sends text to the NLP Engine.\n"
        "- NLP Engine returns classification results and sentiment analysis.\n"
        "- Backend stores results in the SQLite Database and updates user logs.\n"
        "- Resulting data is displayed to the user in a high-fidelity dashboard."
    ))
    pdf.ln(5)

    # Social Protection
    pdf.set_font('Helvetica', 'B', 14)
    pdf.cell(0, 10, '3. Social Protection Ecosystem', 0, 1, 'L')
    pdf.set_font('Helvetica', '', 12)
    pdf.multi_cell(0, 10, (
        "The system integrates with major social platforms (YouTube, Instagram, Facebook, TikTok) "
        "via a unified OAuth2 simulation. User social handles are securely linked to their profile "
        "and synchronized across sessions to provide continuous monitoring."
    ))
    pdf.ln(10)

    # Technical Stack Table
    pdf.set_font('Helvetica', 'B', 14)
    pdf.cell(0, 10, '4. Technical Stack', 0, 1, 'L')
    pdf.ln(5)
    
    # Table Header
    pdf.set_font('Helvetica', 'B', 10)
    pdf.cell(40, 10, 'Layer', 1)
    pdf.cell(60, 10, 'Technology', 1)
    pdf.cell(90, 10, 'Purpose', 1)
    pdf.ln()

    # Table Rows
    pdf.set_font('Helvetica', '', 10)
    stack = [
        ("Frontend", "HTML/CSS/JS", "Responsive UI & Aesthetics"),
        ("Backend", "Python / Flask", "Routing & Business Logic"),
        ("Intelligence", "Scikit-learn", "AI Content Classification"),
        ("Database", "SQLite", "Persistent Profile Storage"),
    ]
    for layer, tech, purpose in stack:
        pdf.cell(40, 10, layer, 1)
        pdf.cell(60, 10, tech, 1)
        pdf.multi_cell(90, 10, purpose, 1)

    # Save PDF
    output_path = "C:/Users/joelv/CYBERBULLING/CyberGuard_DFD_Report.pdf"
    pdf.output(output_path)
    print(f"PDF generated successfully at: {output_path}")

if __name__ == "__main__":
    create_dfd_pdf()
