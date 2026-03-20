from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
import io
import os

# Hindi text for "Kyun" and "Duniya"
text = "क्यों दुनिया"

def generate_test_pdf(filename, use_shaping):
    buf = io.BytesIO()
    # Register font
    # Note: Nirmala UI is at C:\Windows\Fonts\Nirmala.ttf
    try:
        pdfmetrics.registerFont(TTFont('HindiFont', r'C:\Windows\Fonts\Nirmala.ttf', shapable=use_shaping))
    except Exception as e:
        print(f"Error: {e}")
        return

    doc = SimpleDocTemplate(buf)
    styles = getSampleStyleSheet()
    style = styles['Normal']
    style.fontName = 'HindiFont'
    style.fontSize = 20
    
    story = [Paragraph(text, style)]
    doc.build(story)
    
    with open(filename, 'wb') as f:
        f.write(buf.getvalue())
    print(f"Generated {filename}")

# Generate in current directory
generate_test_pdf('test_shaping.pdf', True)
print("Check if file exists:", os.path.exists('test_shaping.pdf'))
