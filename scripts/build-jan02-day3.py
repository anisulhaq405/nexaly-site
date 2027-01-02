"""Day 3 of the 30-day plan (2 Jan 2027). Builds:
- assets/downloads/homeschool-transcript-template.pdf : blank 4-year transcript, filled example, grading scale + credit guide, course description page
- downloads/homeschool-transcript-template.xlsx      : course list with credits, grade and course type; unweighted + weighted GPA per year and cumulative
- downloads/homeschool-transcript-template.docx      : editable Word transcript
- downloads/consignment-agreement-template.docx     : editable consignment agreement with item schedule
- assets/downloads/consignment-agreement-template.pdf : printable agreement, item schedule and payout record
- assets/downloads/smart-objectives-handout.pdf       : one-page SMART objectives handout with example and fill-in boxes
Usage: python3 scripts/build-jan02-day3.py   (needs LibreOffice for Excel values)
"""
import importlib.util
from pathlib import Path

from docx import Document
from docx.shared import Pt, RGBColor
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation
from reportlab.lib.colors import HexColor, white

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('p22', ROOT / 'scripts/build-dec22-printables.py')
p22 = importlib.util.module_from_spec(spec); spec.loader.exec_module(p22)
new, foot, header, text, ctext, wrap, checkbox, table, save_calculated = p22.new, p22.foot, p22.header, p22.text, p22.ctext, p22.wrap, p22.checkbox, p22.table, p22.save_calculated
NAVY, TEAL, LINE, MUTED, SOFT, TERRA = p22.NAVY, p22.TEAL, p22.LINE, p22.MUTED, p22.SOFT, p22.TERRA
OUT, XL, W, H = p22.OUT, p22.XL, p22.W, p22.H

GP = {'A': 4.0, 'A-': 3.7, 'B+': 3.3, 'B': 3.0, 'B-': 2.7, 'C+': 2.3, 'C': 2.0, 'C-': 1.7, 'D+': 1.3, 'D': 1.0, 'F': 0.0}
PCT = {'A': '93-100', 'A-': '90-92', 'B+': '87-89', 'B': '83-86', 'B-': '80-82', 'C+': '77-79', 'C': '73-76', 'C-': '70-72',
       'D+': '67-69', 'D': '60-66', 'F': 'Below 60'}
BONUS = {'Regular': 0, 'Honors': 0.5, 'AP': 1.0, 'Dual enrollment': 1.0}
YEARS = [('9th grade', '2022-23', [('English 9', 'Regular', 1, 'A'), ('Algebra I', 'Regular', 1, 'B+'), ('Biology with lab', 'Regular', 1, 'A-'),
                                   ('World History', 'Regular', 1, 'A'), ('Spanish I', 'Regular', 1, 'B'), ('Physical Education', 'Regular', 0.5, 'A'),
                                   ('Art I', 'Regular', 0.5, 'A')]),
         ('10th grade', '2023-24', [('English 10', 'Honors', 1, 'A-'), ('Geometry', 'Regular', 1, 'B'), ('Chemistry with lab', 'Regular', 1, 'B+'),
                                    ('US History', 'Regular', 1, 'A'), ('Spanish II', 'Regular', 1, 'B+'), ('Health', 'Regular', 0.5, 'A'),
                                    ('Personal Finance', 'Regular', 0.5, 'A')]),
         ('11th grade', '2024-25', [('American Literature', 'Honors', 1, 'A'), ('Algebra II', 'Regular', 1, 'B+'), ('Physics with lab', 'Regular', 1, 'B'),
                                    ('AP US Government', 'AP', 1, 'B+'), ('Spanish III', 'Regular', 1, 'A-'), ('Computer Science', 'Regular', 1, 'A')]),
         ('12th grade', '2025-26', [('British Literature', 'Regular', 1, 'A'), ('Pre-Calculus', 'Regular', 1, 'B+'), ('Environmental Science', 'Regular', 1, 'A-'),
                                    ('Economics (community college)', 'Dual enrollment', 1, 'A'), ('Music Appreciation', 'Regular', 1, 'A')])]


def stats(courses):
    cr = sum(c[2] for c in courses)
    u = sum(c[2] * GP[c[3]] for c in courses)
    w = sum(c[2] * (GP[c[3]] + (BONUS[c[1]] if GP[c[3]] > 0 else 0)) for c in courses)
    return cr, u, w


def fmt_cr(x):
    return ('%g' % x)


# ---------------- homeschool transcript ----------------

def transcript_page(c, filled):
    header(c, 'Official Homeschool Transcript' if not filled else 'Homeschool Transcript: filled example',
           'High school record of courses, credits and grades' if not filled else 'Fictional student for illustration. Replace every detail with your own.')
    y = H - 96
    info = [('Student name', 'Jordan A. Lee'), ('Date of birth', 'March 14, 2008'), ('Address', '214 Maple Ave, Springfield, USA'),
            ('School name', 'Lee Family Academy (home school)'), ('Parent / administrator', 'Dana Lee'), ('Graduation date', 'May 29, 2026')]
    for i, (k, v) in enumerate(info):
        x = 36 + (i % 2) * 272
        yy = y - (i // 2) * 20
        text(c, x, yy, k + ':', 7.5, 'NXBold', TEAL)
        c.setStrokeColor(LINE); c.line(x + 106, yy - 2, x + 262, yy - 2)
        if filled:
            text(c, x + 108, yy, v, 8, 'NX', TERRA)
    top = y - 70
    cols = [('Course', 128), ('Type', 46), ('Cr.', 24), ('Grade', 34)]
    tot = [0, 0, 0]
    for i, (yr, sy, courses) in enumerate(YEARS):
        x = 36 + (i % 2) * 272
        t = top - (i // 2) * 228
        text(c, x, t + 4, f'{yr}  ·  School year {sy if filled else "________"}', 8.5, 'NXBold', NAVY)
        data = [(n, ty if ty != 'Dual enrollment' else 'Dual', fmt_cr(cr), g) for n, ty, cr, g in courses] if filled else None
        bottom = table(c, x, t, cols, 8, row_h=17, data=data, body_size=7.2)
        if filled:
            cr, u, w = stats(courses); tot = [tot[0] + cr, tot[1] + u, tot[2] + w]
            text(c, x, bottom - 12, f'Year credits: {fmt_cr(cr)}    Year GPA: {u / cr:.2f} unweighted, {w / cr:.2f} weighted', 7.5, 'NX', TERRA)
        else:
            text(c, x, bottom - 12, 'Year credits: ______    Year GPA: ______ unweighted, ______ weighted', 7.5, 'NX', MUTED)
    sy = top - 2 * 228 - 8
    c.setFillColor(SOFT); c.setStrokeColor(LINE); c.roundRect(36, sy - 44, W - 72, 46, 5, fill=1, stroke=1)
    if filled:
        text(c, 46, sy - 16, f'Total credits: {fmt_cr(tot[0])}      Cumulative GPA: {tot[1] / tot[0]:.2f} unweighted (4.0 scale), {tot[2] / tot[0]:.2f} weighted', 9, 'NXBold', NAVY)
        text(c, 46, sy - 32, 'Test scores: SAT 1260 (October 2025)      Diploma awarded: May 29, 2026', 8, 'NX', TERRA)
    else:
        text(c, 46, sy - 16, 'Total credits: ______      Cumulative GPA: ______ unweighted (4.0 scale), ______ weighted', 9, 'NXBold', NAVY)
        text(c, 46, sy - 32, 'Test scores: ______________________      Diploma awarded: ______________', 8, 'NX', MUTED)
    text(c, 36, 70, 'Weighted GPA adds 0.5 for Honors and 1.0 for AP and dual enrollment courses. Grading scale on page 3.', 7, 'NX', MUTED)
    c.setStrokeColor(NAVY); c.line(36, 44, 250, 44); c.line(300, 44, 420, 44)
    text(c, 36, 34, 'Parent / administrator signature', 7, 'NX', MUTED); text(c, 300, 34, 'Date', 7, 'NX', MUTED)
    if filled:
        text(c, 40, 48, 'Dana Lee', 10, 'NXSerif', TERRA); text(c, 304, 48, 'June 2, 2026', 8, 'NX', TERRA)
    foot(c); c.showPage()


def transcript_pdf():
    c = new(OUT / 'homeschool-transcript-template.pdf', 'Homeschool Transcript Template | NexalyPlanner')
    transcript_page(c, False)
    transcript_page(c, True)
    header(c, 'Grading scale and credit guide', 'Print this page with the transcript so readers know how grades and credits were set')
    table(c, 36, H - 100, [('Letter', 60), ('Percent', 80), ('Grade points', 80), ('Honors', 60), ('AP / dual', 70)], len(GP), row_h=18,
          data=[(k, PCT[k], f'{v:.1f}', f'{v + 0.5:.1f}' if v else '0.0', f'{v + 1:.1f}' if v else '0.0') for k, v in GP.items()])
    y = H - 100 - 18 * (len(GP) + 1) - 24
    text(c, 36, y, 'How much work is one credit?', 11, 'NXSerif', NAVY); y -= 16
    for s in ['1 credit = a full-year course, commonly 120 to 180 hours of work (about 1 hour a day, 5 days a week, for 36 weeks).',
              '0.5 credit = a one-semester course, or a year-long course of about 60 to 90 hours (PE, health, electives).',
              'Lab sciences usually count lab time inside the same 1 credit.',
              'Many states and colleges expect about 22 to 26 total credits: 4 English, 3 to 4 math, 3 science, 3 to 4 social studies, plus electives and often 2 years of one foreign language.',
              'Check your state homeschool law and the admission pages of the colleges your student is applying to.']:
        y = wrap(c, 46, y, '• ' + s, W - 92, 8.5); y -= 3
    y -= 12
    text(c, 36, y, 'Credit hour log (optional)', 11, 'NXSerif', NAVY)
    table(c, 36, y - 8, [('Course', 190), ('Start', 70), ('End', 70), ('Hours logged', 80), ('Credit awarded', 90)], 8, row_h=18)
    foot(c); c.showPage()
    header(c, 'Course descriptions', 'Colleges often ask for a short description of each course. One block per course.')
    yy = H - 100
    for i in range(4):
        c.setFillColor(SOFT); c.setStrokeColor(LINE); c.roundRect(36, yy - 150, W - 72, 146, 5, fill=1, stroke=1)
        for j, lab in enumerate(['Course title and year', 'Credit and grade', 'Materials / curriculum used', 'What was covered and how work was assessed']):
            text(c, 46, yy - 18 - j * 32, lab, 7.5, 'NXBold', TEAL)
            c.setStrokeColor(LINE); c.line(46, yy - 32 - j * 32, W - 46, yy - 32 - j * 32)
        yy -= 160
    foot(c); c.showPage(); c.save()


def transcript_xlsx():
    wb = Workbook(); ws = wb.active; ws.title = 'Transcript'
    thin = Side(style='thin', color='C3D4CE'); bd = Border(left=thin, right=thin, top=thin, bottom=thin)
    hf = PatternFill('solid', fgColor='193D48'); soft = PatternFill('solid', fgColor='EEF4F2')
    ws['A1'] = 'Homeschool Transcript'; ws['A1'].font = Font(size=16, bold=True, color='193D48')
    ws['A2'] = 'Example data is fictional. Replace it with your own. Grey cells calculate automatically.'; ws['A2'].font = Font(italic=True, color='4C6068')
    labels = [('Student name', 'Jordan A. Lee'), ('Date of birth', '2008-03-14'), ('School name', 'Lee Family Academy (home school)'),
              ('Parent / administrator', 'Dana Lee'), ('Graduation date', '2026-05-29')]
    for i, (k, v) in enumerate(labels):
        ws.cell(row=3 + i, column=1, value=k).font = Font(bold=True, color='176D66'); ws.cell(row=3 + i, column=2, value=v)
    hr = 9
    heads = ['Grade level', 'School year', 'Course', 'Type', 'Credits', 'Grade', 'Grade points', 'Weighted points', 'Credit x points', 'Credit x weighted']
    for j, h in enumerate(heads, 1):
        c = ws.cell(row=hr, column=j, value=h); c.font = Font(bold=True, color='FFFFFF'); c.fill = hf; c.border = bd
        c.alignment = Alignment(wrap_text=True, vertical='center')
    r = hr + 1
    rows = [(yr, sy, n, ty, cr, g) for yr, sy, cs in YEARS for n, ty, cr, g in cs]
    rows += [('', '', '', '', None, '')] * 12
    first = r
    for yr, sy, n, ty, cr, g in rows:
        for j, v in enumerate([yr, sy, n, ty, cr, g], 1):
            ws.cell(row=r, column=j, value=v).border = bd
        ws.cell(row=r, column=7, value=f'=IF(F{r}="","",VLOOKUP(F{r},Scale!$A$2:$C$12,3,FALSE))')
        ws.cell(row=r, column=8, value=f'=IF(F{r}="","",IF(G{r}=0,0,G{r}+IFERROR(VLOOKUP(D{r},Scale!$E$2:$F$5,2,FALSE),0)))')
        ws.cell(row=r, column=9, value=f'=IF(OR(E{r}="",F{r}=""),"",E{r}*G{r})')
        ws.cell(row=r, column=10, value=f'=IF(OR(E{r}="",F{r}=""),"",E{r}*H{r})')
        for j in range(7, 11):
            ws.cell(row=r, column=j).fill = soft; ws.cell(row=r, column=j).border = bd
        r += 1
    last = r - 1
    gl = DataValidation(type='list', formula1='"9th grade,10th grade,11th grade,12th grade"', allow_blank=True)
    tv = DataValidation(type='list', formula1='"Regular,Honors,AP,Dual enrollment"', allow_blank=True)
    gv = DataValidation(type='list', formula1='"' + ','.join(GP) + '"', allow_blank=True)
    for dv, col in [(gl, 'A'), (tv, 'D'), (gv, 'F')]:
        ws.add_data_validation(dv); dv.add(f'{col}{first}:{col}{last}')
    s = last + 2
    ws.cell(row=s, column=1, value='Summary').font = Font(bold=True, size=12, color='193D48')
    for j, h in enumerate(['Grade level', 'Credits', 'Unweighted GPA', 'Weighted GPA'], 1):
        c = ws.cell(row=s + 1, column=j, value=h); c.font = Font(bold=True, color='FFFFFF'); c.fill = hf
    for i, yr in enumerate(['9th grade', '10th grade', '11th grade', '12th grade']):
        rr = s + 2 + i
        ws.cell(row=rr, column=1, value=yr)
        rng = lambda col: f'{col}${first}:{col}${last}'
        ws.cell(row=rr, column=2, value=f'=SUMIFS({rng("E")},{rng("A")},A{rr},{rng("F")},"<>")')
        ws.cell(row=rr, column=3, value=f'=IF(B{rr}=0,"",ROUND(SUMIF({rng("A")},A{rr},{rng("I")})/B{rr},2))')
        ws.cell(row=rr, column=4, value=f'=IF(B{rr}=0,"",ROUND(SUMIF({rng("A")},A{rr},{rng("J")})/B{rr},2))')
    rr = s + 6
    ws.cell(row=rr, column=1, value='Cumulative').font = Font(bold=True)
    ws.cell(row=rr, column=2, value=f'=SUM(B{s + 2}:B{s + 5})')
    ws.cell(row=rr, column=3, value=f'=IF(B{rr}=0,"",ROUND(SUM(I{first}:I{last})/B{rr},2))')
    ws.cell(row=rr, column=4, value=f'=IF(B{rr}=0,"",ROUND(SUM(J{first}:J{last})/B{rr},2))')
    for j in range(1, 5):
        ws.cell(row=rr, column=j).font = Font(bold=True)
    for col, wdt in zip('ABCDEFGHIJ', [13, 11, 30, 15, 8, 7, 11, 12, 11, 12]):
        ws.column_dimensions[col].width = wdt
    ws.freeze_panes = 'A10'
    sc = wb.create_sheet('Scale')
    for j, h in enumerate(['Letter', 'Percent', 'Grade points'], 1):
        sc.cell(row=1, column=j, value=h).font = Font(bold=True)
    for i, (k, v) in enumerate(GP.items(), 2):
        sc.cell(row=i, column=1, value=k); sc.cell(row=i, column=2, value=PCT[k]); sc.cell(row=i, column=3, value=v)
    sc.cell(row=1, column=5, value='Course type').font = Font(bold=True); sc.cell(row=1, column=6, value='Weighted bonus').font = Font(bold=True)
    for i, (k, v) in enumerate(BONUS.items(), 2):
        sc.cell(row=i, column=5, value=k); sc.cell(row=i, column=6, value=v)
    sc['A15'] = 'Edit the scale or bonuses to match the scale you print on the transcript.'
    sc.column_dimensions['A'].width = 10; sc.column_dimensions['B'].width = 12; sc.column_dimensions['E'].width = 18
    lg = wb.create_sheet('Hour log')
    for j, h in enumerate(['Course', 'Hours logged', 'Hours per credit', 'Credit earned'], 1):
        lg.cell(row=1, column=j, value=h).font = Font(bold=True)
    for i, (n, hrs) in enumerate([('Biology with lab', 152), ('Art I', 64)], 2):
        lg.cell(row=i, column=1, value=n); lg.cell(row=i, column=2, value=hrs)
    for i in range(2, 22):
        lg.cell(row=i, column=3, value=120)
        lg.cell(row=i, column=4, value=f'=IF(B{i}="","",MIN(1,FLOOR(B{i}/C{i}*2,1)/2))')
    lg['F1'] = '1 credit is commonly 120 to 180 hours. Change column C to the rule you use. Credit is rounded down to the nearest 0.5, up to 1.'
    lg.column_dimensions['A'].width = 24; lg.column_dimensions['B'].width = 13; lg.column_dimensions['C'].width = 15; lg.column_dimensions['D'].width = 13
    save_calculated(wb, XL / 'homeschool-transcript-template.xlsx')


def styled_doc():
    d = Document(); st = d.styles['Normal']; st.font.name = 'Calibri'; st.font.size = Pt(10.5)
    def h(t, lvl=1):
        p = d.add_heading(t, level=lvl)
        for r in p.runs:
            r.font.color.rgb = RGBColor(0x19, 0x3d, 0x48)
    def para(t, italic=False, bold=False):
        p = d.add_paragraph(); r = p.add_run(t); r.italic = italic; r.bold = bold; return p
    def tbl(rows):
        t = d.add_table(rows=len(rows), cols=len(rows[0])); t.style = 'Table Grid'
        for i, row in enumerate(rows):
            for j, v in enumerate(row):
                t.cell(i, j).text = v
                if i == 0:
                    for r in t.cell(i, j).paragraphs[0].runs:
                        r.bold = True
        d.add_paragraph()
    return d, h, para, tbl


def transcript_docx():
    d, h, para, tbl = styled_doc()
    h('Official Homeschool Transcript', 0)
    tbl([['Student name', '', 'Date of birth', ''], ['Address', '', 'Phone / email', ''], ['School name', '', 'Parent / administrator', ''],
         ['Date entered 9th grade', '', 'Graduation date', '']])
    for yr, _, _ in YEARS:
        h(f'{yr} · School year ________', 2)
        tbl([['Course', 'Type (Regular / Honors / AP / Dual)', 'Credits', 'Grade']] + [['', '', '', ''] for _ in range(7)] + [['Year total', '', '', 'GPA:']])
    h('Summary', 2)
    tbl([['Total credits', 'Cumulative GPA (unweighted)', 'Cumulative GPA (weighted)', 'Test scores'], ['', '', '', '']])
    h('Grading scale', 2)
    tbl([['Letter', 'Percent', 'Grade points']] + [[k, PCT[k], f'{v:.1f}'] for k, v in GP.items()])
    para('Weighted GPA: add 0.5 for Honors and 1.0 for AP and dual enrollment courses. 1 credit = a full-year course of about 120 to 180 hours.', italic=True)
    para('I certify that this transcript is an accurate record of the student\'s home school coursework.')
    para('Parent / administrator signature: ______________________________    Date: ______________')
    d.save(XL / 'homeschool-transcript-template.docx')


# ---------------- consignment agreement ----------------

CLAUSES = [
    ('1. Parties', 'This Consignment Agreement is between [SHOP NAME], located at [ADDRESS] ("Shop"), and [CONSIGNOR NAME], [ADDRESS, PHONE, EMAIL] ("Consignor"). Consignor account number: [#].'),
    ('2. Items', 'Consignor delivers the items listed in Schedule A to the Shop to sell on the Consignor\'s behalf. The Shop may decline any item. Schedule A records each item, its condition and the agreed starting price, and both parties initial it.'),
    ('3. Ownership', 'The Consignor keeps ownership (title) of each item until it is sold. The Shop acts as the Consignor\'s selling agent and does not buy the items.'),
    ('4. Consignment period', 'Each item is offered for sale for [90] days from the intake date on Schedule A ("Consignment Period").'),
    ('5. Pricing and markdowns', 'The Shop sells at the starting price on Schedule A. If an item has not sold, the Shop may reduce the price by [20]% after [30] days and by [40]% after [60] days. Any other price change needs the Consignor\'s approval.'),
    ('6. Commission split', 'When an item sells, the Consignor receives [50]% of the sale price before sales tax and the Shop keeps [50]% as its commission. Sales tax is collected and paid by the Shop and is not part of the split. [Optional: a one-time intake fee of $____ per item.]'),
    ('7. Payment', 'The Shop pays the Consignor by [the 15th] of each month for items sold in the previous month, by [check / bank transfer / store credit], with a statement listing each item sold, its sale price and the Consignor\'s share. Balances under $[10] roll over to the next month.'),
    ('8. Unsold items', 'At the end of the Consignment Period the Consignor may collect unsold items within [7] days. Items not collected by then will be [donated to charity / become the property of the Shop], unless the parties agree in writing to extend the period. The Shop will notify the Consignor by [email / text] before the period ends.'),
    ('9. Care, loss and damage', 'The Shop will take reasonable care of the items. If an item is lost, stolen or damaged while in the Shop\'s care, the Shop will pay the Consignor [the Consignor\'s share of the current price / $____]. The Shop is not responsible for normal wear from handling and display. [The Shop does / does not insure consigned items.]'),
    ('10. Consignor promises', 'The Consignor confirms that they own each item, have the right to sell it, that it is not stolen, recalled or counterfeit, and that there are no liens on it.'),
    ('11. Returns by buyers', 'If a buyer returns an item under the Shop\'s return policy, the sale is cancelled, any share already paid is deducted from the next payment, and the item returns to the sales floor for the rest of its period.'),
    ('12. Ending the agreement', 'Either party may end this agreement with [14] days\' written notice. The Consignor then collects unsold items and is paid for items already sold at the next regular payment date.'),
    ('13. Governing law', 'This agreement is governed by the laws of the State of [STATE]. If any part is found invalid, the rest stays in effect. This is the whole agreement between the parties; changes must be in writing and signed by both.'),
]
SCHED = ['Item #', 'Description', 'Brand / size', 'Condition', 'Start price', 'Intake date', 'Sold date', 'Sale price', 'Consignor share']


def consignment_docx():
    d, h, para, tbl = styled_doc()
    h('Consignment Agreement', 0)
    para('Template only, not legal advice. Fill in every [bracket], delete options that do not apply, and have a lawyer review it for your state.', italic=True)
    para('Date: ______________', bold=True)
    for t, body in CLAUSES:
        h(t, 2); para(body)
    h('Signatures', 2)
    tbl([['', 'Shop', 'Consignor'], ['Name', '', ''], ['Signature', '', ''], ['Date', '', '']])
    d.add_page_break()
    h('Schedule A: consigned items', 1)
    para('Consignor: ____________________   Account #: ________   Consignment period: ______ days   Split: ____% consignor / ____% shop')
    tbl([SCHED] + [[''] * len(SCHED) for _ in range(12)])
    para('Consignor initials: ______   Shop initials: ______')
    d.save(XL / 'consignment-agreement-template.docx')


def consignment_pdf():
    c = new(OUT / 'consignment-agreement-template.pdf', 'Consignment Agreement Template | NexalyPlanner')
    header(c, 'Consignment Agreement', 'Template only, not legal advice. Fill in every [bracket] and have it reviewed for your state.')
    y = H - 96
    text(c, 36, y, 'Date: ________________', 9, 'NXBold', NAVY); y -= 18
    for t, body in CLAUSES:
        if y < 90:
            foot(c); c.showPage(); header(c, 'Consignment Agreement (continued)'); y = H - 96
        text(c, 36, y, t, 9.5, 'NXBold', TEAL); y -= 13
        y = wrap(c, 36, y, body, W - 72, 8.4, lead=11); y -= 6
    if y < 100:
        foot(c); c.showPage(); header(c, 'Consignment Agreement (continued)'); y = H - 96
    text(c, 36, y, 'Signatures', 9.5, 'NXBold', TEAL); y -= 20
    for i, who in enumerate(['Shop', 'Consignor']):
        x = 36 + i * 272
        for j, lab in enumerate(['Name', 'Signature', 'Date']):
            c.setStrokeColor(NAVY); c.line(x + 60, y - j * 20, x + 250, y - j * 20)
            text(c, x, y - j * 20 + 2, f'{who} {lab.lower()}' if j == 0 else lab, 7.5, 'NX', MUTED)
    foot(c); c.showPage()
    from reportlab.lib.pagesizes import landscape, letter
    LW, LH = landscape(letter)
    c.setPageSize((LW, LH))
    header(c, 'Schedule A: consigned items', 'Consignor: ________________   Account #: ______   Period: ____ days   Split: ____% consignor / ____% shop', w=LW, h=LH)
    cols = list(zip(SCHED, [44, 170, 90, 70, 64, 66, 64, 64, 78]))
    table(c, 36, LH - 96, cols, 14, row_h=22)
    text(c, 36, 44, 'Consignor initials: ________      Shop initials: ________', 9, 'NX', NAVY)
    foot(c, w=LW); c.showPage()
    header(c, 'Filled example: Schedule A and first payout', 'Fictional consignor, 50/50 split, 90-day period, markdowns of 20% at 30 days and 40% at 60 days', w=LW, h=LH)
    data = [('1', 'Wool coat, camel', 'J.Crew / M', 'Like new', '$90.00', 'Jan 4', 'Jan 19', '$90.00', '$45.00'),
            ('2', 'Leather ankle boots', 'Frye / 8', 'Good', '$120.00', 'Jan 4', 'Feb 9', '$96.00', '$48.00'),
            ('3', 'Silk scarf', 'Unbranded', 'Excellent', '$24.00', 'Jan 4', '', '', ''),
            ('4', 'Denim jacket', "Levi's / L", 'Good', '$45.00', 'Jan 4', 'Jan 27', '$45.00', '$22.50'),
            ('5', 'Crossbody bag', 'Coach', 'Good', '$110.00', 'Jan 4', 'Mar 8', '$66.00', '$33.00')]
    table(c, 36, LH - 96, cols, 6, row_h=22, data=data)
    y = LH - 96 - 22 * 7 - 24
    for s in ['January sales (paid by Feb 15): coat $45.00 + denim jacket $22.50 = $67.50 to the consignor.',
              'Boots sold Feb 9 after the 30-day markdown ($120 x 0.8 = $96): $48.00, paid by Mar 15.',
              'Bag sold Mar 8 after the 60-day markdown ($110 x 0.6 = $66): $33.00, paid by Apr 15.',
              'Scarf unsold at day 90 (Apr 4): consignor notified Mar 28 and collects it by Apr 11, or it is donated.',
              'Total paid to the consignor: $148.50 on $297.00 of sales. Sales tax is collected by the shop on top of these prices.']:
        y = wrap(c, 46, y, '• ' + s, LW - 92, 9); y -= 4
    foot(c, w=LW); c.showPage(); c.save()


# ---------------- SMART objectives handout (goal planning worksheet update) ----------------

def smart_handout():
    c = new(OUT / 'smart-objectives-handout.pdf', 'SMART Objectives Handout | NexalyPlanner')
    header(c, 'SMART objectives handout', 'Turn one goal into objectives you can measure. Print one per person or team.')
    rows = [('S', 'Specific', 'What exactly will change, and for whom?', 'Reduce late customer orders'),
            ('M', 'Measurable', 'Which number, from what baseline to what target?', 'From 12% to 5% of orders shipped late'),
            ('A', 'Achievable', 'What actions, people and time make it realistic?', 'Pack orders by 2 pm; second packer on Mondays'),
            ('R', 'Relevant', 'Which bigger goal does it serve?', 'Keep repeat customers and 4.8-star reviews'),
            ('T', 'Time-bound', 'By when, and when do you check progress?', 'By March 31, checked every Friday')]
    table(c, 36, H - 100, [('', 24), ('Letter', 76), ('Ask', 220), ('Example', 220)], len(rows), row_h=30,
          data=[(a, b, cq, d) for a, b, cq, d in rows], body_size=8)
    y = H - 100 - 30 * 6 - 26
    text(c, 36, y, 'Goal, objective or action?', 11, 'NXSerif', NAVY); y -= 16
    for t in ['Goal: the broad result you want (keep more repeat customers).',
              'Objective: a SMART step toward the goal (late orders from 12% to 5% by March 31).',
              'Action: the work you do each week to meet the objective (pack by 2 pm; add a Monday packer).']:
        y = wrap(c, 46, y, '• ' + t, W - 92, 9); y -= 3
    y -= 14
    text(c, 36, y, 'Write your own', 11, 'NXSerif', NAVY); y -= 10
    labels = ['Goal', 'Objective 1 (SMART)', 'Baseline  ->  target  ->  deadline', 'Weekly actions', 'Objective 2 (SMART)', 'Check day and who reviews']
    for lab in labels:
        c.setFillColor(SOFT); c.setStrokeColor(LINE); c.roundRect(36, y - 42, W - 72, 38, 5, fill=1, stroke=1)
        text(c, 46, y - 16, lab, 8, 'NXBold', TEAL); y -= 46
    foot(c); c.showPage(); c.save()


if __name__ == '__main__':
    transcript_pdf(); transcript_xlsx(); transcript_docx(); consignment_docx(); consignment_pdf(); smart_handout()
