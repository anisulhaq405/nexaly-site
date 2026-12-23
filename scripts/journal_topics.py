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

# Display order. `start` is the lead article; `guides` holds hand-written link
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
         'ipad-planner-app-buying-guide': 'Compare iPad planner formats',
         'ipad-digital-planner-setup-guide': 'Set up a digital planner on iPad',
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
    """Return (html, urls of articles that fit no topic)."""
    grouped = group(articles)
    fallback = {'id': FALLBACK, 'title': 'More guides', 'intro': 'Other planning guides from the Journal.',
                'start': ('', ''), 'guides': {}}
    esc = lambda text: html.escape(text, quote=True)
    sections = []
    for topic in TOPICS + [fallback]:
        members = {slug_of(article['url']): article for article in grouped[topic['id']]}
        if not members:
            continue
        labels = dict(topic['guides'])
        lead, lead_label = topic['start']
        order = [slug for slug in labels if slug in members]
        order += [slug for slug in members if slug not in labels and slug != lead]
        if lead not in members:  # the lead article was removed or moved
            lead = order.pop(0)
            lead_label = short_label(members[lead]['title'])
        link = lambda slug, label: f'<a href="{esc(members[slug]["url"])}">{esc(label)}</a>'
        title, ident = esc(topic['title']), topic['id']
        lines = [
            f'          <section class="journal-topic" aria-labelledby="{ident}-title" id="{ident}">',
            '            <div>',
            f'              <h3 id="{ident}-title">{title}</h3>',
            f'              <p>{esc(topic["intro"])}</p>',
            f'              <p class="journal-topic-start">Start with {link(lead, lead_label)}</p>',
            '            </div>']
        if order:
            lines += [
                '            <details>',
                f'              <summary>Related guides ({len(order)})</summary>',
                f'              <ul aria-label="{title} related guides">']
            lines += [f'              <li>{link(slug, labels.get(slug) or short_label(members[slug]["title"]))}</li>'
                      for slug in order]
            lines += ['            </ul>', '            </details>']
        lines.append('          </section>')
        sections.append('\n'.join(lines))
    return '\n'.join(sections), [article['url'] for article in grouped[FALLBACK]]
