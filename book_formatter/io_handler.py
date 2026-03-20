import os
from markdown import markdown

class IOHandler:
    @staticmethod
    def read_markdown(file_path):
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()

    @staticmethod
    def read_docx(file_path):
        try:
            import docx
        except ImportError:
            print("Warning: python-docx not installed. Run 'pip install python-docx'.")
            return []
            
        doc = docx.Document(file_path)
        content = []
        for para in doc.paragraphs:
            if para.text.strip():
                # 1. Merge runs with same formatting to avoid **** markers
                merged_runs = []
                if para.runs:
                    current_run = {"text": para.runs[0].text, "bold": para.runs[0].bold, "italic": para.runs[0].italic, "size": para.runs[0].font.size.pt if para.runs[0].font.size else 0}
                    for run in para.runs[1:]:
                        run_size = run.font.size.pt if run.font.size else 0
                        if run.bold == current_run["bold"] and run.italic == current_run["italic"]:
                            current_run["text"] += run.text
                        else:
                            merged_runs.append(current_run)
                            current_run = {"text": run.text, "bold": run.bold, "italic": run.italic, "size": run_size}
                    merged_runs.append(current_run)
                
                # 2. Build text with markers and find max font size
                text_with_markers = ""
                max_font_size = 0
                all_bold = True if merged_runs else False
                
                for run in merged_runs:
                    t = run["text"]
                    if not t.strip(): continue # Don't let spaces break 'all_bold' check
                    
                    if run["size"] > max_font_size:
                        max_font_size = run["size"]
                    
                    if not run["bold"]:
                        all_bold = False
                    
                    styled_t = t
                    if run["bold"]: styled_t = f"**{styled_t}**"
                    if run["italic"]: styled_t = f"*{styled_t}*"
                    text_with_markers += styled_t
                
                style_name = (para.style.name or "normal").lower().strip()
                detected_style = "normal"
                text_clean = para.text.strip()

                # STEP A: Explicit Word heading styles (highest priority)
                if "heading 1" in style_name or style_name == "h1":
                    detected_style = "heading 1"
                elif "heading 2" in style_name or style_name == "h2":
                    detected_style = "heading 2"
                elif "heading 3" in style_name or style_name == "h3":
                    detected_style = "heading 3"
                elif "heading 4" in style_name or style_name == "h4":
                    detected_style = "heading 4"
                elif "list paragraph" in style_name or "bullet" in style_name:
                    detected_style = "heading 4"
                elif "heading" in style_name:
                    detected_style = "heading 2"

                # STEP B: Keyword-based detection (Hindi chapter keywords)
                if detected_style == "normal":
                    keywords_h1 = ["अध्याय", "Chapter", "Adhyay", "Index", "विषय-सूची"]
                    keywords_h2 = ["निष्कर्ष", "सारांश", "भूमिका", "परिचय", "धन्यवाद",
                                   "Introduction", "Summary", "Conclusion"]
                    if any(text_clean.lower().startswith(k.lower()) for k in keywords_h1):
                        detected_style = "heading 1"
                    elif any(text_clean.lower().startswith(k.lower()) for k in keywords_h2):
                        detected_style = "heading 2"

                # STEP C: Font-size + bold heuristics for "Normal" style DOCX
                if detected_style == "normal":
                    is_chapter_keyword = any(k.lower() in text_clean.lower() for k in ["अध्याय", "Chapter", "Adhyay"])
                    
                    if max_font_size >= 20:
                        # Very large = likely Book Title. 
                        # Only treat as Heading 1 (Chapter) if it's the very first item
                        if len(content) == 0:
                            detected_style = "heading 1"
                        else:
                            detected_style = "heading 2"
                    elif max_font_size >= 13 and all_bold:
                        # Bold + 13pt+ 
                        if is_chapter_keyword:
                            detected_style = "heading 1" # Confirmed Chapter
                        elif len(content) < 5:
                            # Early large bold lines are likely subtitles/titles
                            detected_style = "heading 2"
                        else:
                            # Later large bold lines are likely sections
                            detected_style = "heading 2"
                    elif all_bold and len(text_clean) < 120:
                        # Short bold line (any size) = sub-section
                        detected_style = "heading 3"
                    elif text_clean.startswith(('•', '-', '*')):
                        detected_style = "heading 4"
                    elif (
                        max_font_size == 0        # No explicit size (inherits from style)
                        and not all_bold          # Not bold
                        and len(text_clean) < 80  # Short phrase
                        and not text_clean.endswith(('।', '.', '?', '!', ':', ';', ','))
                    ):
                        # Short, non-bold, no punctuation end = sub-item in outline
                        detected_style = "heading 4"

                content.append({
                    "text": text_with_markers,
                    "raw_text": para.text,
                    "style": detected_style
                })
        return content

    @staticmethod
    def save_pdf(pdf, output_path, toc_pages_count=0, extract_index_only=False, toc_at_front=True):
        # First save to a temporary location or keep in memory
        pdf.output(output_path)
        
        if toc_pages_count > 0:
            try:
                from pypdf import PdfReader, PdfWriter
                reader = PdfReader(output_path)
                writer = PdfWriter()
                
                num_pages = len(reader.pages)
                
                if toc_at_front:
                    # ReportLab era: TOC is already at 0..toc_pages_count-1
                    toc_indices = list(range(0, min(toc_pages_count, num_pages)))
                    if extract_index_only:
                        for i in toc_indices:
                            writer.add_page(reader.pages[i])
                        print(f"Extracted Index from front ({len(toc_indices)} pages).")
                    else:
                        # No move needed, but we write to a new file to ensure it's clean
                        for i in range(num_pages):
                            writer.add_page(reader.pages[i])
                else:
                    # Legacy FPDF era: TOC is at the end
                    toc_indices = list(range(num_pages - toc_pages_count, num_pages))
                    if extract_index_only:
                        for i in toc_indices:
                            writer.add_page(reader.pages[i])
                        print(f"Extracted Index from end ({len(toc_indices)} pages).")
                    else:
                        content_indices = list(range(0, num_pages - toc_pages_count))
                        for i in toc_indices + content_indices:
                            writer.add_page(reader.pages[i])
                        print(f"Index moved to front successfully ({len(toc_indices)} pages).")
                
                with open(output_path, "wb") as f:
                    writer.write(f)
            except Exception as e:
                print(f"Warning: Could not handle Index pages: {e}")

        print(f"Book saved successfully to: {output_path}")
