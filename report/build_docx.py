from pathlib import Path
import re
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

HERE=Path(__file__).resolve().parent
src=(HERE/"FINAL_REPORT.md").read_text(encoding="utf-8")
doc=Document()
sec=doc.sections[0]; sec.top_margin=Inches(.7); sec.bottom_margin=Inches(.7); sec.left_margin=Inches(.8); sec.right_margin=Inches(.8)
styles=doc.styles
styles["Normal"].font.name="Arial"; styles["Normal"].font.size=Pt(9.5)
for name,size in [("Title",20),("Heading 1",15),("Heading 2",12),("Heading 3",10.5)]:
    styles[name].font.name="Arial"; styles[name].font.size=Pt(size); styles[name].font.bold=True

lines=src.splitlines(); i=0; table=[]
while i<len(lines):
    line=lines[i]
    if not line.strip(): i+=1; continue
    if line.startswith("# "):
        p=doc.add_paragraph(style="Title"); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.add_run(line[2:].strip()); i+=1; continue
    if line.startswith("## "):
        doc.add_heading(line[3:].strip(),level=1); i+=1; continue
    if line.startswith("### "):
        doc.add_heading(line[4:].strip(),level=2); i+=1; continue
    if line.startswith("> "):
        p=doc.add_paragraph(style="Intense Quote"); p.add_run(line[2:].strip()); i+=1; continue
    if line.startswith("- "):
        doc.add_paragraph(line[2:].strip(),style="List Bullet"); i+=1; continue
    if line.startswith("```"):
        i+=1; vals=[]
        while i<len(lines) and not lines[i].startswith("```"): vals.append(lines[i]); i+=1
        if i<len(lines): i+=1
        p=doc.add_paragraph(); r=p.add_run("\n".join(vals)); r.font.name="Consolas"; r.font.size=Pt(8); continue
    if line.startswith("|"):
        table=[]
        while i<len(lines) and lines[i].startswith("|"):
            cells=[x.strip() for x in lines[i].strip().strip("|").split("|")]
            if not all(set(x)<=set("-:") for x in cells): table.append(cells)
            i+=1
        if table:
            t=doc.add_table(rows=1,cols=len(table[0])); t.style="Table Grid"
            for j,c in enumerate(table[0]): t.rows[0].cells[j].text=c
            for row in table[1:]:
                cells=t.add_row().cells
                for j,c in enumerate(row):
                    if j<len(cells): cells[j].text=c
        continue
    p=doc.add_paragraph()
    # Basic Markdown emphasis conversion.
    parts=re.split(r"(\*\*.*?\*\*)",line)
    for part in parts:
        if part.startswith("**") and part.endswith("**"):
            p.add_run(part[2:-2]).bold=True
        else: p.add_run(part)
    i+=1

doc.core_properties.title="Shared Molecular Targets and Signaling Pathways under Co-exposure"
doc.core_properties.author="Data Mining Final Project"
doc.save(HERE/"FINAL_REPORT.docx")
print(HERE/"FINAL_REPORT.docx")
