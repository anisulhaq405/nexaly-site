"""Build the Journal "Explore by topic" section from the published articles.

seo-build.py calls render() on every build, so a new article is linked under
its topic, and a removed or noindexed one disappears, without editing
journal/index.html by hand.

How an article gets its topic, first match wins:
1. <meta name="nexaly:topic" content="topic-id"> in the article.
2. A hand-picked entry in that topic's `guides`.
3. RULES tested on the article's URL slug, then on its title.
An article nothing matches is listed under "More guides" and reported by the
build, so it is never dropped silently.
"""
import html, re

FALLBACK = 'more-guides'

# `start` is the lead article; `guides` holds hand-written link
# text, listed first in this order. Everything else is added automatically.
TOPICS = [
    {'id': 'business-planning', 'title': 'Business plans',
     'intro': 'Write a plan, test its assumptions and prepare it for a lender.',
     'start': ('business-plan-guide', 'Business Plan Guide'),
     'guides': {
         'business-plan-market-analysis': 'Research customers and competitors',
         'business-plan-executive-summary-example': 'Write the executive summary',
         'business-plan-examples': 'Find examples by industry',
         'how-to-start-a-business': 'Plan the steps before launch',
         'business-plan-financial-projections-service-example': 'Build service-business financial projections',
         'business-plan-for-a-loan': 'Prepare a plan for a lender'}},
    {'id': 'industry-business-plans', 'title': 'Business plans by industry',
     'intro': 'Worked examples with the costs, capacity and cash timing of each trade.',
     'start': ('bakery-business-plan', 'Bakery Business Plan'),
     'guides': {'record-label-business-plan': 'Record Label Business Plan'}},
    {'id': 'cash-flow', 'title': 'Cash flow & financial reporting',
     'intro': 'Plan upcoming cash, then compare the forecast with what actually happened.',
     'start': ('cash-flow-forecast-template-example', 'Cash Flow Forecast Guide'),
     'guides': {
         'operating-cash-flow-example': 'Calculate operating cash flow',
         'cash-flow-report-template-variance': 'Explain forecast versus actual cash',
         'owner-draw-cash-planning': 'Plan the timing of owner draws',
         'small-business-financial-statements': 'Read the three financial statements',
         'cost-of-goods-sold-example': 'Calculate inventory cost and gross margin',
         'cash-runway-template': 'Estimate cash runway'}},
    {'id': 'budgets-profit', 'title': 'Budgets, pricing & profit',
     'intro': 'Set a budget, price the work and check what is left after costs.',
     'start': ('small-business-budget-example', 'Small Business Budget Example'), 'guides': {}},
    {'id': 'inventory-purchasing', 'title': 'Inventory & purchasing',
     'intro': 'Plan the opening buy, track stock and review supplier performance.',
     'start': ('sales-inventory-tracking-small-business', 'Sales & Inventory Tracking Guide'),
     'guides': {
         'how-much-inventory-start-boutique': 'Budget a boutique opening order',
         'purchase-order-tracker': 'Track partial deliveries',
         'inventory-count-sheet': 'Count and reconcile stock',
         'supplier-scorecard-template': 'Review supplier delivery and quality',
         'supplier-quote-comparison': 'Compare supplier quotes',
         'reorder-point-small-business': 'Set a reorder point'}},
    {'id': 'orders-production', 'title': 'Orders & production',
     'intro': 'Track what customers are owed and what the team can produce or ship.',
     'start': ('track-small-business-orders', 'Small Business Order Tracking Guide'),
     'guides': {
         'track-partial-shipments-backorders': 'Track partial shipments and backorders',
         'release-reserved-stock-cancelled-orders': 'Release stock after cancellations',
         'production-schedule-template': 'Build a production schedule',
         'batch-lot-traceability-log': 'Trace production lots'}},
    {'id': 'operations-records', 'title': 'Operations & record keeping',
     'intro': 'Keep equipment, contracts, team capacity and daily records up to date.',
     'start': ('equipment-calibration-log', 'Equipment Calibration Log'), 'guides': {}},
    {'id': 'day7-reporting-cluster', 'title': 'Dashboards & KPI reporting',
     'intro': 'Define the metrics first, then choose a dashboard for the decision.',
     'start': ('kpi-dashboard-guide', 'KPI Dashboard Guide'),
     'guides': {
         'executive-kpi-dashboard': 'Review cash, delivery and capacity',
         'seo-dashboard-guide': 'Report search clicks and CTR',
         'marketing-dashboard-example': 'Review campaign costs and return',
         'crm-dashboard-example': 'Review pipeline value and win rates',
         'dashboard-design-guide': 'Choose layouts and charts',
         'power-bi-dashboard-examples': 'Model and refresh a Power BI report',
         'operations-dashboard-example': 'Track operating performance',
         'financial-dashboard-example': 'Build a financial dashboard',
         'nonprofit-dashboard-example': 'Report funding and program capacity'}},
    {'id': 'sales-crm', 'title': 'Sales & CRM',
     'intro': 'Choose how to capture leads, follow up and review the sales pipeline.',
     'start': ('crm-software-small-business', 'Small Business CRM Guide'),
     'guides': {
         'crm-for-solopreneurs': 'Set up a CRM for one person',
         'sales-automation-guide': 'Automate sales follow-up',
         'crm-automation-guide': 'Automate CRM records and tasks'}},
    {'id': 'marketing-content', 'title': 'Marketing & content planning',
     'intro': 'Set campaign goals, plan production and schedule content around your capacity.',
     'start': ('one-page-marketing-plan-example', 'One-Page Marketing Plan Example'),
     'guides': {
         'content-marketing-plan-template-capacity': 'Match content output to capacity',
         'content-calendar-clothing-brand': 'Build a clothing brand content calendar',
         'email-marketing-automation': 'Plan automated email sequences',
         'marketing-automation-small-business': 'Choose what to automate in marketing',
         'black-friday-marketing-plan-small-business': 'Plan a seasonal promotion'}},
    {'id': 'workflow-automation', 'title': 'Business automation',
     'intro': 'Map a workflow, decide where people approve work, and automate one step at a time.',
     'start': ('business-process-automation', 'Business Process Automation Guide'),
     'guides': {
         'workflow-automation-guide': 'Design triggers and approvals',
         'automation-tools-comparison': 'Compare automation tools',
         'finance-automation-guide': 'Automate finance handoffs',
         'hr-automation-guide': 'Automate onboarding tasks',
         'customer-service-automation': 'Route customer service requests'}},
    {'id': 'ai-small-business', 'title': 'AI for small business',
     'intro': 'Use AI for drafts, summaries and plans, with a person checking the result.',
     'start': ('how-to-run-a-one-person-business-with-ai', 'Run a One-Person Business With AI'), 'guides': {}},
    {'id': 'offline-software', 'title': 'Offline & subscription-free software',
     'intro': 'Compare one-time-purchase and offline tools with monthly subscriptions.',
     'start': ('best-offline-small-business-software', 'Best Offline Small Business Software'),
     'guides': {'why-one-time-purchase-offline-apps': 'Why choose one-time-purchase apps'}},
    {'id': 'daily-study', 'title': 'Daily, weekly & monthly planning',
     'intro': 'Pick a layout, fill it in and build a planning routine you can keep.',
     'start': ('daily-planner-complete-guide', 'Daily Planning Guide'),
     'guides': {
         'hourly-planner-best-free-digital-layouts': 'Choose an hourly layout',
         'adhd-planner-for-adults': 'Choose planning features for adult ADHD'}},
    {'id': 'dated-planners', 'title': '2026 & 2027 planners',
     'intro': 'Dated planners and free printables for the current and coming year.',
     'start': ('monthly-planner-2027', '2027 Monthly Planner'), 'guides': {}},
    {'id': 'planner-formats', 'title': 'Digital & printable planner formats',
     'intro': 'Choose a format based on your device, printing needs and how you keep records.',
     'start': ('offline-digital-planners-guide', 'Offline Digital Planner Guide'),
     'guides': {
         'best-digital-planner-for-ipad': 'Compare iPad planner formats and apps',
         'digital-planner-for-ipad-setup': 'Set up a digital planner on iPad',
         'planner-sizes-chart-printable-inserts': 'Check printable insert sizes',
         'a5-planner-sizes-layouts-digital-options': 'Choose an A5 layout',
         'create-your-own-printable-planner': 'Make a printable planner'}},
    {'id': 'study-homeschool', 'title': 'Study, school & homeschool',
     'intro': 'Plan classes, deadlines, revision and home learning.',
     'start': ('student-planner-guide', 'Student Planner Guide'),
     'guides': {
         'college-assignment-tracker': 'Track assignment deadlines',
         'homeschool-schedule-multiple-ages': 'Schedule learning across ages',
         'homeschool-attendance-tracker': 'Record homeschool attendance',
         'academic-planner-school-year': 'Plan a school year'}},
    {'id': 'goals-home-routines', 'title': 'Goals, habits & home routines',
     'intro': 'Set goals, clear your head and share the work at home.',
     'start': ('measurable-goal-setting-examples', 'SMART Goal Examples'), 'guides': {}},
]

# What a visitor wants to do -> the topics shown for it, in order. Every topic
# belongs to one goal. Icons are Lucide (ISC licence).
GOALS = [
    {'title': 'Start or fund a business', 'color': '#2563EB', 'topics': ['business-planning', 'industry-business-plans'],
     'icon': '<rect width="8" height="4" x="8" y="2" rx="1" ry="1" /> <path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2" /> <path d="M12 11h4" /> <path d="M12 16h4" /> <path d="M8 11h.01" /> <path d="M8 16h.01" />'},
    {'title': 'Manage money', 'color': '#0B7F56', 'topics': ['cash-flow', 'budgets-profit'],
     'icon': '<rect width="20" height="12" x="2" y="6" rx="2" /> <circle cx="12" cy="12" r="2" /> <path d="M6 12h.01M18 12h.01" />'},
    {'title': 'Run stock and operations', 'color': '#B4570A', 'topics': ['inventory-purchasing', 'orders-production', 'operations-records'],
     'icon': '<path d="M11 21.73a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16V8a2 2 0 0 0-1-1.73l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.73z" /> <path d="M12 22V12" /> <path d="m3.3 7 7.703 4.734a2 2 0 0 0 1.994 0L20.7 7" /> <path d="m7.5 4.27 9 5.15" />'},
    {'title': 'Get more customers', 'color': '#C0317A', 'topics': ['sales-crm', 'marketing-content', 'day7-reporting-cluster'],
     'icon': '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2" /> <circle cx="9" cy="7" r="4" /> <path d="M22 21v-2a4 4 0 0 0-3-3.87" /> <path d="M16 3.13a4 4 0 0 1 0 7.75" />'},
    {'title': 'Save time with software', 'color': '#7147D8', 'topics': ['workflow-automation', 'ai-small-business', 'offline-software'],
     'icon': '<rect width="8" height="8" x="3" y="3" rx="2" /> <path d="M7 11v4a2 2 0 0 0 2 2h4" /> <rect width="8" height="8" x="13" y="13" rx="2" />'},
    {'title': 'Plan my days and studies', 'color': '#06748C', 'topics': ['daily-study', 'dated-planners', 'planner-formats', 'study-homeschool', 'goals-home-routines'],
     'icon': '<circle cx="12" cy="12" r="4" /> <path d="M12 2v2" /> <path d="M12 20v2" /> <path d="m4.93 4.93 1.41 1.41" /> <path d="m17.66 17.66 1.41 1.41" /> <path d="M2 12h2" /> <path d="M20 12h2" /> <path d="m6.34 17.66-1.41 1.41" /> <path d="m19.07 4.93-1.41 1.41" />'},
]

# Order matters: specific subjects come before broad ones.
RULES = [(topic, re.compile(pattern)) for topic, pattern in [
    ('ai-small-business', r'\b(ai|chatgpt|claude|gemini)\b'),
    ('offline-software', r'\boffline\b.*\bsoftware\b|\bsubscriptions?\b|\bone time purchase\b'),
    ('business-planning', r'^(how to write an? |one page |simple |free )*(small )?business plan\b'
                          r'|\bstart a (small )?business\b|\bentrepreneur|\bstartup\b'),
    ('industry-business-plans', r'\bbusiness plan\b|\bhow to start an?\b'),
    ('day7-reporting-cluster', r'\bdashboards?\b|\bkpis?\b'),
    ('study-homeschool', r'homeschool|\b(students?|college|school|academic|exams?|study|teachers?|lessons?'
                         r'|classroom|homework|cornell|assignments?)\b|\bmemori[sz]'),
    ('budgets-profit', r'\b(budgets?|budgeting|profit|profits|profitability|margins?|pricing|prices?|revenue'
                       r'|break even|savings?|sinking funds?)\b'),
    ('sales-crm', r'\bcrm\b|\bsales (automation|pipeline|funnel|process|forecast)|\bleads?\b(?! time)|\bcustomer acquisition\b'),
    ('marketing-content', r'\b(marketing|content|social media|campaigns?|newsletter|seo)\b'),
    ('workflow-automation', r'\bautomat(e|ed|ion|ing)\b'),
    ('cash-flow', r'\b(cash|receivables?|payables?|balance sheet|financial|bookkeeping|cost of goods|income statement'
                  r'|owner draw|invoices?|invoicing|tax|taxes|accounting)\b'),
    ('orders-production', r'(?<!purchase )\borders?\b|\b(shipments?|shipping|backorders?|production|batch|lot number'
                          r'|traceability|fulfil+ment)\b'),
    ('inventory-purchasing', r'\b(inventory|stock|suppliers?|vendors?|purchase orders?|purchasing|reorder|consignment|parts)\b'),
    ('operations-records', r'\b(equipment|maintenance|calibration|contracts?|capacity|log|caregiver|sop)\b'),
    ('dated-planners', r'^(?!.*\bipad\b)(?=.*\b20\d\d\b).*\b(planners?|calendars?)\b'),
    ('goals-home-routines', r'\b(goals?|mission|habits?|routines?|reset|chores?|brain dump|cleaning|declutter\w*)\b|\bprocrastinat'),
    ('daily-study', r'\b(daily|day|hourly|weekly|monthly) (digital )?planners?\b|\b(weekly review|time block\w*|adhd|minimalist)\b'
                    r'|\bhow to use a planner\b|\bplanner ideas\b'),
    ('planner-formats', r'\b(ipad|a4|a5|inserts?|planner (format|sizes?|app)|printable planners?|digital planners?)\b'),
]]


def slug_of(url):
    return url.strip('/').split('/')[-1]


def words(text):
    return ' '.join(re.findall(r'[a-z0-9]+', text.lower()))


def topic_for(slug, title, explicit=''):
    """Return the topic id for an article, or FALLBACK when nothing fits."""
    if explicit:
        if explicit not in {topic['id'] for topic in TOPICS}:
            raise ValueError(f'journal/{slug}: unknown nexaly:topic "{explicit}"')
        return explicit
    for topic in TOPICS:
        if slug == topic['start'][0] or slug in topic['guides']:
            return topic['id']
    for text in (words(slug), words(title)):
        for ident, pattern in RULES:
            if pattern.search(text):
                return ident
    return FALLBACK


def short_label(title):
    """Drop the subtitle after a colon when the part before it can stand alone."""
    head = title.split(':')[0].strip()
    return head if len(head.split()) >= 3 else title


def group(articles):
    """articles: [{'url','title','topic'}] newest first -> {topic id: [article]}."""
    grouped = {topic['id']: [] for topic in TOPICS}
    grouped[FALLBACK] = []
    for article in articles:
        grouped[topic_for(slug_of(article['url']), article['title'], article.get('topic', ''))].append(article)
    return grouped


def render(articles):
    """Return (html, urls of articles that fit no topic).

    Goals and tabs are plain anchors to the topics, so every guide is reachable
    without JavaScript; the script in journal/index.html shows one topic at a time.
    """
    grouped = group(articles)
    esc = lambda text: html.escape(text, quote=True)
    topics = {topic['id']: topic for topic in TOPICS}
    topics[FALLBACK] = {'id': FALLBACK, 'title': 'More guides', 'intro': 'Other planning guides from the Journal.',
                        'start': ('', ''), 'guides': {}}
    more = {'title': 'See more guides', 'color': '#334155', 'topics': [FALLBACK], 'icon': GOALS[0]['icon']}
    goals = []
    for goal in GOALS + [more]:
        filled = [topics[ident] for ident in goal['topics'] if grouped[ident]]
        if filled:
            goals.append((goal, filled))

    lines = ['        <nav class="journal-goals" aria-label="Choose what you want to do">']
    for goal, filled in goals:
        lines.append(f'          <a href="#{filled[0]["id"]}" style="--c:{goal["color"]}">'
                     '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
                     f'stroke-linejoin="round" aria-hidden="true">{goal["icon"]}</svg><span>{esc(goal["title"])}</span></a>')
    lines.append('        </nav>')
    for goal, filled in goals:
        lines.append(f'        <div class="journal-goal" style="--c:{goal["color"]}">')
        lines.append(f'          <nav class="journal-topic-tabs" aria-label="{esc(goal["title"])} topics">')
        lines += [f'            <a href="#{topic["id"]}">{esc(topic["title"])}</a>' for topic in filled]
        lines.append('          </nav>')
        for topic in filled:
            lines += render_topic(topic, grouped[topic['id']], esc)
        lines.append('        </div>')
    return '\n'.join(lines), [article['url'] for article in grouped[FALLBACK]]


def render_topic(topic, articles, esc):
    """One topic: the lead and two more guides with covers, then the rest as links."""
    members = {slug_of(article['url']): article for article in articles}
    labels = dict(topic['guides'])
    lead, lead_label = topic['start']
    order = [slug for slug in labels if slug in members]
    order += [slug for slug in members if slug not in labels and slug != lead]
    if lead in members:
        labels[lead] = lead_label
        order.insert(0, lead)
    label = lambda slug: esc(labels.get(slug) or short_label(members[slug]['title']))
    ident = topic['id']
    lines = [
        f'          <section class="journal-topic" aria-labelledby="{ident}-title" id="{ident}">',
        f'            <h3 id="{ident}-title">{esc(topic["title"])}</h3>',
        f'            <p>{esc(topic["intro"])}</p>',
        '            <div class="journal-topic-lead">']
    for number, slug in enumerate(order[:3]):
        start = '' if number else '<small>Start here</small>'
        lines.append(f'              <a href="{esc(members[slug]["url"])}"><img src="{esc(members[slug]["img"])}" alt="" '
                     f'width="600" height="400" loading="lazy" decoding="async"><span><b>{label(slug)}</b>{start}</span></a>')
    lines.append('            </div>')
    rest = order[3:]
    if rest:
        lines += ['            <details>',
                  f'              <summary>{len(rest)} more guide{"s" if len(rest) != 1 else ""}</summary>',
                  '              <ul>']
        lines += [f'                <li><a href="{esc(members[slug]["url"])}">{label(slug)}</a></li>' for slug in rest]
        lines += ['              </ul>', '            </details>']
    lines.append('          </section>')
    return lines
