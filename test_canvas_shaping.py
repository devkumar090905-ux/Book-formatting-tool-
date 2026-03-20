from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os

text = "अध्याय क्यों दुनिया"

def test_shaping(filename, shaping_flag):
    try:
        pdfmetrics.registerFont(TTFont('HindiFont', r'C:\Windows\Fonts\Nirmala.ttf', shapable=True))
    except:
        return

    c = canvas.Canvas(filename)
    # Try to set shaping on the canvas
    if shaping_flag:
        try:
            c.setShaping(1)
            print(f"setShaping(1) succeeded for {filename}")
        except Exception as e:
            print(f"setShaping(1) failed: {e}")
            # Try internal attribute
            c._shaping = 1
            print(f"Set c._shaping = 1 for {filename}")

    c.setFont('HindiFont', 20)
    c.drawString(50, 700, text)
    c.save()
    print(f"Generated {filename}")

test_shaping('test_shaping_on.pdf', True)
test_shaping('test_shaping_off.pdf', False)
