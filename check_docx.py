import sys
sys.path.insert(0, r'd:\Projects\Office Work\Automate Formeting')
import docx

# Check DOCX file in book text folder
docx_path = r'd:\Projects\Office Work\Automate Formeting\book text\📘 उड़ने की इजाज़त मत माँगो.docx'
doc = docx.Document(docx_path)

out_path = r'd:\Projects\Office Work\Automate Formeting\docx_full_check.txt'
with open(out_path, 'w', encoding='utf-8') as f:
    f.write(f"FILE: {docx_path}\n")
    f.write(f"Total paragraphs: {len(doc.paragraphs)}\n\n")
    f.write(f"{'#':<4} {'STYLE':<25} {'BOLD':<6} {'SZ':<5} TEXT\n")
    f.write("-"*100 + "\n")
    for i, p in enumerate(doc.paragraphs):
        t = p.text.strip()
        sty = p.style.name if p.style else "?"
        max_sz, bold = 0, False
        for r in p.runs:
            if r.font.size: max_sz = max(max_sz, r.font.size.pt)
            if r.bold: bold = True
        f.write(f"{i:<4} {sty:<25} {str(bold):<6} {str(max_sz):<5} {t[:90]}\n")

print(f"Done: {out_path}")
