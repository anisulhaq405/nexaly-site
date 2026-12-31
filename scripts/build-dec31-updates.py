"""Downloads for the 31 Dec 2026 page updates:
- downloads/staffing-matrix-one-page.pdf     : one-page printable staffing matrix (roles x shifts) with a filled example
- downloads/market-analysis-template.docx    : Word template for the market analysis section of a business plan
- assets/downloads/ar-aging-report-sample.pdf: printable sample AR aging report (detail + summary + how to read)
Usage: python3 scripts/build-dec31-updates.py
"""
import importlib.util
from pathlib import Path

from docx import Document
from docx.shared import Pt, RGBColor
from reportlab.lib.colors import white
from reportlab.lib.pagesizes import landscape, letter

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('p22', ROOT / 'scripts/build-dec22-printables.py')
p22 = importlib.util.module_from_spec(spec); spec.loader.exec_module(p22)
new, foot, header, text, wrap, table = p22.new, p22.foot, p22.header, p22.text, p22.wrap, p22.table
NAVY, TEAL, MUTED = p22.NAVY, p22.TEAL, p22.MUTED
OUT, XL = p22.OUT, p22.XL


def staffing_pdf():
    W, H = landscape(letter)
    c = new(XL / 'staffing-matrix-one-page.pdf', 'One-Page Staffing Matrix | NexalyPlanner', size=(W, H))
    header(c, 'Staffing matrix (one page)', 'Week of: __________   Location: __________   Prepared by: __________', w=W, h=H)
    cols = [('Role / skill', 120)] + [(d, 60) for d in ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']] + [('Need', 56), ('Have', 56), ('Gap', 56)]
    shifts = ['Morning', 'Afternoon', 'Evening']
    data = []
    for s in shifts:
        for _ in range(3):
            data.append([f'{s}: ________'] + [''] * 10)
    table(c, 30, H - 92, cols, len(data), row_h=22, data=data, body_size=8)
    text(c, 30, 262, 'EXAMPLE (small cafe, staff counts per shift)', 8, 'NXBold', TEAL)
    ex = [['Morning: barista', '2', '2', '2', '2', '2', '3', '3', '16', '14', '-2'], ['Afternoon: barista', '1', '1', '1', '1', '2', '2', '2', '10', '10', '0'],
          ['Morning: kitchen', '1', '1', '1', '1', '1', '2', '2', '9', '9', '0']]
    table(c, 30, 252, cols, len(ex), row_h=18, data=ex, body_size=8)
    wrap(c, 30, 160, 'How to use: write the number of people each shift needs in the day columns, total the week in Need, count who is scheduled in Have, and Gap = Have - Need. '
         'Read gaps by role first: a cashier cannot always cover a barista shift.', W - 60, 8, color=MUTED)
    foot(c, w=W); c.showPage(); c.save()


def market_docx():
    d = Document()
    st = d.styles['Normal']; st.font.name = 'Calibri'; st.font.size = Pt(11)
    def h(t, lvl=1):
        p = d.add_heading(t, level=lvl)
        for r in p.runs:
            r.font.color.rgb = RGBColor(0x19, 0x3d, 0x48)
    def para(t, italic=False):
        p = d.add_paragraph(); r = p.add_run(t); r.italic = italic; return p
    def tbl(rows):
        t = d.add_table(rows=len(rows), cols=len(rows[0])); t.style = 'Table Grid'
        for i, row in enumerate(rows):
            for j, v in enumerate(row):
                t.cell(i, j).text = v
                if i == 0:
                    for r in t.cell(i, j).paragraphs[0].runs:
                        r.bold = True
        d.add_paragraph()
    h('Market Analysis', 0)
    para('Business name: ____________________   Date: ____________   Prepared by: ____________')
    para('Replace the grey guidance text in each section. Keep a source and a date for every number.', italic=True)
    h('1. Market definition')
    para('Who buys, what problem they solve with your product, and where (city, region, online). One or two sentences.', italic=True)
    para('_' * 90)
    h('2. Target customer')
    tbl([['Question', 'Your answer'], ['Who decides to buy?', ''], ['What do they buy today instead?', ''], ['How often do they buy?', ''], ['What do they spend per purchase?', ''], ['Where do they look for suppliers?', '']])
    h('3. Market size (TAM, SAM, SOM)')
    tbl([['Level', 'Definition', 'Calculation', 'Value', 'Source and date'], ['TAM', 'Everyone who could buy this type of product', '', '', ''],
         ['SAM', 'The part you can reach with your model and location', '', '', ''], ['SOM', 'What you can realistically win in year 1 to 3', '', '', '']])
    para('Tip: build SOM bottom-up (customers you can reach x conversion rate x purchases per year x average sale), not as a percentage of TAM.', italic=True)
    h('4. Market trends')
    tbl([['Trend', 'Evidence (source, date)', 'Effect on your business'], ['', '', ''], ['', '', ''], ['', '', '']])
    h('5. Competitive analysis')
    tbl([['Competitor', 'Offer', 'Price', 'Strength', 'Weakness', 'How you differ'], ['', '', '', '', '', ''], ['', '', '', '', '', ''], ['', '', '', '', '', '']])
    h('6. Sales assumption')
    para('Year 1 customers: ______  x  average sale: $______  x  purchases per customer: ______  =  year 1 revenue: $______')
    para('How you will test this before spending heavily (pilot, pre-orders, quotes):', italic=True)
    para('_' * 90)
    h('7. Sources')
    tbl([['#', 'Source', 'Date checked', 'What it supports'], ['1', '', '', ''], ['2', '', '', ''], ['3', '', '', '']])
    para('Free template from nexalyplanner.com/journal/business-plan-market-analysis/', italic=True)
    d.core_properties.title = 'Market Analysis Template | NexalyPlanner'; d.core_properties.author = 'NexalyPlanner'
    d.save(XL / 'market-analysis-template.docx')


def ar_pdf():
    W, H = letter
    c = new(OUT / 'ar-aging-report-sample.pdf', 'Sample AR Aging Report | NexalyPlanner')
    header(c, 'Accounts receivable aging report (sample)', 'Report date: November 27, 2026 · Fictional customers and invoices')
    text(c, 36, H - 100, 'DETAIL BY INVOICE', 8, 'NXBold', TEAL)
    cols = [('Customer', 70), ('Invoice', 60), ('Due date', 72), ('Days overdue', 70), ('Current', 50), ('1-30', 44), ('31-60', 44), ('61-90', 44), ('91+', 44)]
    rows = [['North', 'N-100', 'Nov 27, 2026', '0', '$600', '', '', '', ''], ['East', 'E-101', 'Oct 28, 2026', '30', '', '$750', '', '', ''],
            ['East', 'E-102', 'Oct 27, 2026', '31', '', '', '$400', '', ''], ['South', 'S-104', 'Sep 27, 2026', '61', '', '', '', '$210', ''],
            ['West', 'W-103', 'Aug 28, 2026', '91', '', '', '', '', '$250'], ['Total', '', '', '', '$600', '$750', '$400', '$210', '$250']]
    table(c, 36, H - 108, cols, len(rows), row_h=20, data=rows, body_size=8.5)
    y = H - 108 - 20 * 7 - 30
    text(c, 36, y, 'SUMMARY BY CUSTOMER', 8, 'NXBold', TEAL)
    cols2 = [('Customer', 100), ('Current', 64), ('1-30', 64), ('31-60', 64), ('61-90', 64), ('91+', 64), ('Total', 78)]
    rows2 = [['North', '$600', '', '', '', '', '$600'], ['East', '', '$750', '$400', '', '', '$1,150'], ['South', '', '', '', '$210', '', '$210'],
             ['West', '', '', '', '', '$250', '$250'], ['Total', '$600', '$750', '$400', '$210', '$250', '$2,210'], ['% of total', '27%', '34%', '18%', '10%', '11%', '100%']]
    table(c, 36, y - 8, cols2, len(rows2), row_h=20, data=rows2, body_size=8.5)
    y = y - 8 - 20 * 7 - 30
    text(c, 36, y, 'HOW TO READ IT', 8, 'NXBold', TEAL); y -= 16
    for line in ['Days overdue = report date minus due date. 0 or less goes in Current.',
                 'Read the oldest bucket first: West has $250 over 90 days, the hardest money to collect. Call this week.',
                 'Look for customers spread over several buckets: East has invoices in 1-30 and 31-60, a sign of slow paying.',
                 'Watch the share over 60 days: here $460 of $2,210, or 21%. A rising share means collections are slipping.',
                 'Run the report on the same day each week or month so the buckets can be compared.']:
        y = wrap(c, 46, y, '- ' + line, W - 92, 9) - 6
    foot(c); c.showPage(); c.save()


if __name__ == '__main__':
    staffing_pdf(); market_docx(); ar_pdf()
