from fpdf import FPDF

class VisualDFDPDF(FPDF):
    def header(self):
        self.set_font('Helvetica', 'B', 15)
        self.cell(0, 10, 'CyberGuard Visual Data Flow Diagram (DFD)', 0, 1, 'C')
        self.ln(10)

    def draw_entity(self, x, y, label):
        # External Entity: Rectangle
        self.set_fill_color(240, 240, 240)
        self.rect(x, y, 40, 20, 'DF')
        self.set_xy(x, y)
        self.set_font('Helvetica', 'B', 10)
        self.cell(40, 20, label, 0, 0, 'C')

    def draw_process(self, x, y, label):
        # Process: Circle (approx by ellipse)
        self.set_fill_color(220, 235, 255)
        self.ellipse(x, y, 40, 40, 'DF')
        self.set_xy(x, y + 10)
        self.set_font('Helvetica', 'B', 10)
        self.multi_cell(40, 5, label, 0, 'C')

    def draw_datastore(self, x, y, label):
        # Data Store: Open-ended box
        self.set_fill_color(255, 250, 230)
        self.line(x, y, x + 40, y) # Top
        self.line(x, y + 20, x + 40, y + 20) # Bottom
        self.line(x, y, x, y + 20) # Left
        self.rect(x, y, 40, 20, 'F')
        self.set_xy(x, y)
        self.set_font('Helvetica', 'B', 10)
        self.cell(40, 20, label, 0, 0, 'C')

    def draw_arrow(self, x1, y1, x2, y2, label=""):
        self.line(x1, y1, x2, y2)
        # Simple arrowhead
        import math
        angle = math.atan2(y2 - y1, x2 - x1)
        length = 3
        self.line(x2, y2, x2 - length * math.cos(angle - 0.5), y2 - length * math.sin(angle - 0.5))
        self.line(x2, y2, x2 - length * math.cos(angle + 0.5), y2 - length * math.sin(angle + 0.5))
        
        # Label in middle
        if label:
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            self.set_xy(mx - 20, my - 5)
            self.set_font('Helvetica', 'I', 8)
            self.cell(40, 5, label, 0, 0, 'C')

def generate_visual_dfd():
    pdf = VisualDFDPDF()
    pdf.add_page()
    
    # 1. External Entity: User
    pdf.draw_entity(10, 50, "USER")
    
    # 2. Process: Web UI
    pdf.draw_process(70, 40, "Web UI / \nFrontend")
    pdf.draw_arrow(50, 60, 70, 60, "Input Text")
    
    # 3. Process: Flask Backend
    pdf.draw_process(130, 40, "Flask \nBackend")
    pdf.draw_arrow(110, 60, 130, 60, "API Request")
    
    # 4. Process: AI Engine
    pdf.draw_process(130, 110, "AI / NLP \nEngine")
    pdf.draw_arrow(145, 80, 145, 110, "Analyze")
    pdf.draw_arrow(155, 110, 155, 80, "Result")
    
    # 5. Data Store: SQLite DB
    pdf.draw_datastore(10, 110, "SQLite DB")
    pdf.draw_arrow(130, 125, 50, 125, "Log Data")
    pdf.draw_arrow(50, 115, 130, 115, "Fetch History")

    # Legend / Info
    pdf.set_xy(10, 180)
    pdf.set_font('Helvetica', 'B', 12)
    pdf.cell(0, 10, 'Diagram Legend:', 0, 1)
    pdf.set_font('Helvetica', '', 10)
    pdf.cell(0, 7, '- Rectangle: External Entity', 0, 1)
    pdf.cell(0, 7, '- Circle: Processing Unit', 0, 1)
    pdf.cell(0, 7, '- Open Box: Data Storage', 0, 1)

    output_file = "C:/Users/joelv/CYBERBULLING/CyberGuard_Visual_DFD.pdf"
    pdf.output(output_file)
    print(f"Visual DFD PDF generated: {output_file}")

if __name__ == "__main__":
    generate_visual_dfd()
