"""Render the feature image for the 28 Dec 2026 ADHD planner comparison article (headless Chrome, site fonts).
Usage: python3 scripts/build-dec28-covers.py
"""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('c22', ROOT / 'scripts/build-dec22-covers.py')
c22 = importlib.util.module_from_spec(spec); spec.loader.exec_module(c22)
cv, HEAD, theme, head = c22.cv, c22.HEAD, c22.theme, c22.head


def adhd_compare():
    rows = [('Time blindness', 'Visual timeline'), ('Can\u2019t start', 'Task breakdown'), ('Ideas everywhere', 'Fast capture'),
            ('Overplanning', 'Guided daily plan'), ('Lost after interruption', 'One focus + restart'), ('No subscriptions', 'Free or one-time')]
    tr = ''.join(f'<tr><td>{a}</td><td>{b}</td></tr>' for a, b in rows)
    css = HEAD + theme('#eef2f8', '#5b6fb5', '#24305e') + """.head{width:480px}h1{font-size:62px}.card{right:60px;top:60px;width:620px}table{width:100%;border-collapse:collapse;font:500 22px Inter}
td{padding:15px 24px;border-bottom:1px solid #e1e6ef;color:#24305e}td:last-child{font-weight:700;color:#5b6fb5}
.tags{position:absolute;right:60px;bottom:60px;display:flex;gap:10px;flex-wrap:wrap;width:620px;justify-content:flex-end}.tags span{background:#24305e;color:#fff;border-radius:999px;padding:10px 18px;font:600 18px Inter}"""
    tg = ''.join(f'<span>{t}</span>' for t in ['Free', 'Visual', 'AI', 'Offline', 'One-time'])
    body = head('Free and paid compared', 'Best digital planner', 'for ADHD adults', 'Pick a planner by the problem you need to fix, then test it for two weeks.',
                ['7 planners compared', 'Prices checked Dec 2026']) + \
        f"<div class='card'><div class='bar' style='background:#24305e'>Your main struggle → what to look for</div><table>{tr}</table></div><div class='tags'>{tg}</div>"
    return css, body


if __name__ == '__main__':
    css, body = adhd_compare()
    cv.render(css, body, 'images/journal/best-digital-planner-for-adhd-adults-20261228.jpg', (1600, 900))
