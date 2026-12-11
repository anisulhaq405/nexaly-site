"""Build the free budget proposal template: Excel (blank + filled example) and a printable PDF."""
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'downloads'
# (category, item, qty, unit, unit_cost, periods, justification)
EXAMPLE = [
    ('Personnel', 'Part-time delivery driver', 20, 'hours/week', 18, 26, '20 h a week for 26 weeks at $18/h'),
    ('Personnel', 'Owner coordination time', 3, 'hours/week', 25, 26, 'Routes, customer messages, weekly review'),
    ('Equipment', 'Used cargo e-bike', 1, 'each', 3200, 1, 'Quote from local dealer, 12-month warranty'),
    ('Equipment', 'Insulated delivery boxes', 4, 'each', 85, 1, 'Keeps cakes at safe temperature'),
    ('Software', 'Delivery scheduling app', 1, 'month', 49, 6, 'Monthly plan, cancel any time'),
    ('Marketing', 'Flyers and local social ads', 1, 'campaign', 1200, 1, 'Launch month and month 3'),
    ('Insurance', 'Delivery insurance rider', 1, 'policy', 600, 1, 'Broker quote for 6 months'),
]
HEAD = ['Category', 'Line item', 'Qty', 'Unit', 'Unit cost (USD)', 'Periods', 'Total (USD)', 'Justification']
thin = Side(style='thin', color='C3D4CE')
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)


def sheet(ws, rows, title, filled):
    ws['A1'] = title; ws['A1'].font = Font(bold=True, size=14, color='193D48')
    ws['A2'] = 'Project:'; ws['B2'] = 'Bakery local delivery pilot (fictional example)' if filled else ''
    ws['A3'] = 'Period:'; ws['B3'] = 'Jan 4 – Jul 2, 2027 (26 weeks)' if filled else ''
    ws['A4'] = 'Prepared by / for:'; ws['B4'] = 'Owner, for bank line-of-credit review' if filled else ''
    for i, h in enumerate(HEAD, 1):
        c = ws.cell(row=6, column=i, value=h); c.font = Font(bold=True, color='176D66'); c.fill = PatternFill('solid', fgColor='E6F0ED'); c.border = BOX
    n = max(len(rows), 15)
    for r in range(n):
        row = 7 + r
        data = rows[r] if r < len(rows) else ('', '', None, '', None, None, '')
        for col, v in zip([1, 2, 3, 4, 5, 6, 8], data):
            c = ws.cell(row=row, column=col, value=v); c.border = BOX
            if col in (3, 4, 5, 6) and not filled: c.fill = PatternFill('solid', fgColor='FFF7D6')
        f = ws.cell(row=row, column=7, value=f'=IF(OR(C{row}="",E{row}=""),"",C{row}*E{row}*IF(F{row}="",1,F{row}))')
        f.number_format = '#,##0.00'; f.border = BOX; ws.cell(row=row, column=5).number_format = '#,##0.00'
    last = 6 + n
    ws.cell(row=last + 2, column=6, value='Direct cost subtotal').font = Font(bold=True)
    ws.cell(row=last + 2, column=7, value=f'=SUM(G7:G{last})').number_format = '#,##0.00'
    ws.cell(row=last + 3, column=5, value='Contingency %'); ws.cell(row=last + 3, column=6, value=0.10 if filled else None).number_format = '0%'
    ws.cell(row=last + 3, column=7, value=f'=G{last + 2}*F{last + 3}').number_format = '#,##0.00'
    ws.cell(row=last + 4, column=6, value='Total request').font = Font(bold=True)
    t = ws.cell(row=last + 4, column=7, value=f'=G{last + 2}+G{last + 3}'); t.number_format = '#,##0.00'; t.font = Font(bold=True)
    ws.cell(row=last + 6, column=1, value='Summary by category').font = Font(bold=True, color='176D66')
    for i, cat in enumerate(['Personnel', 'Equipment', 'Software', 'Marketing', 'Insurance', 'Other']):
        ws.cell(row=last + 7 + i, column=1, value=cat)
        ws.cell(row=last + 7 + i, column=2, value=f'=SUMIF(A7:A{last},A{last + 7 + i},G7:G{last})').number_format = '#,##0.00'
    for i, wdt in enumerate([14, 30, 7, 12, 15, 9, 14, 46], 1):
        ws.column_dimensions[get_column_letter(i)].width = wdt


def xlsx():
    wb = Workbook(); ins = wb.active; ins.title = 'Instructions'
    for i, t in enumerate([
        'Budget proposal template – NexalyPlanner (free)',
        '1. Fill in project, period and who the proposal is for at the top of the Blank sheet.',
        '2. Add one row per cost: quantity x unit cost x periods (weeks, months). Yellow cells are inputs.',
        '3. Write a one-line justification for every row: the quote, rate or assumption behind it.',
        '4. Enter a contingency % that matches how uncertain the estimates are; the example uses 10%.',
        '5. Totals and the category summary calculate automatically. Do not overwrite the formulas in column G.',
        'For US federal grants, check the funder’s rules on indirect costs (2 CFR 200.414) before adding overhead.',
    ], 1):
        ins.cell(row=i, column=1, value=t).font = Font(bold=(i == 1), size=13 if i == 1 else 11)
    ins.column_dimensions['A'].width = 110
    sheet(wb.create_sheet('Blank'), [], 'Budget proposal', False)
    sheet(wb.create_sheet('Filled example'), EXAMPLE, 'Budget proposal – filled example (fictional)', True)
    wb.save(OUT / 'budget-proposal-template.xlsx')


def pdf():
    pdfmetrics.registerFont(TTFont('NX', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
    pdfmetrics.registerFont(TTFont('NXBold', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
    st = getSampleStyleSheet()
    st.add(ParagraphStyle(name='T', fontName='NXBold', fontSize=20, leading=24, textColor=HexColor('#193d48'), spaceAfter=8))
    st.add(ParagraphStyle(name='B', fontName='NX', fontSize=9.5, leading=13, spaceAfter=5))
    st.add(ParagraphStyle(name='S', fontName='NX', fontSize=8, leading=10))
    st.add(ParagraphStyle(name='H', fontName='NXBold', fontSize=11, leading=14, textColor=HexColor('#176d66'), spaceBefore=8, spaceAfter=4))
    p = lambda s, k='B': Paragraph(s, st[k])
    grid = TableStyle([('GRID', (0, 0), (-1, -1), .5, HexColor('#c3d4ce')), ('BACKGROUND', (0, 0), (-1, 0), HexColor('#e6f0ed')), ('VALIGN', (0, 0), (-1, -1), 'TOP'), ('LEFTPADDING', (0, 0), (-1, -1), 5)])

    def footer(c, doc):
        c.setStrokeColor(HexColor('#bfd1ce')); c.line(36, 34, 576, 34); c.setFont('NX', 7.5); c.setFillColor(HexColor('#4c6068'))
        c.drawString(36, 22, 'nexalyplanner.com/tools/budget-proposal-template/'); c.drawRightString(576, 22, f'{doc.page} / 3 · Updated Dec 11, 2026')
    s = [p('NEXALYPLANNER / FREE TEMPLATE', 'S'), Spacer(1, 8), p('Budget proposal', 'T'),
         p('Project: ______________________________________   Period: ____________________'),
         p('Prepared by: __________________   For: __________________   Date: ____________'), p('1. Purpose and expected result', 'H')]
    s += [p('_' * 98) for _ in range(3)]
    s += [p('2. Cost breakdown', 'H')]
    rows = [[p(h, 'S') for h in ['Category', 'Line item', 'Qty × unit cost × periods', 'Total', 'Justification']]] + [[''] * 5 for _ in range(10)]
    t = Table(rows, colWidths=[70, 120, 110, 60, 180], rowHeights=[20] + [22] * 10); t.setStyle(grid); s += [t, Spacer(1, 6)]
    s += [p('Direct subtotal: ____________   Contingency ____ %: ____________   <b>Total request: ____________</b>')]
    s += [p('3. Timeline and when money is needed', 'H'), p('_' * 98), p('_' * 98), p('4. Approval', 'H'),
          p('Approved by: ______________________   Signature: ______________________   Date: ____________'), PageBreak()]
    s += [p('NEXALYPLANNER / FILLED EXAMPLE', 'S'), Spacer(1, 8), p('Budget proposal: bakery delivery pilot', 'T'),
          p('Fictional example. A bakery asks for funding to test local delivery for 26 weeks (Jan 4 – Jul 2, 2027).'), p('Cost breakdown', 'H')]
    rows = [[p(h, 'S') for h in ['Category', 'Line item', 'Calculation', 'Total (USD)', 'Justification']]]
    sub = 0
    for cat, item, q, unit, uc, per, why in EXAMPLE:
        tot = q * uc * per; sub += tot
        calc = f'{q} × ${uc:,} × {per}' if per > 1 else f'{q} × ${uc:,}'
        rows.append([p(cat, 'S'), p(item, 'S'), p(calc, 'S'), p(f'${tot:,.2f}', 'S'), p(why, 'S')])
    cont = round(sub * 0.10, 2)
    rows += [[p('', 'S'), p('<b>Direct subtotal</b>', 'S'), p('', 'S'), p(f'<b>${sub:,.2f}</b>', 'S'), p('', 'S')],
             [p('', 'S'), p('Contingency 10%', 'S'), p(f'10% × ${sub:,.0f}', 'S'), p(f'${cont:,.2f}', 'S'), p('Estimates are quotes; fuel and repairs vary', 'S')],
             [p('', 'S'), p('<b>Total request</b>', 'S'), p('', 'S'), p(f'<b>${sub + cont:,.2f}</b>', 'S'), p('', 'S')]]
    t = Table(rows, colWidths=[62, 120, 92, 70, 196]); t.setStyle(grid); s += [t]
    s += [p('Expected result', 'H'), p('Target 40 delivery orders a week at an average $32 = $1,280 a week, or $33,280 over 26 weeks. At the bakery’s 55% gross margin that is $18,304 of gross profit, slightly above the $18,638.40 request, and the e-bike and boxes stay with the business after the pilot.'),
          PageBreak(), p('Timeline and when the money is needed', 'H')]
    rows = [[p(h, 'S') for h in ['Month', 'Main costs', 'Cash needed']]]
    eq = 3200 + 340
    wk = (20 * 18 + 3 * 25)
    for m, weeks, extra, label in [(1, 4, eq + 600 + 600, 'E-bike, boxes, insurance, first ads'), (2, 4, 0, 'Wages, app'), (3, 5, 600, 'Wages, app, second ads'), (4, 4, 0, 'Wages, app'), (5, 4, 0, 'Wages, app'), (6, 5, 0, 'Wages, app')]:
        rows.append([p(f'Month {m} ({weeks} weeks)', 'S'), p(label, 'S'), p(f'${weeks * wk + 49 + extra:,.2f}', 'S')])
    t = Table(rows, colWidths=[120, 260, 100]); t.setStyle(grid)
    s += [t, Spacer(1, 6), p('The six months add up to the direct subtotal (the 10% contingency is held back and only drawn if needed). Use the Excel template to change the numbers; totals recalculate.', 'S'),
          p('Review checklist', 'H')]
    for line in ['Every line has a quote, rate or stated assumption.', 'Quantities × unit costs × periods match the totals.', 'Contingency is separate and explained.', 'The expected result uses the same period as the costs.', 'For grants: indirect costs follow the funder’s rules (US federal: 2 CFR 200.414).']:
        s.append(p('[  ] ' + line))
    SimpleDocTemplate(str(OUT / 'budget-proposal-template.pdf'), pagesize=(612, 792), leftMargin=36, rightMargin=36, topMargin=36, bottomMargin=48,
                      title='Budget Proposal Template', author='NexalyPlanner').build(s, onFirstPage=footer, onLaterPages=footer)
    return sub, cont


if __name__ == '__main__':
    xlsx(); print(pdf())
