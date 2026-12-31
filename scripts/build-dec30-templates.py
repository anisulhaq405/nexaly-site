"""Dec 30 2026 downloads: customer order form (Word) and ecommerce business plan template (Word + PDF via soffice).
Usage: python3 scripts/build-dec30-templates.py
"""
import subprocess
from pathlib import Path
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_ORIENT
from docx.shared import Pt, RGBColor, Inches
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[1]
NAVY = RGBColor(0x19, 0x3D, 0x48)


def shade(cell, hexcolor):
    tcPr = cell._tc.get_or_add_tcPr(); sh = OxmlElement('w:shd')
    sh.set(qn('w:val'), 'clear'); sh.set(qn('w:color'), 'auto'); sh.set(qn('w:fill'), hexcolor); tcPr.append(sh)


def base(landscape=False):
    doc = Document(); st = doc.styles['Normal']; st.font.name = 'Calibri'; st.font.size = Pt(10.5)
    s = doc.sections[0]
    if landscape:
        s.orientation = WD_ORIENT.LANDSCAPE; s.page_width, s.page_height = s.page_height, s.page_width
    for side in ('left_margin', 'right_margin', 'top_margin', 'bottom_margin'): setattr(s, side, Inches(0.6))
    return doc


def h(doc, text, size=20):
    p = doc.add_paragraph(); r = p.add_run(text); r.bold = True; r.font.size = Pt(size); r.font.color.rgb = NAVY
    return p


def table(doc, header, rows, widths=None):
    t = doc.add_table(rows=1, cols=len(header)); t.style = 'Table Grid'
    for i, x in enumerate(header):
        c = t.rows[0].cells[i]; c.text = ''; r = c.paragraphs[0].add_run(x); r.bold = True; r.font.color.rgb = RGBColor(255, 255, 255)
        shade(c, '193D48')
    for row in rows:
        cells = t.add_row().cells
        for i, x in enumerate(row): cells[i].text = str(x)
    if widths:
        for row in t.rows:
            for i, w in enumerate(widths): row.cells[i].width = Inches(w)
    return t


def order_form(path):
    doc = base(landscape=True)
    h(doc, 'Customer Order Form')
    doc.add_paragraph('Business name: ______________________________    Phone / email: ______________________________    Order no.: __________')
    table(doc, ['Customer name', 'Phone', 'Email', 'Order date', 'Needed by', 'Pickup or delivery'], [[''] * 6, [''] * 6][:1],
          [2.0, 1.4, 2.0, 1.2, 1.2, 1.9])
    doc.add_paragraph('Delivery address / pickup notes: ____________________________________________________________________________________')
    table(doc, ['#', 'Item or SKU', 'Size / color / flavor', 'Qty', 'Unit price', 'Line total', 'Notes'],
          [[str(i), '', '', '', '', '', ''] for i in range(1, 11)], [0.4, 2.3, 1.8, 0.6, 1.0, 1.1, 2.5])
    doc.add_paragraph()
    table(doc, ['Subtotal', 'Discount', 'Delivery fee', 'Sales tax', 'Order total', 'Deposit paid', 'Balance due'], [[''] * 7],
          [1.3] * 7)
    doc.add_paragraph('Payment method:  ☐ Cash  ☐ Card  ☐ Bank transfer  ☐ Other ________     Deposit date: __________')
    doc.add_paragraph('Order terms (changes, cancellations, refunds): ______________________________________________________________')
    doc.add_paragraph('Customer signature: ______________________   Date: __________      Taken by: ______________________')
    p = doc.add_paragraph('Free template from nexalyplanner.com'); p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.runs[0].font.size = Pt(8); p.runs[0].font.color.rgb = RGBColor(0x4C, 0x60, 0x68)
    doc.save(path)


ECOM_SECTIONS = [
    ('1. Executive summary', 'One paragraph: what you sell, to whom, through which channels, the year-one revenue and profit target, and any funding you need.'),
    ('2. Company description', 'Legal structure, owner(s), where the business operates, and why you started it.'),
    ('3. Products and sourcing', 'Product range, price points, suppliers or manufacturing, minimum order quantities and lead times.'),
    ('4. Market analysis', 'Target customer, market size estimate, three to five competitors with prices, and your gap.'),
    ('5. Sales channels', 'Own store, marketplaces, social selling, wholesale. Fees for each channel.'),
    ('6. Marketing plan', 'How customers find you: search, social, email, ads, partnerships. Budget and target cost per order.'),
    ('7. Operations and fulfillment', 'Storage, picking and packing, carriers, shipping times, returns process, customer service hours.'),
    ('8. Unit economics', 'Average order value, product cost, shipping, payment and platform fees, contribution per order, customer acquisition cost.'),
    ('9. Financial plan', 'Startup costs, 12-month sales and profit forecast, cash flow, break-even point.'),
    ('10. Funding request (if any)', 'Amount, what it pays for, and how it will be repaid.'),
]


def ecommerce(path):
    doc = base()
    h(doc, 'Ecommerce Business Plan Template', 22)
    doc.add_paragraph('Business name: ______________________   Prepared by: ______________________   Date: __________')
    doc.add_paragraph('Replace the guidance under each heading with your own answers. Delete the guidance text when you finish.').runs[0].italic = True
    for title, guide in ECOM_SECTIONS:
        h(doc, title, 14)
        doc.add_paragraph(guide)
        for _ in range(3): doc.add_paragraph('_' * 95)
        if title.startswith('8.'):
            table(doc, ['Per order', 'Amount'], [['Average order value', ''], ['Product cost', ''], ['Packaging', ''], ['Shipping paid by you', ''],
                                                 ['Payment and platform fees', ''], ['Contribution per order', ''], ['Customer acquisition cost', ''],
                                                 ['Profit per first order', '']], [3.5, 2.0])
        if title.startswith('9.'):
            table(doc, ['Startup cost', 'Amount'], [['Website and apps', ''], ['First inventory', ''], ['Packaging and supplies', ''],
                                                    ['Photography', ''], ['Launch marketing', ''], ['Business setup and legal', ''],
                                                    ['Working capital reserve', ''], ['Total', '']], [3.5, 2.0])
    p = doc.add_paragraph('Free template from nexalyplanner.com/journal/ecommerce-business-plan/'); p.runs[0].font.size = Pt(8)
    doc.save(path)


def to_pdf(docx_path, outdir):
    subprocess.run(['soffice', '--headless', '--convert-to', 'pdf', '--outdir', str(outdir), str(docx_path)], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=180)


if __name__ == '__main__':
    order_form(ROOT / 'downloads/customer-order-form.docx')
    ecommerce(ROOT / 'downloads/ecommerce-business-plan-template.docx')
    to_pdf(ROOT / 'downloads/ecommerce-business-plan-template.docx', ROOT / 'assets/downloads')
