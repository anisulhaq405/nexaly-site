"""Dec 29 2026 downloads: 2027 portrait one-page calendar PDF and editable 2027 yearly calendar (Excel).

Reuses the US federal holiday dates and drawing helpers in build-dec12-printables.py.
"""
import calendar
import importlib.util
from pathlib import Path
from reportlab.pdfgen import canvas
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('dec12', ROOT / 'scripts/build-dec12-printables.py')
d12 = importlib.util.module_from_spec(spec); spec.loader.exec_module(d12)
YEAR, HOL, OBS = d12.YEAR, d12.HOL, d12.OBS


def portrait(path):
    w, h = 612, 792
    c = canvas.Canvas(str(path), pagesize=(w, h))
    c.setTitle(f'{YEAR} Yearly Calendar, One Page Portrait | NexalyPlanner'); c.setAuthor('NexalyPlanner')
    c.setFillColor(d12.NAVY); c.setFont('NXBold', 30); c.drawString(36, h - 60, f'{YEAR} Calendar')
    c.setFont('NX', 9); c.setFillColor(d12.MUTED)
    c.drawRightString(w - 36, h - 50, 'Sunday start · US federal holidays shaded (statutory date)')
    bw, gapx = (w - 72 - 2 * 22) / 3, 22
    for m in range(1, 13):
        col, row = (m - 1) % 3, (m - 1) // 3
        d12.mini(c, 36 + col * (bw + gapx), h - 92 - row * 142, m, 6, bw, title_size=12, num_size=9)
    c.setFont('NXBold', 8.5); c.setFillColor(d12.TEAL); c.drawString(36, 122, f'US federal holidays {YEAR}')
    c.setFont('NX', 7.6); c.setFillColor(d12.NAVY)
    items = d12.hol_lines()
    for r in range(4): c.drawString(36, 109 - r * 11, '   ·   '.join(items[r * 3:r * 3 + 3]))
    c.setFillColor(d12.MUTED); c.setFont('NX', 7)
    c.drawString(36, 58, 'Observed (OPM rule): Juneteenth Fri Jun 18 · Independence Day Mon Jul 5 · Christmas Fri Dec 24')
    c.drawString(36, 48, 'New Year 2028 observed Fri Dec 31')
    d12.foot(c, w, f'{YEAR} one-page yearly calendar · portrait · 365 days, not a leap year', y=24)
    c.showPage(); c.save()


def excel(path):
    wb = Workbook(); ws = wb.active; ws.title = f'{YEAR} calendar'
    navy, teal = '193D48', '176D66'
    thin = Side(style='thin', color='C3D4CE')
    ws['A1'] = f'{YEAR} Yearly Calendar'; ws['A1'].font = Font(bold=True, size=20, color=navy)
    ws['A2'] = 'Type events in the Notes sheet or straight into a date cell. Shaded = US federal holiday (statutory date).'
    ws['A2'].font = Font(italic=True, size=9, color='4C6068')
    holfill, wkfill = PatternFill('solid', fgColor='F6E1D3'), PatternFill('solid', fgColor='EEF4F2')
    cal = calendar.Calendar(firstweekday=6)
    for m in range(1, 13):
        col0 = 1 + ((m - 1) % 3) * 8; row0 = 4 + ((m - 1) // 3) * 9
        cell = ws.cell(row=row0, column=col0, value=f'{calendar.month_name[m]} {YEAR}')
        cell.font = Font(bold=True, size=12, color=teal)
        for i, dn in enumerate(['Su', 'Mo', 'Tu', 'We', 'Th', 'Fr', 'Sa']):
            x = ws.cell(row=row0 + 1, column=col0 + i, value=dn)
            x.font = Font(bold=True, size=9, color='FFFFFF'); x.fill = PatternFill('solid', fgColor=navy)
            x.alignment = Alignment(horizontal='center')
        for wi, week in enumerate(cal.monthdatescalendar(YEAR, m)):
            for di, d in enumerate(week):
                x = ws.cell(row=row0 + 2 + wi, column=col0 + di)
                x.border = Border(top=thin, bottom=thin, left=thin, right=thin)
                x.alignment = Alignment(horizontal='center')
                if d.month != m: continue
                x.value = d.day
                if d in HOL: x.fill = holfill; x.font = Font(bold=True)
                elif di in (0, 6): x.fill = wkfill
    for col in range(1, 25):
        ws.column_dimensions[ws.cell(row=1, column=col).column_letter].width = 4.6 if (col % 8) else 2
    ws.page_setup.orientation = 'landscape'; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 1
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    hs = wb.create_sheet('Holidays')
    hs.append(['Holiday', 'Date', 'Day', 'Observed (federal workers)'])
    for c in hs[1]: c.font = Font(bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor=navy)
    obs = {v: k for k, v in OBS.items()}
    for d, n in sorted(HOL.items()):
        o = d12.observed(d)
        hs.append([n, d, d.strftime('%A'), o if o != d else 'Same day'])
    for r in hs.iter_rows(min_row=2):
        r[1].number_format = 'mmm d, yyyy'
        if not isinstance(r[3].value, str): r[3].number_format = 'ddd mmm d, yyyy'
    for col, wdt in zip('ABCD', (30, 16, 12, 26)): hs.column_dimensions[col].width = wdt
    ns = wb.create_sheet('Notes')
    ns.append(['Date', 'Event or deadline', 'Owner', 'Done?'])
    for c in ns[1]: c.font = Font(bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor=navy)
    for col, wdt in zip('ABCD', (16, 44, 18, 10)): ns.column_dimensions[col].width = wdt
    ns['A2'] = 'e.g. Jan 15'; ns['B2'] = 'Quarterly estimated tax payment'
    wb.save(path)


if __name__ == '__main__':
    portrait(ROOT / f'assets/downloads/{YEAR}-yearly-calendar-portrait.pdf')
    excel(ROOT / f'downloads/{YEAR}-yearly-calendar.xlsx')
