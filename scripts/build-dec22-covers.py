"""Render original feature images for the Dec 22 2026 pages (headless Chrome, site fonts).

Each image shows the printable or worked example from its page.
Usage: python3 scripts/build-dec22-covers.py
"""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('covers', ROOT / 'scripts/build-topic-feature-images.py')
cv = importlib.util.module_from_spec(spec); spec.loader.exec_module(cv)

HEAD = """.head{position:absolute;left:70px;top:80px;width:500px}
h1{font-size:70px;line-height:1.03;margin-top:16px}h1 span{display:block;font-size:42px;margin-top:12px}
.sub{font:500 22px/1.45 Inter;margin-top:24px}.pills{position:absolute;left:70px;bottom:64px;display:flex;flex-direction:column;gap:12px;align-items:flex-start}
.card{position:absolute;background:#fff;border-radius:12px;box-shadow:0 16px 36px rgba(25,61,72,.14);overflow:hidden}
.bar{background:#193d48;color:#fff;font:650 26px Fraunces;padding:16px 26px}"""


def theme(bg, accent, ink):
    return f"body{{background:{bg}}}.kick{{color:{accent}}}h1{{color:{ink}}}h1 span{{color:{accent}}}.sub{{color:#4a5a60}}.pill{{background:{ink};color:#fff}}"


def head(kick, title, span, sub, pills):
    p = ''.join(f'<span class="pill">{x}</span>' for x in pills)
    return f'<div class="head"><div class="kick">{kick}</div><h1>{title}<span>{span}</span></h1><p class="sub">{sub}</p></div><div class="pills">{p}</div>'


def savings():
    rows = ''.join(f"<tr><td>{k}</td><td>${k}</td><td>${k * (k + 1) // 2:,}</td><td>{'&#10003;' if k <= 6 else ''}</td></tr>" for k in range(1, 11))
    css = HEAD + theme('#eaf4ef', '#176d66', '#173a33') + """.card{right:70px;top:50px;width:520px}table{width:100%;border-collapse:collapse;font:500 21px Inter}
td{padding:9px 22px;border-bottom:1px solid #dfe9e5;color:#193d48}td:last-child{color:#c56a4a;font-weight:800}
.circles{position:absolute;right:620px;top:90px;width:330px;display:grid;grid-template-columns:repeat(4,72px);gap:12px}
.circles b{width:72px;height:72px;border-radius:50%;border:3px solid #176d66;display:flex;align-items:center;justify-content:center;font:800 19px Inter;color:#193d48}.circles b.f{background:#176d66;color:#fff}
.total{position:absolute;right:70px;bottom:64px;background:#c56a4a;color:#fff;font:800 32px Inter;padding:18px 26px;border-radius:12px}"""
    nums = [17, 3, 44, 29, 8, 52, 21, 36, 12, 47, 1, 33, 25, 40, 6, 19, 50, 14, 38, 27]
    circ = ''.join(f"<b class='{'f' if i in (1, 4, 10, 14) else ''}'>${n}</b>" for i, n in enumerate(nums))
    body = head('Free printable 2027', '52-week savings', 'challenge', 'Classic, reverse, $5 and pick-a-box versions, with every 2027 week dated.',
                ['5 printable versions', '$1,378 or $6,890 in a year']) + \
        f"<div class='circles'>{circ}</div><div class='card'><div class='bar'>Week &nbsp; Deposit &nbsp; Total</div><table>{rows}</table></div><div class='total'>Week 52 total: $1,378</div>"
    return css, body


def teacher():
    days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri']
    obj = ['Compare fractions', 'Benchmark 1/2', 'Order 3 fractions', 'Equivalent', 'Quiz + review']
    cols = ''.join(f"<div class='d'><b>{d}</b><p>{o}</p><i></i><i></i><i></i></div>" for d, o in zip(days, obj))
    css = HEAD + theme('#f4efe8', '#c56a4a', '#2f2620') + """.card{right:60px;top:60px;width:900px;height:440px}.week{display:grid;grid-template-columns:repeat(5,1fr);gap:0;padding:0}
.d{border-right:1px solid #e6ddd2;padding:16px;height:380px}.d b{display:block;font:700 22px Inter;color:#193d48}.d p{font:600 18px Inter;color:#c56a4a;margin-top:10px}.d i{display:block;border-bottom:1px solid #e6ddd2;height:46px}
.grade{position:absolute;right:60px;top:auto;bottom:60px;width:560px;height:auto}.grade table{width:100%;border-collapse:collapse;font:500 17px Inter}.grade td{border:1px solid #e6ddd2;padding:7px 10px;color:#193d48}
.seat{position:absolute;left:600px;bottom:60px;display:grid;grid-template-columns:repeat(4,60px);gap:10px}.seat i{height:40px;border:2px solid #176d66;border-radius:6px;background:#fff}"""
    gr = ''.join(f"<tr><td>{n}</td><td>{a}</td><td>{b}</td><td>{c}</td><td><b>{p}</b></td></tr>" for n, a, b, c, p in
                 [('Student', 'Quiz 1', 'Lab', 'Test', '%'), ('Ava R.', '9/10', '18/20', '44/50', '89%'), ('Ben T.', '8/10', '20/20', '41/50', '86%'),
                  ('Cara M.', '10/10', '19/20', '47/50', '95%'), ('Dev P.', '7/10', '15/20', '38/50', '75%')])
    body = head('Free printable PDF + Excel', 'Teacher planner', '2027', 'Monthly 2027 calendars, weekly lesson plans, gradebook, seating chart and sub sheet.',
                ['23 pages · US Letter', 'Excel gradebook included']) + \
        f"<div class='card'><div class='bar'>Weekly lesson plan · Grade 4 math</div><div class='week'>{cols}</div></div>" + \
        f"<div class='card grade'><table>{gr}</table></div><div class='seat'>{'<i></i>' * 8}</div>"
    return css, body


def password():
    entries = [('Email (main)', 'jo.r@…', 'dog + flat no. + !', 'Authenticator app'), ('Bank', 'jrivera82', 'blue car year + #', 'Text to phone'),
               ('Streaming', 'jo.r@…', 'same as email hint?  CHANGE', 'None'), ('Power company', 'acct 4471…', 'garden word + 7', 'Email code')]
    cards = ''.join(f"<div class='e'><b>{a}</b><p><em>User</em>{b}</p><p><em>Hint</em>{c}</p><p><em>2-step</em>{d}</p></div>" for a, b, c, d in entries)
    css = HEAD + theme('#eef0f6', '#4b5aa0', '#202a4a') + """.book{position:absolute;right:70px;top:50px;width:900px;height:800px;background:#fff;border-radius:14px;box-shadow:0 18px 40px rgba(30,40,80,.16);padding:30px;display:grid;grid-template-columns:1fr 1fr;gap:18px}
.e{border:2px solid #d9def0;border-radius:10px;padding:18px}.e b{font:700 24px Inter;color:#202a4a}.e p{font:500 19px Inter;color:#202a4a;border-bottom:1px solid #e3e6f2;padding:9px 0}
.e em{font-style:normal;font:700 14px Inter;color:#4b5aa0;display:inline-block;width:80px;text-transform:uppercase}
.tab{position:absolute;right:30px;top:120px;display:flex;flex-direction:column;gap:6px}.tab i{width:34px;height:40px;background:#4b5aa0;color:#fff;font:700 16px Inter;font-style:normal;display:flex;align-items:center;justify-content:center;border-radius:0 6px 6px 0}"""
    tabs = ''.join(f'<i>{x}</i>' for x in 'ABCDEFGHIJKLM')
    body = head('Free printable PDF', 'Password log', 'A to Z', 'Hints instead of passwords, 2-step methods and recovery details, plus a safety page.',
                ['16 pages · US Letter', 'Key accounts + home network']) + f"<div class='book'>{cards}</div><div class='tab'>{tabs}</div>"
    return css, body


def car():
    rows = [('01/09/27', '48,210', 'Oil + filter, 0W-20', '$79', '55,710 mi'), ('01/09/27', '48,210', 'Tire rotation', '$0', '54,000 mi'),
            ('02/20/27', '50,060', 'Wiper blades', '$34', 'Feb 2028'), ('03/14/27', '51,420', 'Cabin air filter', '$18', '66,000 mi'),
            ('04/02/27', '52,050', 'Front pads + rotors', '$486', 'Inspect'), ('05/18/27', '54,030', 'Tire rotation', '$25', '60,000 mi')]
    tr = ''.join('<tr>' + ''.join(f'<td>{v}</td>' for v in r) + '</tr>' for r in rows)
    css = HEAD + theme('#eef2f3', '#c56a4a', '#193d48') + """.card{right:60px;top:60px;width:940px}table{width:100%;border-collapse:collapse;font:500 20px Inter}
th{background:#e6f0ed;color:#193d48;text-align:left;padding:12px 14px;font:700 16px Inter;text-transform:uppercase}td{padding:13px 14px;border-bottom:1px solid #dfe9e5;color:#193d48}td:nth-child(4){color:#c56a4a;font-weight:800}
.odo{position:absolute;right:60px;bottom:60px;display:flex;gap:16px}.odo div{background:#193d48;color:#fff;border-radius:12px;padding:18px 24px;font:500 18px Inter}.odo b{display:block;font:800 34px Inter;color:#ffd9a8}"""
    body = head('Free printable PDF + Excel', 'Car maintenance', 'log', 'Service, oil, tires and fuel logs with a schedule page and a filled example.',
                ['7 pages · US Letter', 'Excel log calculates MPG']) + \
        f"<div class='card'><div class='bar'>Service and repair log</div><table><tr><th>Date</th><th>Odometer</th><th>Service</th><th>Cost</th><th>Next due</th></tr>{tr}</table></div>" + \
        "<div class='odo'><div>Year to date<b>$642</b></div><div>Next oil change<b>55,710 mi</b></div><div>Average MPG<b>31.4</b></div></div>"
    return css, body


def sinking():
    funds = [('Car insurance', 720, 60), ('Holiday gifts', 600, 30), ('Vacation', 1500, 50), ('Car repairs', 1200, 20), ('Subscriptions', 240, 80)]
    bars = ''.join(f"<div class='f'><b>{n}</b><em>${t:,}</em><div class='b'>{''.join(f'<i class={chr(39)}on{chr(39)}></i>' if k < p // 10 else '<i></i>' for k in range(10))}</div></div>" for n, t, p in funds)
    css = HEAD + theme('#eaf4ef', '#176d66', '#173a33') + """.card{right:70px;top:60px;width:880px;padding:20px 30px}.f{display:grid;grid-template-columns:230px 100px 1fr;align-items:center;gap:12px;padding:16px 0;border-bottom:1px solid #e0ebe7}
.f b{font:700 22px Inter;color:#193d48}.f em{font:700 20px Inter;font-style:normal;color:#c56a4a}.b{display:grid;grid-template-columns:repeat(10,1fr);gap:5px}.b i{height:40px;border:2px solid #176d66;border-radius:4px}.b i.on{background:#176d66}
.math{position:absolute;right:70px;bottom:60px;background:#193d48;color:#fff;border-radius:12px;padding:20px 28px;font:500 22px Inter}.math b{color:#ffd9a8}"""
    body = head('Free printable PDF + Excel', 'Sinking funds', 'tracker', 'Plan each fund, color one box per 10% saved and keep a balance log.',
                ['4 pages + Excel tracker', 'Filled example included']) + f"<div class='card'>{bars}</div>" + \
        "<div class='math'>$720 car insurance due in August \u00f7 7 months = <b>$102.86 a month</b></div>"
    return css, body


def lot():
    rows = [('Date + sequence', '270115-01', '2027, Jan 15, batch 1'), ('Julian date', '27015A', 'Day 015 of 2027, line A'),
            ('Product + date', 'SC-270115-03', 'Soap, Jan 15, batch 3'), ('Supplier lot kept', 'OIL-L48821', 'Your code + supplier lot')]
    tr = ''.join(f'<tr><td>{a}</td><td><b>{b}</b></td><td>{c}</td></tr>' for a, b, c in rows)
    css = HEAD + theme('#eef2f3', '#176d66', '#193d48') + """.card{right:60px;top:70px;width:900px}table{width:100%;border-collapse:collapse;font:500 21px Inter}td{padding:18px 20px;border-bottom:1px solid #dfe9e5;color:#4c6068}td b{font:800 26px ui-monospace,Menlo,monospace;color:#193d48;letter-spacing:.04em}
.label{position:absolute;right:60px;bottom:60px;width:440px;background:#fff;border:2px dashed #9fb3ad;border-radius:10px;padding:20px 24px;font:600 20px Inter;color:#193d48}.label b{display:block;font:800 30px ui-monospace,Menlo,monospace;color:#c56a4a;margin-top:6px}"""
    body = head('Guide with examples', 'Lot number', 'format', 'Eight formats, how to read them and how to pick one for a small batch business.',
                ['8 formats + 2027 Julian chart', 'GS1 and FDA notes']) + \
        f"<div class='card'><div class='bar'>Lot number formats</div><table>{tr}</table></div><div class='label'>LOT<b>SC-270115-03</b>Best by 01/2028</div>"
    return css, body


def yard():
    tags = [('$1', '#193d48'), ('$5', '#176d66'), ('50\u00a2', '#c56a4a'), ('$15', '#193d48'), ('$2', '#176d66'), ('FREE', '#c56a4a')]
    t = ''.join(f"<div class='t' style='border-color:{c};color:{c}'>{p}</div>" for p, c in tags)
    rows = [('Adult clothing', '$1\u2013$4'), ('Books', '50\u00a2\u2013$2'), ('Kitchenware', '50\u00a2\u2013$3'), ('Small appliances', '$5\u2013$15'), ('Furniture', '$10\u2013$75')]
    tr = ''.join(f'<tr><td>{a}</td><td><b>{b}</b></td></tr>' for a, b in rows)
    css = HEAD + theme('#f6f1ea', '#c56a4a', '#2f2620') + """.card{right:60px;top:60px;width:560px}table{width:100%;border-collapse:collapse;font:500 23px Inter}td{padding:16px 22px;border-bottom:1px solid #eee4d8;color:#2f2620}td b{color:#c56a4a}
.tags{position:absolute;left:600px;top:120px;width:330px;display:grid;grid-template-columns:repeat(2,150px);gap:22px}.t{height:120px;background:#fff;border:4px solid;border-radius:12px;display:flex;align-items:center;justify-content:center;font:800 46px Fraunces;transform:rotate(-3deg)}.t:nth-child(even){transform:rotate(4deg)}
.rule{position:absolute;right:60px;bottom:60px;width:560px;background:#2f2620;color:#fff;border-radius:12px;padding:20px 26px;font:600 22px Inter}"""
    body = head('Guide + printable chart', 'Yard sale', 'pricing guide', 'What to charge for clothes, books, furniture and more, plus a day-of markdown plan.',
                ['Free price chart + signs', '15 item categories']) + \
        f"<div class='tags'>{t}</div><div class='card'><div class='bar' style='background:#2f2620'>Typical prices</div><table>{tr}</table></div><div class='rule'>Rule of thumb: 10%\u201330% of the new price</div>"
    return css, body


def chores():
    rows = [('Dishes', 'Alex', 7), ('Cooking', 'Sam', 5), ('Laundry', 'Alex', 2), ('Bathroom', 'Sam', 1), ('Vacuum + mop', 'Alex', 1), ('Groceries', 'Sam', 1)]
    tr = ''.join(f"<tr><td>{c}</td><td>{w}</td>{''.join('<td><i class=on></i></td>' if k < n else '<td><i></i></td>' for k in range(7))}</tr>" for c, w, n in rows)
    css = HEAD + theme('#eef4f0', '#176d66', '#193d48') + """.card{right:60px;top:60px;width:940px}table{width:100%;border-collapse:collapse;font:500 21px Inter}th{background:#e6f0ed;padding:12px;font:700 16px Inter;color:#193d48}td{padding:12px;border-bottom:1px solid #dfe9e5;color:#193d48;text-align:center}td:first-child{text-align:left;font-weight:650}
td i{display:inline-block;width:22px;height:22px;border:2px solid #193d48;border-radius:4px}td i.on{background:#176d66;border-color:#176d66}
.split{position:absolute;right:60px;bottom:60px;display:flex;gap:16px}.split div{background:#193d48;color:#fff;border-radius:12px;padding:16px 24px;font:500 18px Inter}.split b{display:block;font:800 32px Inter;color:#ffd9a8}"""
    th = '<tr><th>Chore</th><th>Who</th>' + ''.join(f'<th>{d}</th>' for d in ['M', 'T', 'W', 'T', 'F', 'S', 'S']) + '</tr>'
    body = head('Free printable PDF', 'Chore chart', 'for adults', 'Weekly chart, chore lists by frequency and a fair-split worksheet based on minutes.',
                ['5 pages · blank + examples', 'Couples, roommates, solo']) + \
        f"<div class='card'><div class='bar'>Weekly chore chart</div><table>{th}{tr}</table></div><div class='split'><div>Alex<b>6.9 h/wk</b></div><div>Sam<b>6.0 h/wk</b></div></div>"
    return css, body


TARGETS = [(savings, '52-week-savings-challenge-20261222.jpg'), (teacher, 'teacher-planner-printable-20261222.jpg'),
           (password, 'password-log-printable-20261222.jpg'), (car, 'car-maintenance-log-printable-20261222.jpg'),
           (sinking, 'sinking-funds-tracker-20261222.jpg'), (lot, 'lot-number-format-examples-20261222.jpg'),
           (yard, 'yard-sale-pricing-guide-20261222.jpg'), (chores, 'chore-chart-for-adults-20261222.jpg')]

if __name__ == '__main__':
    for fn, name in TARGETS:
        css, body = fn()
        cv.render(css, body, f'images/journal/{name}', (1600, 900))
