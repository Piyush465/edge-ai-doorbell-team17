"""Render editable mission records and available evidence; retains pending disclosures."""
from pathlib import Path
import json,html
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,PageBreak,Image
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
root=Path(__file__).resolve().parent
out=root/'output';out.mkdir(exist_ok=True)
fontdir=Path('/usr/share/fonts/truetype/dejavu')
if not fontdir.exists():
    import matplotlib
    fontdir=Path(matplotlib.get_data_path())/'fonts/ttf'
pdfmetrics.registerFont(TTFont('DejaVu',str(fontdir/'DejaVuSans.ttf')))
pdfmetrics.registerFont(TTFont('DejaVuBold',str(fontdir/'DejaVuSans-Bold.ttf')))
styles=getSampleStyleSheet();
for style in styles.byName.values(): style.fontName='DejaVuBold' if 'Heading' in style.name or style.name=='Title' else 'DejaVu'
styles['BodyText'].fontSize=9;styles['BodyText'].leading=13
story=[Paragraph('The Doorbell\'s Ears - Team 17',styles['Title']),Paragraph('Pre-hardware report draft. Physical observations and member reflections must be completed before submission.',styles['BodyText']),Spacer(1,15)]
for filename in ['docs/MISSION_RECORDS.md','docs/COMMITMENT_MEMO.md','data_card.md','docs/LLM_LOG.md','docs/TEAM_REFLECTION.md']:
    story.append(PageBreak())
    for line in (root/filename).read_text().splitlines():
        if not line.strip():story.append(Spacer(1,6));continue
        level=len(line)-len(line.lstrip('#'));style=styles['Heading1' if level==1 else 'Heading2' if level==2 else 'Heading3' if level else 'BodyText']
        story.append(Paragraph(html.escape(line.lstrip('# ').replace('—','-')),style))
for f in sorted((root/'results').rglob('record.json')):
    story.append(PageBreak());story.append(Paragraph('Hardware evidence: '+str(f.relative_to(root)),styles['Heading2']))
    data=json.loads(f.read_text())
    for key in ['settings','board','zero_loss','frames_per_class','same_quantised_max_error','original_mean_abs_difference','original_max_abs_difference','save']:
        if key in data:story.append(Paragraph(html.escape(key+': '+str(data[key])),styles['BodyText']))
for name in ['aliasing.png','logmel_classes.png']:
    p=root/'results/offline'/name
    if p.exists():story.extend([PageBreak(),Paragraph('Laptop evidence: '+name,styles['Heading1']),Image(str(p),width=470,height=376)])
def footer(c,d):c.setFont('DejaVu',8);c.drawString(42,25,'Team 17 | Draft status is stated in the report');c.drawRightString(550,25,str(d.page))
SimpleDocTemplate(str(out/'team17_report_draft.pdf'),rightMargin=42,leftMargin=42,topMargin=42,bottomMargin=42).build(story,onFirstPage=footer,onLaterPages=footer)
print(out/'team17_report_draft.pdf')
