from fpdf import FPDF
import os

def test_fpdf_shaping(filename):
    pdf = FPDF()
    pdf.add_page()
    
    font_path = r'C:\Windows\Fonts\Nirmala.ttf'
    if not os.path.exists(font_path):
        print(f"Font not found: {font_path}")
        return
        
    pdf.add_font("HindiFont", fname=font_path)
    pdf.set_font("HindiFont", size=20)
    
    text = "अध्याय 1 – वो पहला सवाल: मैं अलग क्यों हूँ?"
    text2 = "\"दुनिया की सबसे लंबी यात्रा वो होती है, जो इंसान अपने ही"
    text3 = "मन के भीतर करता है—यह जानने के लिए कि वह असल में कौन है।\""
    
    # Enable shaping (fpdf2 automatically uses text shaping if uharfbuzz is available)
    pdf.multi_cell(0, 10, text)
    pdf.ln(5)
    pdf.multi_cell(0, 10, text2)
    pdf.multi_cell(0, 10, text3)
    
    pdf.output(filename)
    print(f"Generated {filename}")

if __name__ == "__main__":
    test_fpdf_shaping("test_fpdf_hindi.pdf")
