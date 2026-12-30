#!/usr/bin/env python3
"""Check topic matching and the generated Journal "Explore by topic" section."""
import html, re
from pathlib import Path
from journal_topics import FALLBACK, GOALS, RULES, TOPICS, render, slug_of, topic_for, words

ids = [topic['id'] for topic in TOPICS]
assert len(ids) == len(set(ids)) and {ident for ident, _ in RULES} == set(ids)
assert sorted(ident for goal in GOALS for ident in goal['topics']) == sorted(ids), 'each topic needs one goal'

# The rules alone must agree with every hand-picked placement.
for topic in TOPICS:
    for slug in (topic['start'][0], *topic['guides']):
        found = next((ident for ident, pattern in RULES if pattern.search(words(slug))), FALLBACK)
        assert found == topic['id'], f'{slug}: rules say {found}, hand-picked {topic["id"]}'

# Articles that do not exist yet land under the right heading.
for slug, expected in {
    'gym-business-plan': 'industry-business-plans',
    'how-to-write-a-business-plan': 'business-planning',
    'weekly-planner-2028': 'dated-planners',
    'invoice-tracker-example': 'cash-flow',
    'supplier-lead-time-examples': 'inventory-purchasing',
    'purchase-order-approval': 'inventory-purchasing',
    'email-campaign-calendar-2027': 'marketing-content',
    'homeschool-planner-2027': 'study-homeschool',
    'habit-tracker-ideas': 'goals-home-routines',
    'something-unrelated': FALLBACK,
}.items():
    assert topic_for(slug, 'Untitled') == expected, f'{slug}: {topic_for(slug, "Untitled")}'
assert topic_for('something-unrelated', 'How to Reconcile Supplier Stock') == 'inventory-purchasing'
assert topic_for('gym-business-plan', 'Gym', 'cash-flow') == 'cash-flow'
try:
    topic_for('gym-business-plan', 'Gym', 'typo')
except ValueError:
    pass
else:
    raise AssertionError('an unknown nexaly:topic must fail the build')

# Removed lead articles are replaced; unmatched ones stay visible and escaped.
section, unassigned = render([
    {'url': '/journal/crm-for-solopreneurs/', 'title': 'CRM for Solopreneurs', 'img': '/a.jpg'},
    {'url': '/journal/something-unrelated/', 'title': 'Odd & Ends', 'img': '/b.jpg'}])
assert re.search(r'href="/journal/crm-for-solopreneurs/">.*?<small>Start here</small>', section)
assert 'crm-software-small-business' not in section and 'id="cash-flow"' not in section
assert unassigned == ['/journal/something-unrelated/'] and 'Odd &amp; Ends' in section and f'id="{FALLBACK}"' in section

# On the committed page every listed article is linked from exactly one topic.
page = (Path(__file__).resolve().parents[1] / 'journal/index.html').read_text()
topics, listing = page.split('id="journal-topic-list"', 1)[1].split('id="all-journal-articles"', 1)
linked = re.findall(r'href="(/journal/[^"]+/)"', topics)
cards = re.findall(r'class="pcard journal-card" href="(/journal/[^"]+/)"', listing)
assert cards and sorted(linked) == sorted(cards), set(linked) ^ set(cards)
labels = [html.unescape(re.sub(r'<small>.*?</small>|<[^>]+>', '', text))
          for text in re.findall(r'<a href="/journal/[^"]+/">(.*?)</a>', topics)]
anchors = set(re.findall(r'href="#([^"]+)"', topics))
assert anchors == set(re.findall(r'<section class="journal-topic"[^>]* id="([^"]+)"', topics)), 'a goal or tab points nowhere'
assert len(labels) == len(set(labels)), 'two topic links share the same text'
print(f'PASS: {len(cards)} articles, each linked from one of {topics.count("<h3 ")} topics')
