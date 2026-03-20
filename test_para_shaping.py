from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet
import io

text = "अध्याय क्यों दुनिया"

def test_paragraph_shaping(filename):
    try:
        pdfmetrics.registerFont(TTFont('HindiFont', r'C:\Windows\Fonts\Nirmala.ttf', shapable=True))
    except:
        return

    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf)
    
    def on_page(canvas, doc):
        canvas._shaping = True
        print(f"Set canvas._shaping = True")

    styles = getSampleStyleSheet()
    style = styles['Normal']
    style.fontName = 'HindiFont'
    style.fontSize = 20
    
    story = [Paragraph(text, style)]
    doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
    
    with open(filename, 'wb') as f:
        f.write(buf.getvalue())
    print(f"Generated {filename}")

test_paragraph_shaping('test_para_shaping.pdf')
