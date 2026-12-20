"""Three-page faculty handout. Uses reportlab, python-docx and pypdf."""
from pathlib import Path
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.lib.colors import HexColor
from docx import Document
from docx.shared import Pt, Mm, RGBColor
from pypdf import PdfReader

out=Path('faculty')
out.mkdir(exist_ok=True)
base=out/'RoomProof_Implementation_Plan'
ink='#112E46'
muted='#40596A'
teal='#006B64'
blue='#215998'
pale='#E8F5F1'
white='#FFFFFF'
pdf=Canvas(str(base)+'.pdf',pagesize=A4)
pdf.setTitle('RoomProof | Implementation plan')
doc=Document()
section=doc.sections[0]
section.page_height=Mm(297)
section.page_width=Mm(210)
section.left_margin=section.right_margin=Mm(20)
section.top_margin=section.bottom_margin=Mm(18)
normal=doc.styles['Normal']
normal.font.name='Calibri'
normal.font.size=Pt(11)
normal.paragraph_format.space_after=Pt(6)
section.footer.paragraphs[0].text='ROOMPROOF     /     Implementation plan     /     Faculty review     /     20 December 2026'

def text(x,y,s,size=11,color=ink,bold=False):
    font='Helvetica-Bold' if bold else 'Helvetica'
    assert x+pdf.stringWidth(s,font,size)<590,s
    pdf.setFillColor(HexColor(color))
    pdf.setFont(font,size)
    pdf.drawString(x,842-y,s)

def block(x,y,w,h,color):
    pdf.setFillColor(HexColor(color))
    pdf.roundRect(x,842-y-h,w,h,7,stroke=0,fill=1)

def wrap(x,y,w,s,size=11,color=muted,leading=16):
    lines=simpleSplit(s,'Helvetica',size,w)
    for i,line in enumerate(lines):
        text(x,y+i*leading,line,size,color)
    return y+len(lines)*leading

def page(n,label,title,intro):
    if n>1:
        pdf.showPage()
        doc.add_page_break()
    block(42,35,14,14,teal)
    text(65,46,'ROOMPROOF    /    IMPLEMENTATION PLAN',10,teal,True)
    text(421,46,'FACULTY REVIEW    0'+str(n),9,muted,True)
    text(42,90,title,25,ink,True)
    assert wrap(42,119,507,intro,12,ink,17)<180
    text(42,805,'20 DEC 2026      /      '+label.upper(),9,teal,True)
    text(460,805,f'PAGE   {n}   OF   3',9,muted,True)
    doc.add_heading(title,1)
    doc.add_paragraph(intro)

def heading(y,s):
    text(42,y,s,15,ink,True)
    doc.add_heading(s,2)

def row(y,label,body,h=68):
    block(42,y,510,h,'#F1F5F8')
    text(55,y+22,label,10.5,blue,True)
    assert wrap(177,y+21,362,body,10.6,ink,14)<=y+h+5,body
    par=doc.add_paragraph()
    par.add_run(label+'   ').bold=True
    par.add_run(body)

def box(y,label,body,h=85):
    block(42,y,510,h,pale)
    text(56,y+22,label,11,teal,True)
    assert wrap(56,y+42,480,body,10.8,ink,15)<=y+h+5
    par=doc.add_paragraph()
    par.add_run(label+'   ').bold=True
    par.add_run(body)

page(1,'Purpose and workflow','Can a room change a caption?',
     'RoomProof tests whether echoes cause automatic captions to lose important words. It lets a reviewer hear the same sentence under different room conditions and compare the captions with the intended message.')
box(169,'A classroom example','“Do not submit after 5 PM.” Losing “not” reverses the instruction. Replacing 5 with 9 changes the deadline. We check these details separately from the overall word error rate.')
heading(288,'How the demonstration works')
for i,(a,b) in enumerate([('Record','Two clips'),('Separate','Four factors'),('Change','One factor'),('Compare','Audio + text')]):
    x=42+131*i
    block(x,306,116,62,ink)
    text(x+11,329,f'{i+1}   {a}',11,white,True)
    text(x+11,350,b,10,'#C1E8E3')
    if i<3:
        text(x+118,344,'>',13,teal,True)
doc.add_paragraph('Record two clips  >  Separate four factors  >  Change one factor  >  Compare audio and text')
heading(404,'What changes in each trial?')
row(420,'Content','Use the words from recording B while aiming to keep the voice, speaking style and room from recording A.',62)
row(490,'Speaker','Use the voice from B while retaining the sentence, speaking style and room from A.',62)
row(560,'Prosody','Transfer the pitch pattern and rhythm from B. Check that the speaker and the words are still recognizable.',62)
row(630,'Room','Apply the estimated room from B to the speech from A. Compare it with a control that keeps the room from A.',62)
box(706,'What is original about the project?','The team designs and trains a room estimation model and connects it to a caption testing tool. Existing speech models provide the speech factors and independent checks.',74)

page(2,'Engineering method','How we build and train RoomProof',
     'We separate speech from room effects in controlled experiments. The room model learns from reconstructed sound. Known room settings are reserved for evaluation and model selection.')
heading(185,'1    Prepare speech and acoustic data')
row(201,'Speech','Select 10 hours of English speech from LibriSpeech train-clean-100. Use one hour of dev-clean for validation and reserve new test-clean clips for the final comparison.',77)
row(286,'Rooms','Generate room effects by varying decay and echo strength independently. Reserve measured responses from RIRS_NOISES for testing beyond the simulator.',74)
heading(393,'2    Estimate two properties of the room')
row(409,'Decay time (T60)','How long the sound takes to fall by 60 decibels. A longer decay can cause one word to overlap the next.',62)
row(479,'Wet mix','How much reflected sound is mixed with the direct voice. Stronger reflections and longer decay are different effects.',62)
heading(575,'3    Train and compare two models')
assert wrap(42,600,506,'A frozen speech codec called FACodec V2 supplies words, voice and prosody. A separate convolutional neural network (CNN) analyses a time-frequency picture of the sound. A second candidate adds a recurrent layer (GRU) to track changes over time.',11,ink)<681
doc.add_paragraph('Frozen FACodec V2 provides speech factors. Compare a convolutional neural network (CNN) with a second model that adds a recurrent layer (GRU) to track sound over time.')
box(675,'How self-supervised training works','Apply the same simulated room to two voices. Predict the room settings from each recording and recreate the sound using the same acoustic excitation. Penalize reconstruction errors and inconsistent predictions. Compare both models across three random seeds.',103)

page(3,'Evidence and milestones','How we will judge success',
     'The original pilot completed 400 swaps and 100 controls. It exposed a weakness in decay estimation. The revised experiment changes one acoustic property at a time to identify what affects captions.')
heading(177,'What the pilot established')
row(191,'Room estimation','The model correctly ranked echo strength in 100 of 100 pairs, but ranked decay time correctly in only 45. Mean decay error was 0.709 seconds. The project target is 0.15 seconds.',72)
row(271,'Caption quality','Word error averaged 52.79% on controls and 65.82% after room swaps. Both acoustic properties changed together, so the 13.03 percentage point increase cannot be attributed to decay alone.',76)
heading(378,'Implementation schedule   /   Target dates')
row(392,'20–22 Dec','Correct training and scoring, check for speaker overlap, prepare the larger dataset and test separate room settings.',59)
row(458,'22–26 Dec','Compare the CNN and CNN-GRU against constant predictions. Check residual echoes and verify that each swap preserves the other factors.',62)
row(527,'26–29 Dec','Run 100 new pairs with four swaps each. Measure word errors, voice similarity, pitch and room decay. Invite five participants to assess caption usability with consent.',70)
row(604,'30 Dec–2 Jan','Repeat setup in a clean environment. Deliver the code, notebooks, dashboard, report, slides and audio demonstration for the 3 January 2027 deadline.',70)
box(685,'Decision rule','Prefer the simplest model that beats both baselines on unseen speech. Report missed targets and uncertainty. A working demonstration alone does not prove that every factor is independent.',78)
text(42,784,'Sources     OpenSLR 12 and 28    /    NaturalSpeech 3 (Ju et al., 2024)    /    RoomProof pilot, 18 Dec 2026',9,muted)
doc.add_paragraph('Sources: OpenSLR 12 and 28, NaturalSpeech 3 (Ju et al., 2024), RoomProof pilot (18 Dec 2026).')
pdf.save()
doc.save(str(base)+'.docx')
pages=PdfReader(str(base)+'.pdf').pages
assert len(pages)==3
print([len(p.extract_text().split()) for p in pages])
