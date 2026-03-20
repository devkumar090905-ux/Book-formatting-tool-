import io
import re
from weasyprint import HTML, CSS
from weasyprint.text.fonts import FontConfiguration
from .styler import BookStyle

class FormatterEngine:
    def __init__(self, style: BookStyle):
        self.style = style
        self.chapters = []          # (title, level, page_no)
        self.toc_pages_count = 0
        self._html_body = []
        
        # Dimensions and Margins
        self.page_w_mm, self.page_h_mm = style.page_format
        self.margin_left = style.margin_left
        self.margin_right = style.margin_right
        self.margin_top = style.margin_top
        self.margin_bottom = style.margin_bottom
        
    def _safe_text(self, text):
        text = str(text).replace('\\n', '\n')
        result = ''
        parts = re.split(r'(\*\*.*?\*\*)', text, flags=re.DOTALL)
        for part in parts:
            if part.startswith('**') and part.endswith('**') and len(part) > 4:
                inner = part[2:-2]
                inner = inner.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                result += f'<strong>{inner}</strong>'
            else:
                sub_parts = re.split(r'(\*.*?\*)', part, flags=re.DOTALL)
                for sp in sub_parts:
                    if sp.startswith('*') and sp.endswith('*') and len(sp) > 2:
                        inner = sp[1:-1]
                        inner = inner.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                        result += f'<em>{inner}</em>'
                    else:
                        sp = sp.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                        result += sp
        return result

    def _plain_text(self, text):
        text = str(text)
        text = re.sub(r'\*\*(.+?)\*\*', r'\1', text, flags=re.DOTALL)
        text = re.sub(r'\*(.+?)\*', r'\1', text, flags=re.DOTALL)
        return text

    # Build the HTML incrementally
    def add_chapter_title(self, title):
        clean = self._plain_text(title)
        safe = self._safe_text(title)
        self.chapters.append((clean, 1, 0))
        # Chapters usually start on a new page (h1 in our CSS has page-break-before: always)
        self._html_body.append(f'<h1 class="chapter-title">{safe}</h1>')

    def add_section_title(self, title):
        clean = self._plain_text(title)
        safe = self._safe_text(title)
        self.chapters.append((clean, 2, 0))
        self._html_body.append(f'<h2 class="section-title">{safe}</h2>')

    def add_sub_section_title(self, title):
        clean = self._plain_text(title)
        safe = self._safe_text(title)
        self.chapters.append((clean, 3, 0))
        self._html_body.append(f'<h3 class="sub-section-title">{safe}</h3>')

    def add_list_item_title(self, title):
        clean = self._plain_text(title)
        safe = self._safe_text(title)
        self.chapters.append((clean, 4, 0))
        self._html_body.append(f'<div class="list-item"><ul><li>{safe}</li></ul></div>')

    def add_page_numbers(self):
        # In CSS, page numbers are enabled by default for print via @page @bottom-center
        pass

    def add_text(self, text):
        lines = text.split('\n')
        for line in lines:
            line = line.strip()
            if not line:
                self._html_body.append(f'<div class="spacer"></div>')
                continue
            if line.startswith('# '):
                self.add_chapter_title(line[2:])
            elif line.startswith('## '):
                self.add_section_title(line[3:])
            else:
                safe = self._safe_text(line)
                self._html_body.append(f'<p class="body-text">{safe}</p>')

    def generate_full_book(self, content_list):
        first_item = True
        for i, item in enumerate(content_list):
            try:
                style = item.get('style', 'normal').lower()
                text  = item.get('text', '')
                if not text.strip():
                    continue

                if 'heading 1' in style:
                    if first_item:
                        clean = self._plain_text(text)
                        safe = self._safe_text(text)
                        self.chapters.append((clean, 1, 0))
                        # First chapter doesn't need a hard page break if it's the very start
                        self._html_body.append(f'<h1 class="chapter-title" style="page-break-before: avoid;">{safe}</h1>')
                    else:
                        self.add_chapter_title(text)
                elif 'heading 2' in style:
                    self.add_section_title(text)
                elif 'heading 3' in style:
                    self.add_sub_section_title(text)
                elif 'heading 4' in style:
                    self.add_list_item_title(text)
                else:
                    safe = self._safe_text(text)
                    self._html_body.append(f'<p class="body-text">{safe}</p>')

                first_item = False
            except Exception as e:
                print(f"CRITICAL ERROR at item {i}: {e}")
                raise e

    def add_toc(self):
        if not self.chapters:
            return
            
        toc_html = ['<div id="toc">']
        toc_html.append('<h1 class="toc-title">Contents</h1>')
        toc_html.append('<div class="toc-entries">')
        
        for title, level, _ in self.chapters:
            safe = self._safe_text(title)
            if level == 1:
                toc_html.append(f'<div class="toc-l1">{safe}</div>')
            elif level == 2:
                toc_html.append(f'<div class="toc-l2">■ {safe}</div>')
            elif level == 3:
                toc_html.append(f'<div class="toc-l3">◦ {safe}</div>')
            else:
                toc_html.append(f'<div class="toc-l4">• {safe}</div>')
        
        toc_html.append('</div></div>')
        
        # Prepend TOC html
        self._html_body = toc_html + self._html_body
        self.toc_pages_count = max(1, len(self.chapters) // 30 + 1)

    def _get_css(self):
        # We need absolute paths for fonts in CSS. Windows paths require file:/// and forward slashes
        import urllib.request
        font_path = urllib.request.pathname2url(self.style.font_path)
        bold_font_path = urllib.request.pathname2url(self.style.bold_font_path)

        css_string = f"""
        @font-face {{
            font-family: 'HindiFont';
            src: url('{font_path}');
            font-weight: normal;
        }}
        @font-face {{
            font-family: 'HindiFont';
            src: url('{bold_font_path}');
            font-weight: bold;
        }}
        
        @page {{
            size: {self.page_w_mm}mm {self.page_h_mm}mm;
            margin: {self.margin_top}mm {self.margin_right}mm {self.margin_bottom}mm {self.margin_left}mm;
            @bottom-center {{
                content: "- " counter(page) " -";
                font-family: 'HindiFont', sans-serif;
                font-size: 10pt;
            }}
        }}

        body {{
            font-family: 'HindiFont', sans-serif;
            font-size: {self.style.body_font_size}pt;
            line-height: 1.8;
            text-align: justify;
        }}

        h1.chapter-title {{
            font-size: {self.style.h1_font_size}pt;
            font-weight: bold;
            text-align: center;
            page-break-before: always;
            margin-top: 12pt;
            margin-bottom: 10pt;
        }}

        h2.section-title {{
            font-size: {self.style.h2_font_size}pt;
            font-weight: bold;
            text-align: left;
            margin-top: 8pt;
            margin-bottom: 6pt;
            page-break-after: avoid;
        }}

        h3.sub-section-title {{
            font-size: {self.style.h2_font_size - 3}pt;
            font-weight: bold;
            text-align: left;
            margin-top: 5pt;
            margin-bottom: 3pt;
            page-break-after: avoid;
        }}

        .list-item {{
            font-size: {self.style.body_font_size - 1}pt;
            margin-top: 2pt;
            margin-bottom: 2pt;
        }}
        
        .list-item ul {{
            margin: 0;
            padding-left: 20px;
        }}

        p.body-text {{
            margin-top: 0;
            margin-bottom: 4pt;
        }}

        .spacer {{
            height: {self.style.body_line_height / 2}mm;
        }}

        #toc {{
            page-break-after: always;
        }}
        
        .toc-title {{
            font-size: 24pt;
            font-weight: bold;
            text-align: center;
            margin-top: 10pt;
            margin-bottom: 14pt;
        }}
        
        .toc-l1 {{ font-weight: bold; font-size: 11pt; margin-top: 4pt; margin-bottom: 2pt; }}
        .toc-l2 {{ font-weight: bold; font-size: 10pt; margin-top: 1pt; margin-bottom: 1pt; margin-left: 8pt; }}
        .toc-l3 {{ font-size: 9pt; margin-top: 1pt; margin-bottom: 1pt; margin-left: 16pt; }}
        .toc-l4 {{ font-size: 9pt; margin-top: 1pt; margin-bottom: 1pt; margin-left: 10pt; }}
        """
        return css_string

    def get_pdf(self):
        body_html = "\n".join(self._html_body)
        full_html = f"<!DOCTYPE html><html><head><meta charset='utf-8'></head><body>{body_html}</body></html>"
        
        css_data = self._get_css()
        
        font_config = FontConfiguration()
        html_obj = HTML(string=full_html)
        css_obj = CSS(string=css_data, font_config=font_config)
        
        buf = io.BytesIO()
        html_obj.write_pdf(buf, stylesheets=[css_obj], font_config=font_config)
        
        buf.seek(0)
        return _PDFCompat(buf)

class _PDFCompat:
    def __init__(self, buf: io.BytesIO):
        self._buf = buf

    def output(self, path):
        self._buf.seek(0)
        with open(path, 'wb') as f:
            f.write(self._buf.read())
