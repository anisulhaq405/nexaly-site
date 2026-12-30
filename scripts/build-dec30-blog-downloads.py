"""Dec 30 2026 blog downloads: homeschool co-op tracker and software cost comparison template.
Usage: python3 scripts/build-dec30-blog-downloads.py
"""
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).resolve().parents[1]
GREEN = PatternFill('solid', fgColor='1F6F63'); INPUT = PatternFill('solid', fgColor='FFF8E1'); TOTAL = PatternFill('solid', fgColor='E8F3EF')
WHITE = Font(bold=True, color='FFFFFF'); BOLD = Font(bold=True)
thin = Side(style='thin', color='CBD5D0'); BOX = Border(top=thin, bottom=thin, left=thin, right=thin)


def header(ws, row, cols, widths=None):
    for i, c in enumerate(cols, 1):
        cell = ws.cell(row=row, column=i, value=c)
        cell.fill = GREEN; cell.font = WHITE; cell.alignment = Alignment(wrap_text=True, vertical='center'); cell.border = BOX
    if widths:
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[chr(64 + i)].width = w
    ws.freeze_panes = f'A{row + 1}'


def coop():
    wb = Workbook()
    ws = wb.active; ws.title = 'Families'
    ws['A1'] = 'Homeschool co-op tracker (fictional sample rows: delete before use) · nexalyplanner.com'; ws['A1'].font = BOLD
    header(ws, 2, ['Family', 'Parent(s)', 'Phone', 'Email', 'Emergency contact', 'Photo permission', 'Allergies / medical notes', 'Agreement signed (date)'],
           [16, 20, 14, 24, 22, 12, 28, 16])
    for r in [('Rivera', 'Ana Rivera', '555-0101', 'ana@example.com', 'Luis Rivera 555-0102', 'Yes', 'Peanut allergy (Mateo)', '2027-08-12'),
              ('Chen', 'Mei and Tom Chen', '555-0110', 'chen@example.com', 'Grace Lee 555-0111', 'Yes', '', '2027-08-14'),
              ('Okafor', 'Ada Okafor', '555-0120', 'ada@example.com', 'Ben Okafor 555-0121', 'No', 'Asthma inhaler (Zara)', '2027-08-15')]:
        ws.append(r)
    ws2 = wb.create_sheet('Classes')
    header(ws2, 1, ['Class', 'Teacher', 'Ages', 'Day', 'Time', 'Room', 'Capacity', 'Class fee', 'Supply fee', 'Enrolled', 'Seats left'], [22, 16, 9, 10, 14, 9, 10, 10, 10, 10, 10])
    classes = [('Phonics games', 'A. Rivera', '5-7', 'Monday', '9:30-10:20', 'A', 10, 35, 0),
               ('Science labs', 'T. Chen', '8-11', 'Monday', '9:30-10:20', 'B', 12, 35, 15),
               ('Debate', 'A. Okafor', '12+', 'Monday', '9:30-10:20', 'Hall', 14, 35, 0),
               ('Art', 'M. Chen', '5-7', 'Monday', '10:30-11:20', 'A', 10, 35, 15),
               ('Writing', 'A. Rivera', '8-11', 'Monday', '10:30-11:20', 'B', 12, 35, 0)]
    for i, c in enumerate(classes, 2):
        ws2.append(list(c) + [f'=COUNTIF(Enrollment!$C:$C,A{i})', f'=G{i}-J{i}'])
        for col in 'HI': ws2[f'{col}{i}'].number_format = '$#,##0'
    ws3 = wb.create_sheet('Enrollment')
    header(ws3, 1, ['Family', 'Child', 'Class', 'Status', 'Class fee', 'Supply fee'], [16, 14, 22, 12, 11, 11])
    dv = DataValidation(type='list', formula1='"Enrolled,Waitlist,Dropped"'); ws3.add_data_validation(dv)
    rows = [('Rivera', 'Mateo', 'Phonics games'), ('Rivera', 'Mateo', 'Art'), ('Rivera', 'Sofia', 'Science labs'), ('Rivera', 'Sofia', 'Writing'),
            ('Chen', 'Lily', 'Science labs'), ('Chen', 'Lily', 'Writing'), ('Okafor', 'Zara', 'Debate'), ('Okafor', 'Kemi', 'Art')]
    for i, (f, ch, cl) in enumerate(rows, 2):
        ws3.append([f, ch, cl, 'Enrolled', f'=IF(D{i}="Enrolled",IFERROR(VLOOKUP(C{i},Classes!$A:$I,8,FALSE),0),0)',
                    f'=IF(D{i}="Enrolled",IFERROR(VLOOKUP(C{i},Classes!$A:$I,9,FALSE),0),0)'])
        for col in 'EF': ws3[f'{col}{i}'].number_format = '$#,##0'
    dv.add('D2:D500')
    ws4 = wb.create_sheet('Fees')
    header(ws4, 1, ['Family', 'Registration fee', 'Class fees', 'Supply fees', 'Discount', 'Total due', 'Paid', 'Balance', 'Last payment date'], [16, 14, 12, 12, 11, 12, 11, 12, 16])
    for i, (fam, disc, paid, d) in enumerate([('Rivera', 14, 150, '2027-08-20'), ('Chen', 0, 125, '2027-08-21'), ('Okafor', 0, 0, '')], 2):
        ws4.append([fam, 40, f'=SUMIF(Enrollment!$A:$A,A{i},Enrollment!$E:$E)', f'=SUMIF(Enrollment!$A:$A,A{i},Enrollment!$F:$F)', disc,
                    f'=B{i}+C{i}+D{i}-E{i}', paid, f'=F{i}-G{i}', d])
        for col in 'BCDEFGH': ws4[f'{col}{i}'].number_format = '$#,##0'
        for col in 'BEG': ws4[f'{col}{i}'].fill = INPUT
    ws4.append(['Total', '=SUM(B2:B4)', '=SUM(C2:C4)', '=SUM(D2:D4)', '=SUM(E2:E4)', '=SUM(F2:F4)', '=SUM(G2:G4)', '=SUM(H2:H4)'])
    for c in ws4[5]: c.font = BOLD; c.fill = TOTAL
    for col in 'BCDEFGH': ws4[f'{col}5'].number_format = '$#,##0'
    ws5 = wb.create_sheet('Volunteers')
    header(ws5, 1, ['Date', 'Duty', 'Time', 'Family', 'Hours', 'Swap / notes'], [12, 22, 14, 16, 8, 26])
    for r in [('2027-09-13', 'Lunch supervision', '11:30-12:15', 'Chen', 0.75, ''), ('2027-09-13', 'Hall set-up', '9:00-9:30', 'Okafor', 0.5, ''),
              ('2027-09-13', 'Clean-up', '12:15-12:45', 'Rivera', 0.5, ''), ('2027-09-20', 'Lunch supervision', '11:30-12:15', 'Rivera', 0.75, 'Swapped with Chen')]:
        ws5.append(r)
    out = ROOT / 'downloads/homeschool-coop-tracker.xlsx'; wb.save(out); print('wrote', out)


def software():
    wb = Workbook(); ws = wb.active; ws.title = 'Compare'
    ws['A1'] = 'Software cost comparison: 3-year total cost (fictional example, replace with your quotes) · nexalyplanner.com'; ws['A1'].font = BOLD
    ws['A2'] = 'Yellow cells are inputs. Prices before tax.'
    header(ws, 3, ['Input', 'Platform A', 'Platform B', 'Platform C'], [44, 16, 16, 16])
    rows = [('Vendor name', 'Platform A', 'Platform B', 'Platform C'),
            ('Base price per year (monthly price × 12 if billed monthly)', 3000, 2748, 2400),
            ('Included units (contacts, records, GB...)', 10000, 15000, 5000),
            ('Your expected units', 12000, 12000, 12000),
            ('Overage price per 1,000 extra units per month', 15, 0, 10),
            ('Extra users needed', 2, 0, 0),
            ('Price per extra user per month', 20, 0, 0),
            ('Add-ons per month (SMS, reporting...)', 0, 50, 30),
            ('One-time fees (setup, onboarding, migration)', 500, 0, 1200),
            ('Yearly price increase on base (e.g. 0.05 = 5%)', 0.05, 0.10, 0)]
    for r in rows:
        ws.append(list(r))
    for row in range(4, 14):
        for col in 'BCD':
            ws[f'{col}{row}'].fill = INPUT; ws[f'{col}{row}'].border = BOX
    for col in 'BCD':
        for row in (5, 12): ws[f'{col}{row}'].number_format = '$#,##0'
        for row in (8, 10, 11): ws[f'{col}{row}'].number_format = '$#,##0.00'
        ws[f'{col}13'].number_format = '0%'
    ws.append([])
    header_row = 15
    for i, c in enumerate(['Result', 'Platform A', 'Platform B', 'Platform C'], 1):
        cell = ws.cell(row=header_row, column=i, value=c); cell.fill = GREEN; cell.font = WHITE
    for col in 'BCD':
        ws[f'{col}{header_row}'] = f'={col}4'
    res = [('Overage per year', '=MAX(0,{c}7-{c}6)/1000*{c}8*12'),
           ('Extra users per year', '={c}9*{c}10*12'),
           ('Add-ons per year', '={c}11*12'),
           ('Year 1 total', '={c}5+{c}16+{c}17+{c}18+{c}12'),
           ('Year 2 total', '={c}5*(1+{c}13)+{c}16+{c}17+{c}18'),
           ('Year 3 total', '={c}5*(1+{c}13)^2+{c}16+{c}17+{c}18'),
           ('3-year total', '={c}19+{c}20+{c}21'),
           ('Average per month over 3 years', '={c}22/36')]
    for j, (label, f) in enumerate(res, 16):
        ws.cell(row=j, column=1, value=label)
        for col in 'BCD':
            ws[f'{col}{j}'] = f.format(c=col); ws[f'{col}{j}'].number_format = '$#,##0'
    for c in ws[22]: c.font = BOLD; c.fill = TOTAL
    ws['A25'] = 'Cheapest over 3 years'; ws['A25'].font = BOLD
    ws['B25'] = '=INDEX(B4:D4,MATCH(MIN(B22:D22),B22:D22,0))'; ws['B25'].font = BOLD
    ws['A26'] = 'Tip: re-run with a higher "expected units" figure. If the winner changes, ask vendors for higher included limits now.'
    out = ROOT / 'downloads/software-cost-comparison-template.xlsx'; wb.save(out); print('wrote', out)


if __name__ == '__main__':
    coop(); software()
