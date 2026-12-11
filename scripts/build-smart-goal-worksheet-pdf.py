"""Build the printable SMART goal worksheet for students (blank page + filled fictional example)."""
from pathlib import Path
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table,TableStyle,PageBreak
from reportlab.lib.styles import getSampleStyleSheet,ParagraphStyle
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
pdfmetrics.registerFont(TTFont("NX","/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("NXBold","/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"))
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'downloads/smart-goals-worksheet-students.pdf'
st=getSampleStyleSheet()
st.add(ParagraphStyle(name='T',fontName='NXBold',fontSize=22,leading=26,textColor=HexColor('#193d48'),spaceAfter=10))
st.add(ParagraphStyle(name='B',fontName='NX',fontSize=10,leading=14,spaceAfter=6))
st.add(ParagraphStyle(name='S',fontName='NX',fontSize=8.5,leading=11))
st.add(ParagraphStyle(name='H',fontName='NXBold',fontSize=12,leading=15,textColor=HexColor('#176d66'),spaceBefore=8,spaceAfter=5))
def p(s,k='B'):return Paragraph(s,st[k])
def footer(c,doc):
    c.setStrokeColor(HexColor('#bfd1ce'));c.line(42,38,570,38);c.setFont('NX',8);c.setFillColor(HexColor('#4c6068'))
    c.drawString(42,25,'nexalyplanner.com/tools/goal-planning-worksheet/');c.drawRightString(570,25,f'{doc.page} / 2 | Updated Dec 11, 2026')
GRID=TableStyle([('GRID',(0,0),(-1,-1),.5,HexColor('#c3d4ce')),('BACKGROUND',(0,0),(0,-1),HexColor('#e6f0ed')),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),7)])
rows=[('S  Specific','What exactly will change? Which class, skill or habit?'),('M  Measurable','Baseline today: ______   Target: ______   Unit: ______'),('A  Achievable','Weekly action I control (time, sessions, pages):'),('R  Relevant','Why this matters this term:'),('T  Time-bound','Deadline: ____________   Weekly check day: ____________')]
def sheet(values=None):
    data=[[p('<b>'+k+'</b><br/>','S'),p((values[i] if values else q),'S')] for i,(k,q) in enumerate(rows)]
    t=Table(data,colWidths=[120,408],rowHeights=[58]*5);t.setStyle(GRID);return t
def tracker(vals=None):
    head=[p(x,'S') for x in ['Week','Action done?','Measure this week','Progress %','One change for next week']]
    data=[head]+[[p(str(i+1),'S')]+[p(v,'S') for v in (vals[i] if vals and i<len(vals) else ['','','',''])] for i in range(6)]
    t=Table(data,colWidths=[40,95,110,75,208],rowHeights=[22]+[30]*6)
    t.setStyle(TableStyle([('GRID',(0,0),(-1,-1),.5,HexColor('#c3d4ce')),('BACKGROUND',(0,0),(-1,0),HexColor('#e6f0ed')),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),6)]));return t
story=[p('NEXALYPLANNER / FREE PRINTABLE','S'),Spacer(1,10),p('SMART goals worksheet for students','T'),
 p('Write one goal, fill in all five SMART boxes, then track it for six weeks. Progress % = (this week − baseline) ÷ (target − baseline) × 100.'),
 p('My goal in one sentence: ______________________________________________________________'),Spacer(1,4),sheet(),Spacer(1,10),p('Six-week tracker','H'),tracker(),PageBreak()]
ex=['Raise my algebra practice-quiz score in the same 20-question format.','Baseline 60% (quiz on Jan 5). Target 75%. Unit: % correct on the same format.','Two 25-minute timed practice sets on Tue and Thu, plus fixing every wrong answer.','Algebra is my lowest grade and the unit test is worth 30% of the term mark.','Deadline: Feb 2. Weekly check: Friday after the practice quiz.']
trk=[['Yes, 2 of 2','63%','20%','Review fractions errors first'],['Yes, 2 of 2','66%','40%','Keep plan'],['1 of 2','64%','27%','Move Thu set to Wed'],['Yes, 2 of 2','69%','60%','Add one mixed review set']]
story+=[p('NEXALYPLANNER / FILLED EXAMPLE','S'),Spacer(1,10),p('Example: one student SMART goal','T'),
 p('Fictional example for practice. Goal: “Raise my algebra practice-quiz score from 60% to 75% by February 2 by doing two timed practice sets each week.”'),Spacer(1,4),sheet(ex),Spacer(1,10),p('Tracker after four weeks','H'),tracker(trk),Spacer(1,8),
 p('Week 4 check: (69 − 60) ÷ (75 − 60) = 9 ÷ 15 = 60% of the planned gain, with 6 points still to go. Week 3 dipped because one session was missed, so the action changed, not the goal.','S')]
SimpleDocTemplate(str(OUT),pagesize=(612,792),rightMargin=42,leftMargin=42,topMargin=40,bottomMargin=50,title='SMART Goals Worksheet for Students',author='NexalyPlanner').build(story,onFirstPage=footer,onLaterPages=footer)
print(OUT)
