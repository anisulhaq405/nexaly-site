"""Build the homepage "Find the right free planner" section from the /tools/ hub.

seo-build.py calls build() on every run, so counts, covers and the search data
always match the cards on /tools/. To change which planners a goal shows, edit
`picks` below; never edit the generated section in index.html by hand.
"""
import html, json, re

# Keep these labels different from the goal labels on /journal/.
# Every hub category must belong to exactly one goal.
GOALS = [
    {'id': 'money', 'title': 'Money and cash flow', 'color': '#0B7F56', 'categories': ['cashflow'],
     'picks': ['weekly-cash-commitments-planner', 'sinking-funds-tracker', 'software-renewal-decision-planner', 'income-statement-template'],
     'icon': '<rect width="20" height="12" x="2" y="6" rx="2"/><circle cx="12" cy="12" r="2"/><path d="M6 12h.01M18 12h.01"/>'},
    {'id': 'stock', 'title': 'Stock and buying', 'color': '#B4570A', 'categories': ['inventory'],
     'picks': ['craft-fair-stock-reconciliation', 'supplier-quote-comparison', 'purchase-order-template', 'price-tag-template'],
     'icon': '<path d="M11 21.73a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73z"/><path d="M12 22V12"/><path d="m3.3 7 7.7 4.73a2 2 0 0 0 2 0L20.7 7"/>'},
    {'id': 'operations', 'title': 'Daily operations', 'color': '#2563EB', 'categories': ['operations'],
     'picks': ['equipment-maintenance-due-planner', 'repair-parts-labour-worksheet', 'project-timeline-template', 'customer-order-form'],
     'icon': '<rect width="8" height="4" x="8" y="2" rx="1"/><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"/><path d="m9 14 2 2 4-4"/>'},
    {'id': 'clients', 'title': 'Clients and content', 'color': '#C0317A', 'categories': ['agency', 'content'],
     'picks': ['freelancer-weekly-capacity-planner', 'retainer-overage-calculator', 'content-repurposing-planner', 'content-publishing-checklist'],
     'icon': '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>'},
    {'id': 'days', 'title': 'Daily life and studies', 'color': '#06748C', 'categories': ['personal'],
     'picks': ['yearly-calendar-2027', 'assignment-deadline-planner', 'leave-on-time-routine-planner', 'meal-planning-worksheet'],
     'icon': '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/>'},
    {'id': 'family', 'title': 'Homeschool and family care', 'color': '#7147D8', 'categories': ['homeschool', 'caregiving'],
     'picks': ['homeschool-attendance-log', 'homeschool-subject-hours-log', 'caregiver-visit-coordination-planner', 'family-caregiver-handoff-sheet'],
     'icon': '<path d="m3 9 9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/><path d="M9 22V12h6v10"/>'},
    {'id': 'templates', 'title': 'Ready-made templates', 'color': '#A16207', 'categories': ['templates'],
     'picks': ['to-do-list-template', 'event-planning-template', 'password-log-printable', 'appointment-schedule-template'],
     'icon': '<path d="M12 15V3"/><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m7 10 5 5 5-5"/>'},
]
# Shown before a visitor chooses a goal.
FEATURED = ['yearly-calendar-2027', 'weekly-cash-commitments-planner', 'assignment-deadline-planner', 'caregiver-visit-coordination-planner']
ICON = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
        'stroke-linejoin="round" aria-hidden="true">{}</svg>')

ALL_ICON = '<path d="M5 12h14"/><path d="m12 5 7 7-7 7"/>'


def esc(value):
    return html.escape(str(value), quote=True)


def plain(source):
    return ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', source)).split())


def hub_cards(document):
    """Read the /tools/ cards from an already parsed hub page."""
    cards = []
    for article in document.find('article'):
        attrs = article['attrs']
        if 'directory-tool' not in attrs.get('class', '').split():
            continue
        body = type(document)(document.inner(article))
        image = next((i['attrs'] for i in body.find('img')), {'src': '/images/og-default.jpg'})
        url = next((a['attrs']['href'] for a in body.find('a') if re.fullmatch(r'/tools/[^/]+/', a['attrs'].get('href', ''))), None)
        if not url:
            continue
        cards.append({
            'url': url,
            # Hub headings may carry a long subtitle after a colon.
            'title': re.sub(r'^Free ', '', plain(body.inner((body.find('h3') or body.find('a'))[0])).split(':')[0]),
            'text': next((plain(body.inner(p)) for p in body.find('p') if p['attrs'].get('class') == 'library-card-description'), ''),
            'image': image, 'category': attrs.get('data-category', ''), 'keywords': attrs.get('data-search', '')})
    return cards


def card_html(card):
    image = card['image']
    responsive = (f' srcset="{esc(image["srcset"])}" sizes="auto, (max-width:780px) 45vw, 256px"' if image.get('srcset') else '')
    label = 'Open template' if card['category'] == 'templates' else 'Open planner'
    return (f'<a class="home-free-card" href="{card["url"]}"><div class="planner-preview">'
            f'<img src="{esc(image["src"])}"{responsive} width="{image.get("width", 1200)}" height="{image.get("height", 800)}" alt="" loading="lazy" decoding="async">'
            f'<span class="planner-free-badge">FREE</span></div><div class="planner-card-body"><h3>{esc(card["title"])}</h3>'
            f'<p>{esc(card["text"])}</p><span class="planner-open">{label} <span aria-hidden="true">↗</span></span></div></a>')


def build(document):
    """Return (section HTML, search JSON) for the homepage."""
    cards = hub_cards(document)
    by_slug = {card['url'].split('/')[2]: card for card in cards}
    names = {}
    for heading in document.find('h2'):
        ident = heading['attrs'].get('id', '')
        if ident.endswith('-heading'):
            names[ident[:-len('-heading')]] = plain(document.inner(heading))
    mapped = [category for goal in GOALS for category in goal['categories']]
    missing = {card['category'] for card in cards if card['category']} - set(mapped)
    if missing or len(mapped) != len(set(mapped)):
        raise ValueError(f'home_goals.py: give each /tools/ category exactly one goal; check {sorted(missing) or mapped}')

    def grid(slugs, pool):
        # A removed planner is replaced by the next one in its category.
        chosen = [by_slug[slug] for slug in slugs if slug in by_slug]
        chosen += [card for card in pool if card not in chosen]
        return '<div class="home-free-grid">' + '\n'.join(card_html(card) for card in chosen[:4]) + '</div>'

    tiles, panels = [], []
    for goal in GOALS:
        pool = [card for card in cards if card['category'] in goal['categories']]
        if not pool:
            continue
        tiles.append(f'<a href="/tools/#{goal["categories"][0]}" data-goal="{goal["id"]}" style="--c:{goal["color"]}">'
                     f'{ICON.format(goal["icon"])}<span>{esc(goal["title"])}</span></a>')
        links = []
        for category in goal['categories']:
            count = sum(card['category'] == category for card in pool)
            if count:
                noun = '' if category == 'templates' else ' planners' if count != 1 else ' planner'
                links.append(f'<a href="/tools/#{category}">See all {count}{noun}: {esc(names[category])} →</a>')
        panels.append(f'<div class="home-goal-panel" id="goal-{goal["id"]}" data-home-section="goal-{goal["id"]}" hidden>'
                      f'<h3 class="home-goal-title">{esc(goal["title"])}</h3>{grid(goal["picks"], pool)}'
                      f'<p class="home-goal-more">{"".join(links)}</p></div>')
    tiles.append(f'<a class="home-goal-all" href="/tools/">{ICON.format(ALL_ICON)}'
                 '<span id="home-free-planner-count"></span></a>')
    section = ('<nav class="home-goals" aria-label="Choose a planner type" data-home-section="goal-tiles">' + '\n'.join(tiles) + '</nav>\n'
               '<div class="home-goal-panel" id="goal-featured" data-home-section="goal-featured">'
               '<h3 class="home-goal-title">Good places to start</h3>' + grid(FEATURED, cards) + '</div>\n' + '\n'.join(panels))
    search = [{'url': c['url'], 'title': c['title'], 'text': c['text'], 'img': c['image']['src'], 'words': c['keywords']} for c in cards]
    return section, json.dumps(search, ensure_ascii=False, separators=(',', ':')) + '\n'
