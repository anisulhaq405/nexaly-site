"""Render one original cover for each page that was reusing another page's picture (Dec 27, 2026).

Every cover is drawn from that page's own example, using the renderer in build-topic-feature-images.py.

Usage: python3 scripts/build-dec27-covers.py [slug ...]
"""
import importlib.util
import math
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('covers', HERE / 'build-topic-feature-images.py')
base = importlib.util.module_from_spec(spec); spec.loader.exec_module(base)

CSS = """
body{background:var(--bg)}
.left{position:absolute;left:90px;top:0;bottom:0;width:560px;display:flex;flex-direction:column;justify-content:center}
.kick{color:var(--ac);margin-bottom:26px}
h1{font-size:78px;line-height:1.03;color:var(--ink);margin-bottom:26px}
.lead{font:500 26px/1.45 Inter;color:var(--ink);opacity:.78}
.stage{position:absolute;left:720px;right:80px;top:80px;bottom:80px;display:flex;align-items:center;justify-content:center}
.card{background:#fff;border-radius:18px;box-shadow:0 22px 50px rgba(20,40,50,.14);padding:34px 38px;width:100%;color:var(--ink)}
.card h2{font:650 30px Fraunces;margin-bottom:18px}
.row{display:flex;align-items:center;gap:18px;padding:15px 0;border-top:1px solid #e6e9e6;font:500 23px/1.3 Inter}
.row b{font-weight:700}.g{flex:1}.tag{font:700 17px Inter;padding:8px 14px;border-radius:999px;background:var(--soft);color:var(--ac);white-space:nowrap}
.bx{width:30px;height:30px;border:3px solid var(--ac);border-radius:7px;flex:none}.bx.on{background:var(--ac)}
.grid{display:grid;gap:18px;width:100%}.cell{background:#fff;border-radius:16px;padding:24px;box-shadow:0 12px 30px rgba(20,40,50,.1);color:var(--ink);font:500 21px/1.35 Inter}
.cell b{display:block;font:650 27px Fraunces;margin-bottom:8px;color:var(--ac)}
"""
PAL = {'teal': ('#e6f0ec', '#1f6a5c', '#173a44', '#e3f0ec'), 'clay': ('#f6ebe2', '#a14d2c', '#35221a', '#fbeadf'), 'blue': ('#e7edf6', '#2f5a93', '#1b2c45', '#e4ecf8'),
       'plum': ('#f1e9f1', '#7a3f73', '#36203a', '#f6e8f4'), 'olive': ('#eff0e0', '#66701f', '#2f3315', '#f0f2da'), 'gold': ('#f8f0da', '#8a6410', '#3a2c0c', '#fbf0cf')}


def row(*parts): return '<div class="row">' + ''.join(parts) + '</div>'
def card(title, *rows): return f'<div class="card"><h2>{title}</h2>{"".join(rows)}</div>'
def cells(cols, items): return f'<div class="grid" style="grid-template-columns:repeat({cols},1fr)">' + ''.join(f'<div class="cell"><b>{a}</b>{b}</div>' for a, b in items) + '</div>'


def charter():
    f = [('Purpose', 'Make the first booking easier'), ('In scope', 'One booking form and email'), ('Out of scope', 'Payments, account moves'), ('Done when', '5 of 5 test requests confirmed'), ('Approves changes', 'Sponsor')]
    return card('Online booking form', *[row(f'<b style="width:230px">{a}</b><span class="g">{b}</span>') for a, b in f]) + '<div style="position:absolute;right:26px;bottom:34px;transform:rotate(-9deg);border:5px solid var(--ac);border-radius:14px;color:var(--ac);font:800 34px Inter;padding:12px 24px;background:#fff">APPROVED</div>'


def roadmap():
    q = [('Q1', 'Check demand', '15 interviews'), ('Q2', 'Pilot one workflow', '20 test bookings'), ('Q3', 'Measure use', 'Weekly adoption'), ('Q4', 'Decide next step', 'Continue, change or stop')]
    return '<div style="position:relative;width:100%;height:640px">' + ''.join(
        f'<div class="cell" style="position:absolute;left:{i * 128}px;top:{470 - i * 150}px;width:400px;padding:22px 26px"><b>{a} · {b}</b>{c}</div>' for i, (a, b, c) in enumerate(q)) + '</div>'


def timeline():
    t = [('Confirm scope', 0, 2), ('Draft layout', 2, 3), ('Collect content', 2, 2), ('Review draft', 5, 1)]
    head = '<div style="display:flex;margin-left:220px;font:700 18px Inter;color:var(--ac)">' + ''.join(f'<span style="width:76px;text-align:center">{d}</span>' for d in ('Mon 7', 'Tue 8', 'Wed 9', 'Thu 10', 'Fri 11', 'Mon 14')) + '</div>'
    return f'<div class="card"><h2>December schedule</h2>{head}' + ''.join(
        f'<div style="display:flex;align-items:center;height:88px;border-top:1px solid #e6e9e6;font:600 22px Inter"><span style="width:220px">{n}</span><span style="margin-left:{s * 76}px;width:{w * 76 - 8}px;height:44px;border-radius:10px;background:var(--ac);opacity:{1 if i != 2 else .55}"></span></div>' for i, (n, s, w) in enumerate(t)) + '</div>'


def ladder(items):
    return '<div style="width:100%;display:grid;gap:20px">' + ''.join(f'<div class="cell" style="width:{100 - i * 11}%;display:flex;align-items:center;justify-content:space-between;padding:26px 32px"><span>{a}</span><b style="margin:0;font-size:46px">{b}</b></div>' for i, (a, b) in enumerate(items)) + '</div>'


def sales(): return ladder([('Opportunities needed', '32'), ('Deals to win (25% win rate)', '8'), ('Average deal', '$1,500'), ('Monthly target', '$12,000')])


def growth():
    b = lambda h, l, v, o: f'<div style="text-align:center;font:700 30px Inter">{v}<div style="width:170px;height:{h}px;background:var(--ac);opacity:{o};border-radius:14px 14px 0 0;margin-top:14px"></div><div style="padding-top:14px;font:600 22px Inter">{l}</div></div>'
    return card('Monthly revenue', '<div style="display:flex;align-items:flex-end;justify-content:space-around;height:470px">' + b(300, 'Now · 40 jobs', '$10,000', .45) + b(360, 'Day 90 · 48 jobs', '$12,000', 1) + '</div>')


def model(): return cells(2, [('Customer', 'Local cafés, weekly orders'), ('Offer', '$80 supply box'), ('How they find you', 'Visits to cafés'), ('Delivery', 'One route a week'), ('Cost per box', '$50'), ('Break-even', '20 boxes a month')])


def todo():
    t = [('Send quote', 'Today · 25 min', 0), ('File receipts', 'Wed · 15 min', 0), ('Check delivery', 'Waiting · 5 min', 0), ('Book meeting room', 'Done', 1), ('Order labels', 'Done', 1)]
    return card('To-do', *[row(f'<span class="bx{" on" if d else ""}"></span>', f'<b class="g" style="{"text-decoration:line-through;opacity:.5" if d else ""}">{a}</b>', f'<span class="tag">{b}</span>') for a, b, d in t])


def values(): return cells(1, [('Reliability', 'Send the Friday progress note'), ('Learning', 'Practice for 30 minutes'), ('Time with family', 'Keep Tuesday evening free')])


def wheel():
    v = [('Work', 7), ('Rest', 4), ('Family', 8), ('Learning', 5), ('Money', 6), ('Home', 7), ('Community', 3), ('Fun', 5)]; o = ''; R = 270
    p = lambda r, a: f'{360 + r * math.cos(a):.1f},{350 + r * math.sin(a):.1f}'
    for i, (n, s) in enumerate(v):
        a, b = math.radians(-90 + 45 * i), math.radians(-45 + 45 * i); r = R * s / 10; m = (a + b) / 2
        o += f'<path d="M360,350 L{p(r, a)} A{r},{r} 0 0 1 {p(r, b)} Z" fill="var(--ac)" opacity="{.45 + .5 * (i % 2)}"/>'
        x, y = 360 + (R + 38) * math.cos(m), 350 + (R + 30) * math.sin(m) + 8
        o += f'<text x="{x:.0f}" y="{y:.0f}" text-anchor="{"start" if math.cos(m) > 0 else "end"}" font-family="Inter" font-weight="700" font-size="23" fill="var(--ink)">{n} {s}</text>'
    rings = ''.join(f'<circle cx="360" cy="350" r="{R * k / 5}" fill="none" stroke="#bbb" stroke-width="1.5"/>' for k in range(1, 6))
    return f'<svg viewBox="-110 20 900 660" width="800" height="700"><circle cx="360" cy="350" r="{R}" fill="#fff"/>{o}{rings}</svg>'


def steps(items): return '<div style="width:100%;position:relative;display:grid;gap:26px"><div style="position:absolute;left:48px;top:50px;bottom:50px;width:6px;background:var(--ac);opacity:.3"></div>' + ''.join(
    f'<div style="display:flex;gap:28px;align-items:center;position:relative"><div style="width:102px;height:102px;border-radius:50%;background:var(--ac);color:#fff;display:grid;place-items:center;font:700 25px Inter;flex:none">{a}</div><div class="cell" style="flex:1"><b>{b}</b>{c}</div></div>' for a, b, c in items) + '</div>'


def idp(): return steps([('Day 30', 'Project reporting', 'Write four weekly updates'), ('Day 60', 'Better estimates', 'Estimate 10 tasks, compare hours'), ('Day 90', 'Ownership', 'Run two status reviews')])
def adhd(): return card('Today, one page', *[row(f'<b style="width:220px">{a}</b><span class="g">{b}</span>') for a, b in [('Fixed time', 'Appointment at 10:00'), ('One priority', 'Send the project quote'), ('First step', 'Open last month’s quote'), ('Time slot', '9:00 to 9:40'), ('If stuck', 'List three costs in 5 minutes'), ('Restart', 'After lunch, 1:15')]])


def goal():
    return card('12 customer interviews by week 6', '<div style="height:44px;border-radius:22px;background:var(--soft);margin:20px 0 12px;overflow:hidden"><div style="width:58.3%;height:100%;background:var(--ac)"></div></div><div style="display:flex;justify-content:space-between;font:700 22px Inter;margin-bottom:24px"><span>Started at 2</span><span>Now 7</span><span>Goal 12</span></div>',
                row('<b style="width:200px">Weekly action</b><span class="g">Send five invitations</span>'), row('<b style="width:200px">Review</b><span class="g">Friday at 3:00</span>'), row('<b style="width:200px">Proof</b><span class="g">Interview log</span>'))


def twelve():
    return '<div class="grid" style="grid-template-columns:repeat(4,1fr)">' + ''.join(f'<div class="cell" style="height:180px;{"background:var(--ac);color:#fff" if w <= 5 else ""}"><span style="font:600 18px Inter">Week</span><div style="font:650 62px Fraunces">{w}</div>{"✓ done" if w <= 5 else ""}</div>' for w in range(1, 13)) + '</div>'


def slides(): return cells(2, [('1 · The ask', '$18,000 for the first delivery cycle'), ('2 · Problem', 'Cafés need steady weekly supplies'), ('3 · Offer', 'A weekly $80 supply box'), ('5 · Operations', 'One route, capped volume'), ('6 · Money per box', '$30 left after variable costs'), ('7 · Use of funds', '$10,000 setup, $8,000 cash')])


def matrix():
    q = [('Do first', 'Send the order confirmation', 1), ('Schedule', 'Outline the next proposal', .8), ('Delegate', 'Reply to a routine request', .62), ('Drop', 'Restyle the dashboard', .46)]
    top = '<div style="display:grid;grid-template-columns:1fr 1fr;text-align:center;font:700 22px Inter;color:var(--ink);margin-bottom:14px"><span>Urgent</span><span>Not urgent</span></div>'
    return f'<div style="width:100%">{top}<div class="grid" style="grid-template-columns:1fr 1fr">' + ''.join(f'<div style="height:300px;border-radius:18px;background:#fff;box-shadow:0 12px 30px rgba(20,40,50,.1);border-top:14px solid color-mix(in srgb,var(--ac) {int(o * 100)}%,#fff);padding:30px;color:var(--ink);font:500 24px/1.35 Inter"><b style="display:block;font:650 40px Fraunces;margin-bottom:14px">{a}</b>{b}</div>' for a, b, o in q) + '</div></div>'


def kanban():
    k = [('Ready', ['Book the venue', 'Write the invite', 'Compare quotes']), ('Doing', ['Draft the budget', 'Call the caterer']), ('Done', ['Choose the date'])]
    return '<div class="grid" style="grid-template-columns:repeat(3,1fr);height:640px">' + ''.join(f'<div style="background:rgba(255,255,255,.6);border-radius:18px;padding:22px 16px"><div style="font:650 31px Fraunces;color:var(--ink);margin:0 6px 18px">{h}</div>' + ''.join(f'<div class="cell" style="margin-bottom:16px;border-left:7px solid var(--ac);font-weight:600">{x}</div>' for x in c) + '</div>' for h, c in k) + '</div>'


def status():
    s = [('Approve design', 'Done, 1 day late', '#d79a1f'), ('Approve vendor proof', '3 days behind', '#c0432f'), ('Release delivery brief', 'On time', '#2f8a55')]
    return card('Status on December 4', *[row(f'<span style="width:44px;height:44px;border-radius:50%;background:{c};flex:none"></span><b class="g">{a}</b><span>{b}</span>') for a, b, c in s], row('<b>Next step:</b><span class="g">Get the vendor proof approved</span>'))


def sizes_chart():
    z = [('US Letter', 8.5, 11), ('7 × 9', 7, 9), ('A5', 5.83, 8.27), ('A6', 4.13, 5.83)]; k = 58; o = ''
    for i, (n, w, h) in enumerate(z):
        o += f'<div style="position:absolute;left:0;bottom:0;width:{w * k:.0f}px;height:{h * k:.0f}px;background:color-mix(in srgb,var(--ac) {8 + i * 14}%,#fff);border:3px solid var(--ac);border-radius:6px;padding:9px 14px;text-align:right;font:700 21px Inter;color:var(--ink)">{n} · {w:g} × {h:g} in</div>'
    return f'<div style="position:relative;width:{8.5 * k:.0f}px;height:{11 * k:.0f}px">{o}</div>'


# slug: (palette, small heading, title, lead, drawing, alt text)
C = {
 'project-charter-template': ('teal', 'Free Word + PDF template', 'Project Charter Template', 'Agree the goal, the limits and who decides before work starts.', charter, 'Filled project charter with purpose, scope, what counts as done and an approval stamp'),
 'project-roadmap-template': ('blue', 'Free Excel template', 'Project Roadmap Template', 'One outcome per quarter, with a date to decide what happens next.', roadmap, 'Project roadmap rising from Q1 interviews to a Q4 decision'),
 'project-timeline-template': ('clay', 'Free builder + Excel', 'Project Timeline Template', 'See which tasks run together and what waits for what.', timeline, 'Project timeline with four tasks shown as bars across six December workdays'),
 'sales-plan-template': ('gold', 'Free Excel template', 'Sales Plan Template', 'Work back from your target to the deals and leads you need.', sales, 'Sales plan steps from 32 opportunities to 8 deals and a $12,000 monthly target'),
 'business-growth-plan-template': ('olive', 'Free Excel template', '90-Day Business Growth Plan', 'Start from a real month, set a target and name who does what.', growth, 'Bar chart of monthly revenue growing from $10,000 to $12,000 in 90 days'),
 'business-model-template': ('plum', 'Free Excel template', 'Business Model Template', 'Your idea on one page, with the break-even number worked out.', model, 'One-page business model with customer, offer, delivery, cost and break-even boxes'),
 'to-do-list-template': ('teal', 'Free Excel + PDF', 'To-Do List Template', 'The next step, the due date and the minutes for every task.', todo, 'To-do list with two finished tasks, two ready tasks and one waiting task'),
 'personal-values-worksheet': ('plum', 'Free PDF + Word', 'Personal Values Worksheet', 'Pick what matters most and turn it into something you do this week.', values, 'Three personal values, each with one action for the week'),
 'wheel-of-life-worksheet': ('blue', 'Free tool + PDF', 'Wheel of Life Worksheet', 'Score eight areas of life and choose one thing to change.', wheel, 'Wheel of life with eight areas scored from 3 to 8'),
 'individual-development-plan-template': ('olive', 'Free Word + PDF', 'Individual Development Plan', 'One skill, three checkpoints and proof that you improved.', idp, 'Development plan with goals for day 30, day 60 and day 90'),
 'printable-adhd-planner': ('gold', 'Free printable', 'Printable ADHD Planner', 'One priority, one first step and an easy way to restart.', adhd, 'One-page ADHD daily sheet with a priority, first step, time slot and restart cue'),
 'goal-planning-worksheet': ('clay', 'Free worksheet', 'Goal Planning Worksheet', 'Where you started, where you are now and what to do this week.', goal, 'Goal worksheet showing 7 of 12 interviews complete with a weekly action'),
 '12-week-goal-planner': ('teal', 'Free online planner', '12-Week Goal Planner', 'One goal, twelve short weeks and a quick check every week.', twelve, 'Twelve week tiles with the first five weeks marked done'),
 'business-plan-presentation-template': ('blue', 'Free slide outline', 'Business Plan Presentation', 'What to say on each slide, with a worked $18,000 example.', slides, 'Six business plan slides covering the ask, problem, offer, operations and funding'),
 'task-priority-matrix': ('clay', 'Free online tool', 'Task Priority Matrix', 'Sort tasks by urgent and important, then start with the right one.', matrix, 'Priority matrix with do first, schedule, delegate and drop boxes'),
 'free-kanban-board': ('plum', 'Free online tool', 'Free Kanban Board', 'Move cards from Ready to Doing to Done. No signup.', kanban, 'Kanban board with cards in Ready, Doing and Done columns'),
 'project-status-report-template': ('gold', 'Free Excel template', 'Project Status Report', 'What is late, what is on time and who acts next.', status, 'Project status report with amber, red and green milestones and a next step'),
 'planner-sizes-chart-printable-inserts': ('olive', 'Size chart', 'Planner Sizes Compared', 'Letter, 7 × 9, A5 and A6 drawn to the same scale, in inches.', sizes_chart, 'US Letter, 7 by 9, A5 and A6 planner pages drawn to scale inside each other'),
}


def path(slug): return ('images/journal/' if slug.startswith('planner-sizes') else 'images/tools/') + f'{slug}-cover-20261227.webp'


def build(slug):
    pal, kick, title, lead, draw, _ = C[slug]; bg, ac, ink, soft = PAL[pal]
    css = CSS + f':root{{--bg:{bg};--ac:{ac};--ink:{ink};--soft:{soft}}}'
    base.render(css, f'<div class="left"><div class="kick">{kick}</div><h1>{title}</h1><p class="lead">{lead}</p></div><div class="stage">{draw()}</div>', path(slug), (1600, 900))


if __name__ == '__main__':
    with ThreadPoolExecutor(3) as pool: list(pool.map(build, sys.argv[1:] or C))
