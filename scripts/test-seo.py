"""Regression tests in an isolated copy; fixtures never reach the storefront."""
import json, shutil, subprocess, tempfile, re
from pathlib import Path
root=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory(prefix='nexaly-seo-test-') as directory:
    target=Path(directory)/'site'
    shutil.copytree(root,target,ignore=shutil.ignore_patterns('.git','node_modules'))
    def run(ok=True,*args):
        result=subprocess.run(['python3',str(target/'scripts/seo-build.py'),*args],capture_output=True,text=True)
        assert (result.returncode==0)==ok,result.stdout+result.stderr
        return result
    protected={p.relative_to(target):p.read_bytes() for p in target.glob('planners/*/index.html') if p.parent.name not in {'digital-planners','business-operating-systems'}}
    protected.update({Path(p):(target/p).read_bytes() for p in ['pricing/index.html','bundles/index.html','cloudflare-worker/worker.js','assets/css/style.css']})
    def regions(source):
        return re.findall(r'<(?:header|footer)\b[\s\S]*?</(?:header|footer)>',source)
    regions_before={p.relative_to(target):regions(p.read_text()) for p in target.rglob('index.html')}
    js_before=(target/'assets/js/main.js').read_text()
    run();run(True,'--check')
    # Link-only policy markup must not invent shipping or refund commitments.
    refund=(target/'refund/index.html').read_text()
    graph=json.loads(re.search(r'<script id="nexaly-seo" type="application/ld\+json">(.*?)</script>',refund,re.S)[1])['@graph']
    policies=[node['hasMerchantReturnPolicy'] for node in graph if 'hasMerchantReturnPolicy' in node]
    assert len(policies)==1 and policies[0]['merchantReturnLink']=='https://nexalyplanner.com/refund/'
    assert set(policies[0])=={'@type','@id','merchantReturnLink'},'policy markup invented return terms'
    for p,value in protected.items():assert (target/p).read_bytes()==value,str(p)+' product changed'
    for p,value in regions_before.items():assert regions((target/p).read_text())==value,str(p)+' header/footer changed'
    js_after=(target/'assets/js/main.js').read_text()
    assert js_before.split('var heartSvg',1)[1]==js_after.split('var heartSvg',1)[1],'storefront or payment logic changed'
    def page(title,extra='',body=''):
        return '<html><head><title>'+title+'</title><meta name="description" content="Details for '+title+'"><meta property="og:image" content="https://nexalyplanner.com/images/og-default.jpg">'+extra+'</head><body><h1>'+title+'</h1><p>A meaningful introduction for this isolated publishing fixture.</p>'+body+'</body></html>'
    article=target/'journal/seo-test-article/index.html';article.parent.mkdir()
    home_path=target/'index.html'
    tools_path=target/'tools/index.html'
    original_directory=tools_path.read_text()
    initial_free_count=int(re.search(r'View all (\d+) planners',home_path.read_text())[1])
    initial_product_count=int(re.search(r'View all (\d+) products',home_path.read_text())[1])
    tool=target/'tools/seo-test-tool/index.html';tool.parent.mkdir()
    tool.write_text(page('Test free planner'))
    fixture_card='<article class="directory-tool"><a href="/tools/seo-test-tool/">Test free planner</a></article>'
    cash_start=original_directory.index('<section class="tool-category" id="cashflow"')
    card_end=original_directory.index('</article>',cash_start)+len('</article>')
    directory=original_directory[:card_end]+fixture_card+original_directory[card_end:]
    tools_path.write_text(directory.replace('</main>',fixture_card+'</main>',1))
    article.write_text(page('Test article','<link rel="canonical" href="https://wrong.example/">'))
    run()
    assert f'View all {initial_free_count+1} planners' in home_path.read_text()
    cash_section=tools_path.read_text().split('<section class="tool-category" id="cashflow"',1)[1]
    assert '/tools/seo-test-tool/' in cash_section.split('</article>',1)[0]
    assert 'https://nexalyplanner.com/journal/seo-test-article/' in article.read_text()
    assert '/journal/seo-test-article/' in (target/'index.html').read_text()
    # A new article is linked under its Journal topic without editing the hub.
    def topic_block(ident):
        found=re.search(r'<section class="journal-topic"[^>]* id="'+ident+r'">.*?</section>',(target/'journal/index.html').read_text(),re.S)
        return found[0] if found else ''
    assert '/journal/seo-test-article/' in topic_block('marketing-content')
    article.write_text(page('Updated article','<meta property="og:image:alt" content="Accurate new image description"><meta name="nexaly:topic" content="cash-flow">'))
    run();run(True,'--check')
    assert '/journal/seo-test-article/' in topic_block('cash-flow') and '/journal/seo-test-article/' not in topic_block('marketing-content')
    catalog=(target/'assets/js/main.js').read_text()
    assert '"title": "Updated article"' in catalog and '"alt": "Accurate new image description"' in catalog
    # New and refreshed journal cards must derive dates without inventing them.
    article.write_text(page('Dated article','<meta property="article:published_time" content="2026-09-14">'))
    run()
    assert 'Sep 14, 2026' in (target/'index.html').read_text()
    article.write_text(page('Dated article','<meta property="article:published_time" content="2026-09-14"><meta property="article:modified_time" content="2026-09-15">'))
    run();run(True,'--check')
    assert 'Updated Sep 15, 2026' in (target/'index.html').read_text()
    article.write_text(page('Dated article','<script type="application/ld+json">{"@type":"BlogPosting","dateModified":"2026-09-16"}</script>'))
    run()
    assert 'Updated Sep 16, 2026' in (target/'index.html').read_text()
    product=target/'planners/seo-test-product/index.html';product.parent.mkdir()
    good=page('Test product','<meta property="product:price:amount" content="12.50"><meta name="nexaly:category" content="Business Operating Systems">','<a href="https://buy.polar.sh/test-fixture-only">Buy</a>')
    for bad in [
        good.replace('<a href="https://buy.polar.sh/test-fixture-only">Buy</a>',''),
        good.replace('/images/og-default.jpg','/images/missing-fixture.png'),
        good.replace('content="12.50"','content="NaN"'),
        good.replace('</body>','<a href="/missing-fixture/">Broken</a></body>'),
        good.replace('</body>','<header><a href="/products/business-operating-system/">Legacy broken link</a></header></body>')]:
        product.write_text(bad)
        before=(target/'assets/js/main.js').read_text()
        run(False)
        assert before==(target/'assets/js/main.js').read_text(),'failed build wrote catalogue'
    product.write_text(good);run()
    assert f'View all {initial_product_count+1} products' in home_path.read_text()
    assert '/planners/seo-test-product/' in (target/'planners/business-operating-systems/index.html').read_text()
    assert '"buyUrl": "https://buy.polar.sh/test-fixture-only"' in (target/'assets/js/main.js').read_text()
    product.write_text(good.replace('</head>','<meta name="robots" content="noindex"></head>'))
    run()
    assert '/planners/seo-test-product/' not in (target/'sitemap.xml').read_text()
    assert '/planners/seo-test-product/' not in (target/'planners/index.html').read_text()
    product.unlink();article.unlink();tool.unlink();tools_path.write_text(original_directory)
    run();run(True,'--check')
    assert f'View all {initial_free_count} planners' in home_path.read_text()
    assert f'View all {initial_product_count} products' in home_path.read_text()
    assert '/journal/seo-test-article/' not in (target/'sitemap.xml').read_text()
    assert '/journal/seo-test-article/' not in (target/'journal/index.html').read_text()
    # A later shared CSS edit must invalidate and refresh the homepage snapshot.
    css=target/'assets/css/style.css'
    original_css=css.read_text()
    css.write_text(original_css+'\n/* homepage synchronization regression */\n')
    run(False,'--check');run();run(True,'--check')
    home=(target/'index.html').read_text()
    assert '/* homepage synchronization regression */' in home
    assert 'href="/assets/css/style.css' not in home
    css.write_text(original_css);run();run(True,'--check')
print('PASS: protected products/header/footer/payment logic; idempotence; journal refresh; product checkout/image/price; broken links; draft exclusion; deletion; failed-build isolation')
