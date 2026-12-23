#!/usr/bin/env python3
"""Rebuild crawlable catalogues and metadata from published HTML; stdlib only."""
import argparse, hashlib, html, json, re, subprocess
from datetime import date
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
from seo_validate import validate
from journal_header import normalize_journal_header
from journal_topics import render as render_journal_topics
from home_goals import build as build_home_goals
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SITE = 'https://nexalyplanner.com'

class Document(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.source=source; self.elements=[]; self.stack=[]
        self.offsets=[0]
        for line in source.splitlines(True): self.offsets.append(self.offsets[-1]+len(line))
        self.feed(source)
    def handle_starttag(self, tag, attrs):
        line,col=self.getpos(); start=self.offsets[line-1]+col
        item={'tag':tag,'attrs':dict(attrs),'start':start,'open_end':start+len(self.get_starttag_text()),'end':None}
        self.elements.append(item)
        if tag not in {'meta','link','img','input','br','hr','source','area','base','embed','param','wbr','col'}: self.stack.append(item)
        else: item['end']=item['open_end']
    def handle_startendtag(self, tag, attrs): self.handle_starttag(tag,attrs)
    def handle_endtag(self, tag):
        line,col=self.getpos(); start=self.offsets[line-1]+col
        for i in range(len(self.stack)-1,-1,-1):
            if self.stack[i]['tag']==tag:
                item=self.stack[i];item['close_start']=start;item['end']=self.source.find('>',start)+1
                del self.stack[i:];break
    def find(self, tag, **attrs):
        return [e for e in self.elements if e['tag']==tag and all(e['attrs'].get(k)==v for k,v in attrs.items())]
    def inner(self,e): return self.source[e['open_end']:e.get('close_start',e['open_end'])]
    def meta(self,key):
        for e in self.find('meta'):
            if e['attrs'].get('name')==key or e['attrs'].get('property')==key:return e['attrs'].get('content','')
        return ''

def order_new_directory_cards(source, new_urls):
    """Promote newly published free planners within their existing category."""
    if not new_urls:
        return source
    doc = Document(source)
    cards = [node for node in doc.find('article')
             if 'directory-tool' in node['attrs'].get('class', '').split()]
    edits = []
    for section in doc.find('section'):
        if 'tool-category' not in section['attrs'].get('class', '').split():
            continue
        group = [card for card in cards
                 if section['open_end'] <= card['start'] < section['close_start']]
        def existing(card):
            links = Document(doc.inner(card)).find('a')
            return not any(SITE + link['attrs'].get('href', '') in new_urls for link in links)
        positions = [(card['start'], card['end']) for card in group]
        ordered = sorted(group, key=existing)
        for (start, end), card in zip(positions, ordered):
            if start != card['start']:
                edits.append((start, end, source[card['start']:card['end']]))
    for start, end, replacement in sorted(edits, reverse=True):
        source = source[:start] + replacement + source[end:]
    return source

def card_date(doc, existing=''):
    """Use recorded dates, never the build date; keep existing reading-time labels."""
    published=doc.meta('article:published_time') or doc.meta('date')
    modified=doc.meta('article:modified_time')
    for element in doc.find('script',type='application/ld+json'):
        try: data=json.loads(doc.inner(element))
        except ValueError: continue
        nodes=data if isinstance(data,list) else [data]
        for node in nodes:
            if not isinstance(node,dict): continue
            candidates=[node]+node.get('@graph',[])
            for item in candidates:
                if isinstance(item,dict) and item.get('@type') in ('BlogPosting','Article'):
                    published=published or item.get('datePublished')
                    modified=modified or item.get('dateModified')
    def parsed(value):
        try: return date.fromisoformat(str(value)[:10]) if value else None
        except ValueError: return None
    pub,mod=parsed(published),parsed(modified)
    chosen=mod if mod and (not pub or mod>pub) else pub
    if not chosen:return existing
    label=('Updated ' if chosen==mod and (not pub or mod>pub) else '')
    label+=chosen.strftime('%b')+' '+str(chosen.day)+', '+str(chosen.year)
    reading=re.search(r'\s*·\s*\d+\s*min\b',existing)
    return label+(reading[0] if reading else '')

def plain(s): return html.unescape(re.sub('<[^>]+>',' ',s)).strip()
def esc(s): return html.escape(str(s),quote=True)
def jsdata(source, render=False, journal_covers=None):
    code="const vm=require('node:vm'),fs=require('node:fs');const s=fs.readFileSync(0,'utf8');const c={};vm.createContext(c);vm.runInContext(s.slice(0,s.indexOf(\"fill('featTrack'\")),c,{timeout:1000});process.stdout.write(JSON.stringify(RESULT));"
    expr="{products:c.products,posts:c.posts}"
    if render:expr="{products:c.products.map((p,i)=>({cat:p.cat,html:c.cardHTML(p,i)})),posts:c.posts.map(p=>c.postHTML(p))}"
    if journal_covers is not None:
        covers=json.dumps(journal_covers)
        expr=f"c.posts.map(p=>c.postHTML({{...p,...({covers})[p.url]}}))"
    return json.loads(subprocess.run(['node','-e',code.replace('RESULT',expr)],input=source,text=True,capture_output=True,check=True).stdout)
def replace_inner(source, ident, contents):
    doc=Document(source); entries=[e for e in doc.elements if e['attrs'].get('id')==ident]
    if len(entries)!=1 or 'close_start' not in entries[0]: raise ValueError(f'Missing/duplicate listing container: {ident}')
    e=entries[0];return source[:e['open_end']]+'\n'+contents+'\n'+source[e['close_start']:]

def ensure_global_navigation(source):
    """Keep guide and free-tool hubs discoverable without duplicate menu entries."""
    source = re.sub(r'<footer\b.*?</footer>', lambda m: m[0].replace('VISA · Mastercard · PayPal', 'Payments handled by Polar'), source, flags=re.S)
    def update(match):
        nav = match.group(0)
        if 'class="links"' not in nav:
            return nav
        nav = re.sub(r'(<a\b[^>]*href="/tools/"[^>]*>).*?(</a>)', r'\1Free Planners\2', nav, flags=re.S)
        if not re.search(r'<a\b[^>]*href="/tools/"', nav):
            nav = re.sub(r'<a\b[^>]*href="/pricing/"[^>]*>Pricing</a>', lambda m:'<a href="/tools/">Free Planners</a>\n      '+m[0], nav, count=1)
        if '<a href="/guides/">Product Guides</a>' not in nav:
            nav = nav.replace('<a href="/journal/">Journal</a>', '<a href="/journal/">Journal</a>\n      <a href="/guides/">Product Guides</a>', 1)
        return nav
    return re.sub(r'<nav\b.*?</nav>', update, source, flags=re.S)
def has_product_schema(doc):
    """True when a hand-written (non-generated) JSON-LD block already describes the Product."""
    for element in doc.find('script',type='application/ld+json'):
        if element['attrs'].get('id')=='nexaly-seo':continue
        try:data=json.loads(doc.inner(element))
        except ValueError:continue
        nodes=data.get('@graph',[]) if isinstance(data,dict) and '@graph' in data else (data if isinstance(data,list) else [data])
        if any(isinstance(node,dict) and node.get('@type')=='Product' for node in nodes):return True
    return False
def product_node(doc,url,source,name,desc,org_id):
    """Product + Offer built only from facts already visible on the page (price meta, image, checkout link)."""
    price=doc.meta('product:price:amount')
    if not price:raise ValueError(f'{url}: product page needs product:price:amount for Product schema')
    image=doc.meta('og:image') or SITE+'/images/og-default.jpg'
    live=re.search(r'https://buy\.polar\.sh/[A-Za-z0-9_]+',source) is not None
    offer={'@type':'Offer','url':url,'price':price,'priceCurrency':doc.meta('product:price:currency') or 'USD',
           'availability':'https://schema.org/InStock' if live else 'https://schema.org/PreOrder',
           'itemCondition':'https://schema.org/NewCondition','seller':{'@type':'Organization','@id':org_id,'name':'Nexaly Planner','url':SITE+'/'}}
    return {'@type':'Product','@id':url+'#product','name':name,'description':desc,'image':image,
            'url':url,'brand':{'@type':'Brand','name':'Nexaly Planner'},'category':doc.meta('nexaly:category') or 'Digital planners',
            'offers':offer}
def has_faq_schema(doc):
    """True when a hand-written JSON-LD block already contains a FAQPage."""
    for element in doc.find('script',type='application/ld+json'):
        if element['attrs'].get('id')=='nexaly-seo':continue
        try:data=json.loads(doc.inner(element))
        except ValueError:continue
        nodes=data.get('@graph',[]) if isinstance(data,dict) and '@graph' in data else (data if isinstance(data,list) else [data])
        if any(isinstance(node,dict) and node.get('@type')=='FAQPage' for node in nodes):return True
    return False
def product_faq(source):
    """FAQPage entries built only from the visible product-page question block."""
    block=re.search(r'<div class="pd-faq">(.*?)</div>',source,re.S)
    if not block:return []
    pairs=re.findall(r'<details>\s*<summary>(.*?)</summary>(.*?)</details>',block.group(1),re.S)
    clean=lambda x:' '.join(plain(x).split())
    return [{'@type':'Question','name':clean(q),'acceptedAnswer':{'@type':'Answer','text':clean(a)}} for q,a in pairs if clean(q) and clean(a)]
def page_faq(source):
    """FAQPage entries built only from a page's visible question section."""
    clean=lambda x:' '.join(plain(x).split())
    pairs=[]
    qa=re.findall(r'<div class="qa">\s*<h[34][^>]*>(.*?)</h[34]>\s*(.*?)</div>',source,re.S)
    if qa:pairs=[(q,a) for q,a in qa if not clean(q).lower().startswith('still have')]
    else:
        head=re.search(r'<h([234])\b[^>]*>([^<]*(?:[Qq]uestions|FAQ)[^<]*)</h\1>',source)
        if not head:return []
        stop='<h2\\b' if head.group(1)=='2' else '<h[2-%s]\\b'%head.group(1)
        end=re.search(stop+r'|</article>|</main>|<aside\b|<footer\b',source[head.end():])
        sec=source[head.end():head.end()+(end.start() if end else len(source))]
        pairs=re.findall(r'<details[^>]*>\s*<summary[^>]*>(.*?)</summary>(.*?)</details>',sec,re.S)
        if not pairs:
            hs=list(re.finditer(r'<h([34])\b[^>]*>(.*?)</h\1>',sec,re.S))
            pairs=[(h.group(2),sec[h.end():hs[k+1].start() if k+1<len(hs) else len(sec)]) for k,h in enumerate(hs)]
        if not pairs:
            for p in re.findall(r'<p\b[^>]*>(.*?)</p>',sec,re.S):
                found=re.findall(r'<strong>(.*?\?)</strong>\s*(.*?)(?=<strong>|$)',p,re.S)
                if found:pairs+=found
                elif '<strong>' not in p:
                    q=None;ans=[]
                    for sentence in re.split(r'(?<=[.!?])\s+',clean(p)):
                        if sentence.endswith('?') and len(sentence)<200:
                            if q and ans:pairs.append((q,' '.join(ans)))
                            q,ans=sentence,[]
                        elif q:ans.append(sentence)
                    if q and ans:pairs.append((q,' '.join(ans)))
    out=[{'@type':'Question','name':clean(q),'acceptedAnswer':{'@type':'Answer','text':clean(a)}} for q,a in pairs if clean(q).endswith('?') and clean(a)]
    return out if len(out)>=2 else []
def metadata(source,url):
    doc=Document(source)
    heads=doc.find('head');titles=[e for e in doc.find('title') if heads and e['start'] < heads[0]['end']];h1=doc.find('h1')
    if len(heads)!=1 or len(h1)!=1:raise ValueError(f'{url}: expected one head and one H1')
    title=plain(doc.inner(titles[0])) if titles else plain(doc.inner(h1[0]))+' | Nexaly Planner'
    if not title: raise ValueError(f'{url}: empty title')
    desc=doc.meta('description')
    if not desc:
        paragraphs=[plain(doc.inner(e)) for e in doc.find('p') if e['start']>=h1[0]['end']]
        desc=next((p for p in paragraphs if len(p)>40),'')[:160]
    if not desc:raise ValueError(f'{url}: add a meaningful opening paragraph or description')
    replacements=[]
    for e in doc.elements:
        a=e['attrs']
        if e['start']>heads[0]['end']:continue
        if e['tag']=='title' or (e['tag']=='link' and a.get('rel')=='canonical') or (e['tag']=='meta' and (a.get('name') in {'description','twitter:title','twitter:description','twitter:card'} or a.get('property') in {'og:url','og:title','og:description'})):
            replacements.append((e['start'],e['end'],''))
    fallback_image='' if doc.meta('og:image') else f'<meta property="og:image" content="{SITE}/images/og-default.jpg">\n<meta name="twitter:image" content="{SITE}/images/og-default.jpg">\n'
    block=f'<title>{esc(title)}</title>\n<meta name="description" content="{esc(desc)}">\n<link rel="canonical" href="{url}">\n<meta property="og:url" content="{url}">\n<meta property="og:title" content="{esc(title)}">\n<meta property="og:description" content="{esc(desc)}">\n{fallback_image}<meta name="twitter:card" content="summary_large_image">\n<meta name="twitter:title" content="{esc(title)}">\n<meta name="twitter:description" content="{esc(desc)}">\n'
    # Keep the generated block in place on subsequent builds (idempotent).
    first=min(x[0] for x in replacements) if replacements else heads[0]['open_end']
    replacements.append((first,first,block))
    for start,end,value in sorted(replacements,key=lambda x:(x[0],x[1]),reverse=True):source=source[:start]+value+source[end:]
    # Adjacent removed metadata left whitespace; normalize only the head.
    end=source.index('</head>');source=re.sub(r'\n[ \t]*\n+','\n',source[:end])+source[end:]
    # Font CSS must not hold up storefront content on slow external connections.
    # Retain the same families/weights and a stylesheet fallback without JavaScript.
    if 'id="nexaly-fonts"' not in source:
        def defer_fonts(match):
            tag=match.group(0)
            return tag.replace('rel="stylesheet"', 'rel="stylesheet" id="nexaly-fonts" media="print" onload="this.media=\'all\';this.onload=null"')+'<noscript>'+tag+'</noscript>'
        source=re.sub(r'<link\b(?=[^>]*https://fonts\.googleapis\.com/css)(?=[^>]*rel="stylesheet")[^>]*>',defer_fonts,source)
    source=re.sub(r'<script id="nexaly-seo" type="application/ld\+json">[\s\S]*?</script>\n?','',source)
    crumbs=[{'@type':'ListItem','position':1,'name':'Home','item':SITE+'/'}]
    parts=url[len(SITE):].strip('/').split('/')
    if parts[0]:
        if len(parts)>1:
            section_names={'journal':'Journal','planners':'Products','guides':'Product Guides'}
            crumbs.append({'@type':'ListItem','position':2,'name':section_names.get(parts[0],parts[0].replace('-',' ').title()),'item':SITE+'/'+parts[0]+'/'})
        page_name='About Nexaly Planner' if url==SITE+'/about/' else plain(doc.inner(h1[0]))
        crumbs.append({'@type':'ListItem','position':len(crumbs)+1,'name':page_name,'item':url})
    org_id=SITE+'/#organization'
    graph=[{'@type':'WebPage','@id':url+'#webpage','url':url,'name':title,'description':desc,'isPartOf':{'@id':SITE+'/#website'}}, {'@type':'BreadcrumbList','itemListElement':crumbs}]
    if modified := doc.meta('nexaly:updated'):
        graph[0]['dateModified'] = date.fromisoformat(modified[:10]).isoformat()
    has_article_schema=False
    for element in doc.find('script',type='application/ld+json'):
        if element['attrs'].get('id')=='nexaly-seo':continue
        try:data=json.loads(doc.inner(element))
        except ValueError:continue
        nodes=data.get('@graph',[]) if isinstance(data,dict) and '@graph' in data else [data]
        if any(isinstance(node,dict) and node.get('@type') in ('BlogPosting','Article') for node in nodes):has_article_schema=True
    if url.startswith(SITE+'/journal/') and url != SITE+'/journal/' and not has_article_schema:
        published=doc.meta('article:published_time') or doc.meta('date')
        modified=doc.meta('article:modified_time') or published
        image=doc.meta('og:image') or SITE+'/images/og-default.jpg'
        article={'@type':'BlogPosting','@id':url+'#article','headline':plain(doc.inner(h1[0])),'description':desc,'image':image,'mainEntityOfPage':{'@id':url+'#webpage'},'author':{'@id':org_id},'publisher':{'@id':org_id},'inLanguage':'en-US'}
        if published:article['datePublished']=published[:10]
        if modified:article['dateModified']=modified[:10]
        graph.append(article)
    product_page=re.fullmatch(SITE+r'/planners/([^/]+)/',url)
    if product_page and product_page.group(1) not in ('digital-planners','business-operating-systems') and not has_product_schema(doc):
        graph.append(product_node(doc,url,source,plain(doc.inner(h1[0])),desc,org_id))
    if not has_faq_schema(doc):
        faq=product_faq(source) if product_page else []
        faq=faq or page_faq(source)
        if faq:graph.append({'@type':'FAQPage','@id':url+'#faq','mainEntity':faq})
    if url==SITE+'/':
        graph.extend([
            {'@type':'WebSite','@id':SITE+'/#website','url':SITE+'/','name':'Nexaly Planner','alternateName':['NexalyPlanner','Nexaly'],'publisher':{'@id':org_id}},
            {'@type':'Organization','@id':org_id,'name':'Nexaly Planner','alternateName':['NexalyPlanner','Nexaly'],'url':SITE+'/','logo':{'@type':'ImageObject','url':SITE+'/assets/img/logo-mark.png'},'sameAs':['https://www.instagram.com/nexalyplanner/','https://www.facebook.com/NexalyPlanner','https://www.tiktok.com/@nexalyplanner1','https://www.pinterest.com/NexalyPlanner/','https://x.com/Nexalyplanner','https://www.youtube.com/@NexalyPlanner']}
        ])
    if url==SITE+'/refund/':
        # Google's organization-level Option B links to the actual policy.
        # Do not turn conditional digital refunds into invented return terms.
        graph.append({'@type':'Organization','@id':org_id,'name':'Nexaly Planner','url':SITE+'/',
                      'hasMerchantReturnPolicy':{'@type':'MerchantReturnPolicy',
                                                '@id':SITE+'/refund/#return-policy',
                                                'merchantReturnLink':SITE+'/refund/'}})
    schema=json.dumps({'@context':'https://schema.org','@graph':graph},ensure_ascii=False).replace('<','\\u003c')
    source=source.replace('</head>','<script id="nexaly-seo" type="application/ld+json">'+schema+'</script>\n</head>')
    return source

DETAIL_PAGE = re.compile(r'(?:planners|guides|journal|tools)/[^/]+/index\.html')


def show_update_date(source, modified):
    day = date.fromisoformat(modified[:10])
    display = f'{day:%B} {day.day}, {day.year}'
    line = f'<p id="nexaly-last-updated">Last updated <time datetime="{day.isoformat()}">{display}</time></p>'
    source = re.sub(r'<p id="nexaly-last-updated">.*?</p>', '', source, count=1)
    return source.replace('</h1>', '</h1>' + line, 1)


def build(check=False, updated_on=None, updated_pages=()):
    files={p.relative_to(ROOT).as_posix():p.read_text() for p in ROOT.rglob('index.html') if not any(x.startswith('.') or x in {'node_modules','scripts','tests'} for x in p.relative_to(ROOT).parts)}
    for path in updated_pages:
        if not DETAIL_PAGE.fullmatch(path) or path not in files:
            raise ValueError(f'Expected a product, guide, journal or free planner detail page: {path}')
        source = files[path]
        doc = Document(source)
        key = 'article:modified_time' if path.startswith('journal/') else 'nexaly:updated'
        previous = doc.meta(key)
        if previous and updated_on < date.fromisoformat(previous[:10]):
            raise ValueError(f'Update date cannot move backwards: {path}')
        stamp = f'<meta property="{key}" content="{updated_on.isoformat()}">'
        for tag in reversed(doc.find('meta')):
            attrs = tag['attrs']
            if key in (attrs.get('name'), attrs.get('property')):
                source = source[:tag['start']] + source[tag['end']:]
        files[path] = source.replace('</head>', stamp + '</head>', 1)
    js=(ROOT/'assets/js/main.js').read_text();data=jsdata(js)
    validate(files, ROOT, Document, data)
    old_products={p['url']:p for p in data['products']};old_posts={p['url']:p for p in data['posts']}
    products=[];posts=[];public=[];warnings=[]
    known_path=ROOT/'assets/seo-pages.json'
    known=set(json.loads(known_path.read_text())) if known_path.exists() else None
    for path,source in sorted(files.items()):
        url=SITE+'/'+path.removesuffix('index.html');doc=Document(source)
        if 'noindex' in doc.meta('robots').lower() or doc.meta('nexaly:status').lower()=='draft':continue
        public.append(url)
        if re.fullmatch(r'journal/[^/]+/index.html',path):
            source=normalize_journal_header(source, Document)
        elif DETAIL_PAGE.fullmatch(path) and doc.meta('nexaly:updated'):
            source=show_update_date(source, doc.meta('nexaly:updated'))
        source=metadata(source,url);files[path]=source;doc=Document(source)
        relative=url[len(SITE):];title=plain(doc.inner(doc.find('h1')[0]));desc=doc.meta('description');image=doc.meta('og:image')
        image=image.removeprefix(SITE) if image.startswith(SITE+'/') else image
        if re.fullmatch(r'planners/[^/]+/index.html',path) and '/digital-planners/' not in relative and '/business-operating-systems/' not in relative:
            if relative in old_products:p=dict(old_products[relative])
            else:
                price=doc.meta('product:price:amount')
                for e in doc.find('script',type='application/ld+json'):
                    try:
                        s=json.loads(doc.inner(e))
                        if s.get('@type')=='Product' and isinstance(s.get('offers'),dict):price=price or s['offers'].get('price')
                    except (ValueError,AttributeError):pass
                if price is None or price=='':raise ValueError(f'{path}: product needs its real price in Product offers or product:price:amount')
                checkout=next((e['attrs']['href'] for e in doc.find('a') if urlsplit(e['attrs'].get('href','')).hostname=='buy.polar.sh'),'')
                p={'title':title,'desc':desc,'price':float(price),'img':image,'url':relative,'cat':doc.meta('nexaly:category') or 'Products','video':'','buyUrl':checkout,'m1':'#E5EDF2','m2':'#D8E5E8'}
            if doc.meta('nexaly:listing')=='directory' and doc.meta('nexaly:checkout')=='pending':
                p['directoryOnly']=True
            else:
                p.pop('directoryOnly',None)
            products.append(p)
        elif re.fullmatch(r'journal/[^/]+/index.html',path):
            p=dict(old_posts.get(relative,{}));p.update(url=relative)
            p.update(title=title, excerpt=desc, img=image)
            p['alt']=doc.meta('og:image:alt') or next((e['attrs'].get('alt') for e in doc.find('img') if e['attrs'].get('src','').removeprefix(SITE)==image and e['attrs'].get('alt')), title)
            p.setdefault('tag','Planning Guides');p['date']=card_date(doc,p.get('date',''))
            p['_order']=doc.meta('article:published_time') or doc.meta('date') or ''
            posts.append(p)
        for e in doc.find('script',type='application/ld+json'):
            try:json.loads(doc.inner(e))
            except ValueError:raise ValueError(f'{path}: invalid JSON-LD')
    files={path:ensure_global_navigation(source) for path,source in files.items()}
    # Count published entries from the same directories visitors browse.
    if known is not None:
        files['tools/index.html'] = order_new_directory_cards(
            files['tools/index.html'], set(public) - known
        )
    directory = Document(files['tools/index.html'])
    public_urls = set(public)
    free_tools = set()
    for card in directory.find('article'):
        if 'directory-tool' not in card['attrs'].get('class', '').split():
            continue
        for link in Document(directory.inner(card)).find('a'):
            href = link['attrs'].get('href', '')
            if re.fullmatch(r'/tools/[^/]+/', href) and SITE + href in public_urls:
                free_tools.add(href)
    home_products = [p for p in products if not p.get('directoryOnly')]
    homepage = files['index.html']
    # Homepage goals and planner search are generated from the same hub cards.
    goal_section, files['assets/home-planners.json'] = build_home_goals(directory)
    homepage = replace_inner(homepage, 'home-goal-list', goal_section)
    for ident, count, noun in (
        ('home-free-planner-count', len(free_tools), 'planner'),
        ('home-product-count', len(home_products), 'product'),
    ):
        label = f'View all {count} {noun}{"s" if count != 1 else ""}'
        homepage = replace_inner(homepage, ident, label)
    for name in ('home-discovery.js', 'analytics.js'):
        script_version = hashlib.sha256((ROOT/'assets/js'/name).read_bytes()).hexdigest()[:12]
        homepage = re.sub(r'(/assets/js/'+re.escape(name)+r')(?:\?[^"\s>]*)?', lambda m:m[1]+'?v='+script_version, homepage)
    files['index.html'] = homepage
    tools = files['tools/index.html']
    files['tools/index.html'] = replace_inner(
        tools, 'search-status', f'{len(free_tools)} planner{"s" if len(free_tools) != 1 else ""}'
    )
    # Preserve merchandising order; new entries appear first.
    products.sort(key=lambda p:(bool(p.get('directoryOnly')),p['url'] in old_products,list(old_products).index(p['url']) if p['url'] in old_products else p['url']))
    posts.sort(key=lambda p:(0 if known is not None and SITE+p['url'] not in known else 1, list(old_posts).index(p['url']) if p['url'] in old_posts else len(old_posts)))
    for p in posts:p.pop('_order',None)
    js=re.sub(r'var products = \[[\s\S]*?\];\s*var posts = ',lambda m:'var products = '+json.dumps(products,ensure_ascii=False,indent=2)+';\nvar posts = ',js,count=1)
    js=re.sub(r'var posts = \[[\s\S]*?\];\s*var heartSvg',lambda m:'var posts = '+json.dumps(posts,ensure_ascii=False,indent=2)+';\nvar heartSvg',js,count=1)
    if jsdata(js)!={'products':products,'posts':posts}:raise ValueError('Catalogue update failed')
    rendered=jsdata(js,True)
    for path,ident,cat in [('index.html','featTrack',None),('planners/index.html','allCards',None),('planners/digital-planners/index.html','allCards','Digital Planners'),('planners/business-operating-systems/index.html','allCards','Business Operating Systems')]:
        cards=rendered['products'];cards=cards[:8] if path=='index.html' else cards
        files[path]=replace_inner(files[path],ident,'\n'.join(p['html'] for p in cards if not cat or p['cat']==cat))
    files['index.html']=replace_inner(files['index.html'],'homePosts','\n'.join(rendered['posts'][:4]))
    journal_covers={}
    for post in posts:
        article=Document(files[post['url'].strip('/')+'/index.html'])
        for node in article.find('img'):
            attrs=node['attrs']
            if 'data-journal-card-cover' in attrs:
                journal_covers[post['url']]={'img':esc(attrs['src']), 'alt':esc(attrs['alt'])}
                break
    journal_cards=jsdata(js,journal_covers=journal_covers)
    files['journal/index.html']=replace_inner(files['journal/index.html'],'journalPosts','\n'.join(journal_cards)).rstrip('\n')+'\n'
    topic_sections,unassigned=render_journal_topics([
        {'url':p['url'],'title':p['title'],'img':html.unescape(journal_covers.get(p['url'],{}).get('img',p['img'])),
         'topic':Document(files[p['url'].strip('/')+'/index.html']).meta('nexaly:topic')} for p in posts])
    files['journal/index.html']=replace_inner(files['journal/index.html'],'journal-topic-list',topic_sections)
    # Bust the cache on pages that render changing catalogues on load.
    # Other pages receive shared script updates through normal JS revalidation.
    version=hashlib.sha256(js.encode()).hexdigest()[:12]
    # Planned listings follow the regular catalogue so the home carousel can
    # keep the same assets when only a checkout-pending listing is added.
    home_js=re.sub(r'var products = \[.*?\];\s*var posts = ',lambda m:'var products = '+json.dumps([p for p in products if not p.get('directoryOnly')],ensure_ascii=False,indent=2)+';\nvar posts = ',js,count=1,flags=re.S)
    home_version=hashlib.sha256(home_js.encode()).hexdigest()[:12]
    for path in ('index.html','planners/index.html','planners/digital-planners/index.html'):
        page_version=home_version if path=='index.html' else version
        files[path]=re.sub(r'(/assets/js/main\.js)(?:\?[^"\s>]*)?',lambda m:m[1]+'?v='+page_version,files[path])
    files['assets/js/main.js']=js
    # Preserve the full CSS cascade while avoiding a blocking homepage round trip.
    # Other pages continue to use the shared, cacheable stylesheet.
    css=(ROOT/'assets/css/style.css').read_text()
    css_version=hashlib.sha256(css.encode()).hexdigest()[:12]
    for path in files:
        if path.endswith('index.html'):
            files[path]=re.sub(r'(/assets/css/style\.css)(?:\?[^\"\s>]*)?', lambda m:m[1]+'?v='+css_version, files[path])
    for tool_name in ('free-tools.css','small-tools.css','planner-library.css','next-planner-ux.css','keyword-workflows.css','final-ten.css'):
        tool_css=ROOT/'assets/css'/tool_name
        if tool_css.exists():
            tool_version=hashlib.sha256(tool_css.read_bytes()).hexdigest()[:12]
            for path in files:
                if path.endswith('index.html'):
                    pattern=r'(/assets/css/'+re.escape(tool_name)+r')(?:\?[^\"\s>]*)?'
                    files[path]=re.sub(pattern, lambda m:m[1]+'?v='+tool_version, files[path])
    for tool_name in ('small-tools-models.js','next-tools-models.js','small-tools-ui.js','tools-directory.js','next-planner-ux.js','keyword-workflows-models.js','keyword-workflows-preview.js','free-planner-tables.js','final-ten-models.js','final-ten-ux.js'):
        tool_js=ROOT/'assets/js'/tool_name
        if tool_js.exists():
            tool_version=hashlib.sha256(tool_js.read_bytes()).hexdigest()[:12]
            for path in files:
                if path.startswith('tools/') and path.endswith('index.html'):
                    pattern=r'(/assets/js/'+re.escape(tool_name)+r')(?:\?[^\"\s>]*)?'
                    files[path]=re.sub(pattern, lambda m:m[1]+'?v='+tool_version, files[path])
    if re.search(r'url\(|@import|</style',css,re.I):
        raise ValueError('Homepage inline CSS needs URL/HTML escaping review')
    logo_rules=[]
    for name in ('logo-mark.png','logo-light.png'):
        png=(ROOT/'assets/img'/name).read_bytes()
        if png[:8]!=b'\x89PNG\r\n\x1a\n':raise ValueError('Logo dimensions need PNG review')
        width,height=int.from_bytes(png[16:20],'big'),int.from_bytes(png[20:24],'big')
        logo_rules.append(f'.brand-mark[src="/assets/img/{name}"]{{aspect-ratio:{width}/{height}}}')
    home_style='<style id="nexaly-home-styles">'+css+'</style><style id="nexaly-home-image-space">'+''.join(logo_rules)+'</style>'
    if 'id="nexaly-home-styles"' in files['index.html']:
        files['index.html']=re.sub(r'<style id="nexaly-home-styles">[\s\S]*?</style>(?:<style id="nexaly-home-image-space">[\s\S]*?</style>)?',lambda m:home_style,files['index.html'],count=1)
    else:
        files['index.html'],count=re.subn(r'<link rel="stylesheet" href="/assets/css/style\.css(?:\?[^"\s>]*)?">',lambda m:home_style,files['index.html'],count=1)
        if count!=1:raise ValueError('Homepage shared CSS link missing or duplicated')
    # No made-up lastmod dates: omit when the content modification date is unknown.
    def sitemap_entry(u):
        path='index.html' if u==SITE+'/' else u[len(SITE):].strip('/')+'/index.html'
        doc=Document(files[path]);modified=doc.meta('article:modified_time') or doc.meta('nexaly:updated')
        suffix='<lastmod>'+esc(modified[:10])+'</lastmod>' if modified else ''
        return '  <url><loc>'+esc(u)+'</loc>'+suffix+'</url>\n'
    files['sitemap.xml']='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(sitemap_entry(u) for u in sorted(public))+'</urlset>\n'
    robots=(ROOT/'robots.txt').read_text() if (ROOT/'robots.txt').exists() else 'User-agent: *\nAllow: /\n'
    if re.search(r'^Sitemap:',robots,re.M):robots=re.sub(r'^Sitemap:.*$', 'Sitemap: '+SITE+'/sitemap.xml',robots,flags=re.M)
    else:robots+='\nSitemap: '+SITE+'/sitemap.xml\n'
    files['robots.txt']=robots
    files['assets/seo-pages.json']=json.dumps(sorted(public),indent=2)+'\n'
    # Header search covers free planners and product guides too (loaded on demand by main.js).
    search_index=[]
    for u in sorted(public):
        rel=u[len(SITE):]
        kind='Free planner' if re.fullmatch(r'/tools/[^/]+/',rel) else 'Product guide' if re.fullmatch(r'/guides/[^/]+/',rel) else None
        if not kind:continue
        d=Document(files[rel.strip('/')+'/index.html']);img=d.meta('og:image') or '/images/og-default.jpg'
        search_index.append({'title':plain(d.inner(d.find('h1')[0])),'desc':d.meta('description'),'url':rel,'img':img.removeprefix(SITE),'kind':kind})
    files['assets/search-index.json']=json.dumps(search_index,ensure_ascii=False,separators=(',',':'))+'\n'
    ET.fromstring(files['sitemap.xml'])
    warnings=validate({p:s for p,s in files.items() if p.endswith('index.html')}, ROOT, Document, {'products':products,'posts':posts}, generated=True)
    changes=[p for p,s in files.items() if not (ROOT/p).exists() or (ROOT/p).read_text()!=s]
    if check and changes:raise ValueError('SEO output is stale: '+', '.join(changes))
    if not check:
        for p in changes:(ROOT/p).write_text(files[p])
    print(json.dumps({'pages':len(public),'products':len(products),'journals':len(posts),'updated':changes,'journals_without_topic':unassigned,'warnings':warnings},indent=2))

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--updated-on', type=date.fromisoformat)
    parser.add_argument('updated_pages', nargs='*', metavar='PAGE')
    args=parser.parse_args()
    if bool(args.updated_on) != bool(args.updated_pages) or (args.check and args.updated_pages):
        parser.error('Use --updated-on YYYY-MM-DD with updated page paths in write mode.')
    build(args.check, args.updated_on, args.updated_pages)
