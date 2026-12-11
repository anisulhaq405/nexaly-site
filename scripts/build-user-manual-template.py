"""Build the free user manual template (.docx) and a filled software user manual example (.docx)."""
from pathlib import Path
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'downloads'
TEAL = RGBColor(0x17, 0x6D, 0x66)


def base(title, subtitle):
    d = Document()
    st = d.styles['Normal']; st.font.name = 'Calibri'; st.font.size = Pt(11)
    for lvl in (1, 2):
        d.styles[f'Heading {lvl}'].font.color.rgb = TEAL
    p = d.add_paragraph(); r = p.add_run(title); r.bold = True; r.font.size = Pt(26); r.font.color.rgb = RGBColor(0x19, 0x3D, 0x48)
    d.add_paragraph(subtitle)
    return d


def table(d, head, rows):
    t = d.add_table(rows=1, cols=len(head)); t.style = 'Table Grid'
    for i, h in enumerate(head):
        t.rows[0].cells[i].text = h
        for r in t.rows[0].cells[i].paragraphs[0].runs: r.bold = True
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row): cells[i].text = v
    d.add_paragraph()


def template():
    d = base('[Product name] User Manual', 'Version [x.y] · [Month Year] · [Company name]\nReplace every [bracketed] prompt. Delete sections that do not apply.')
    sections = [
        ('1. About this manual', ['Purpose: what this manual helps the reader do.', 'Audience: who it is for and what they should already know.', 'Conventions: how buttons, menu paths, notes and warnings are shown (for example, Bold for buttons; Settings > Users for menu paths).']),
        ('2. Safety and important notices', ['List hazards before the steps where they apply. Use one signal word per message: DANGER, WARNING, CAUTION or NOTICE.', 'For each: the hazard, what can happen, and how to avoid it.']),
        ('3. Product overview', ['Intended use: what the product is for (and what it is not for).', 'Parts or screen areas: a labelled picture or table.', 'What is in the box / what you need before you start.']),
        ('4. Getting started', ['System requirements or installation conditions.', 'Set-up steps, numbered, one action per step.', 'How to confirm set-up worked.']),
        ('5. Using [product]: main tasks', ['One heading per task, written as the user’s goal (for example, “Close the till at the end of the day”).', 'Numbered steps: start with a verb, one action per step, then the result the user should see.']),
        ('6. Troubleshooting', []),
        ('7. Maintenance, updates and backups', ['What to do daily, weekly, yearly.', 'How to update and how to back up and restore data.']),
        ('8. Specifications', ['Dimensions, power, compatibility, file formats or system requirements.']),
        ('9. Glossary', ['Terms the reader may not know, in alphabetical order.']),
        ('10. Support, warranty and contact', ['Support email or phone, hours, website.', 'Warranty terms or link.']),
    ]
    for h, lines in sections:
        d.add_heading(h, level=1)
        for ln in lines: d.add_paragraph(f'[{ln}]')
        if h.startswith('5.'):
            d.add_heading('5.1 [Task name]', level=2)
            for i in range(1, 4): d.add_paragraph(f'[Verb] [what] [where]. Result: [what the user sees].', style='List Number')
        if h.startswith('6.'):
            table(d, ['Problem', 'Likely cause', 'What to do'], [['[What the user sees]', '[Why]', '[Fix, step by step]']] * 3)
    d.add_heading('Revision history', level=1)
    table(d, ['Version', 'Date', 'What changed', 'By'], [['1.0', '[date]', 'First release', '[name]'], ['', '', '', '']])
    d.save(OUT / 'user-manual-template.docx')


def example():
    d = base('Shopfront POS: End-of-Day Close – User Manual', 'Version 1.2 · January 2027 · Fictional example by NexalyPlanner for a small retail shop')
    d.add_heading('1. About this manual', 1)
    d.add_paragraph('This manual shows shop staff how to close the till at the end of the day in Shopfront POS (a fictional app) and how to fix the most common problems. It is for staff who already know how to take a sale. Buttons are shown in bold; menu paths use > (for example, Reports > Daily close).')
    d.add_heading('2. Important notices', 1)
    d.add_paragraph('NOTICE: Do not close the app or switch off the tablet during step 5. The day’s sales may not upload and the close will need to be repeated by the manager.')
    d.add_heading('3. Overview', 1)
    d.add_paragraph('The daily close counts the cash in the drawer, compares it with the sales the app recorded, and sends a summary to the owner. It takes about 10 minutes.')
    table(d, ['You need', 'Why'], [['Manager PIN', 'Only managers can finish a close'], ['Cash drawer key', 'To count the cash'], ['Card terminal', 'To print its end-of-day total']])
    d.add_heading('4. Getting started', 1)
    d.add_paragraph('Check that the tablet shows a Wi-Fi symbol and that no sale is open on the screen. If a sale is open, complete or cancel it first.')
    d.add_heading('5. Close the till at the end of the day', 1)
    for s in ['Tap Reports > Daily close. Result: the Daily close screen opens with today’s date.',
              'Print the card terminal’s end-of-day report and enter its total in Card total. Result: the card difference shows $0.00 if it matches.',
              'Count the cash in the drawer by note and coin, and enter each count. Result: the app shows Counted cash and Expected cash.',
              'If the difference is more than $5.00, recount once, then write a note in Reason.',
              'Tap Finish close and enter the manager PIN. Result: “Day closed” appears and the owner receives the summary email.',
              'Leave the starting float of $150.00 in the drawer and put the rest in the safe bag.']:
        d.add_paragraph(s, style='List Number')
    d.add_heading('6. Troubleshooting', 1)
    table(d, ['Problem', 'Likely cause', 'What to do'], [
        ['Finish close is greyed out', 'A sale is still open', 'Go to Sales, open the sale, complete or cancel it, then return to Daily close'],
        ['Card difference is not $0.00', 'A refund was made on the terminal only', 'Enter the refund in Sales > Refunds, then check the card total again'],
        ['“Upload failed” message', 'No internet connection', 'Connect to Wi-Fi and tap Retry upload. Do not repeat the close.']])
    d.add_heading('7. Backups', 1)
    d.add_paragraph('The app uploads each closed day automatically. The owner downloads a monthly CSV backup from Reports > Export on the first Monday of each month.')
    d.add_heading('8. Glossary', 1)
    table(d, ['Term', 'Meaning'], [['Float', 'Cash left in the drawer to give change the next morning'], ['Expected cash', 'Float plus cash sales minus cash refunds, as recorded by the app']])
    d.add_heading('9. Support', 1)
    d.add_paragraph('Shop manager: ext. 2 · App support (fictional): support@example.com, Mon–Fri 9:00–17:00.')
    d.add_heading('Revision history', 1)
    table(d, ['Version', 'Date', 'What changed', 'By'], [['1.0', 'Oct 2026', 'First release', 'Owner'], ['1.2', 'Jan 2027', 'Added $5 recount rule and upload error fix', 'Manager']])
    d.save(OUT / 'user-manual-example.docx')


if __name__ == '__main__':
    template(); example(); print('built user manual docs')
