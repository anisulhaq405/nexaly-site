#!/usr/bin/env python3
"""Publish verified live changes, reserving each destination before delivery."""
import importlib.util
import json
import os
import io
import subprocess
import tempfile
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from PIL import Image, ImageOps, ImageChops, ImageStat

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('social_feed', ROOT / 'scripts/social-feed.py')
feed_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(feed_module)
video_spec = importlib.util.spec_from_file_location('social_video', ROOT / 'scripts/social-video.py')
video_module = importlib.util.module_from_spec(video_spec)
video_spec.loader.exec_module(video_module)
BRANCH = 'social-publish-state'
# A site-wide edit must not send dozens of posts at once or drain the Make allowance.
# Pages over the limit stay pending and go out on later runs, new pages first.
MAX_PAGES_PER_RUN = 5

class DeliveryStopped(Exception):
    """The Make scenario is not processing deliveries, so sending more is pointless."""
    def __init__(self, reason, status):
        super().__init__(reason)
        self.status = status

def deliver(webhook, payload):
    """Send one delivery and return the confirmed post ID."""
    req = urllib.request.Request(webhook, data=json.dumps(payload).encode(),
                                 headers={'Content-Type': 'application/json'}, method='POST')
    try:
        with urllib.request.urlopen(req, timeout=120) as response:
            body = response.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as error:
        body = error.read().decode('utf-8', 'replace')
        reason = f'HTTP {error.code}: {body[:200]!r}'
        # Make refuses these before a scenario runs, so nothing can have been published.
        if error.code in (404, 410, 429):
            raise DeliveryStopped(reason, 'rejected') from None
        raise RuntimeError(reason) from None
    if body.strip().lower() == 'accepted':
        # Make only queued the data. It could still be published when the scenario resumes.
        raise DeliveryStopped('Make queued the delivery without running the scenario', 'needs_review')
    try:
        result = json.loads(body)
    except ValueError:
        raise RuntimeError(f'Unexpected webhook response: {body[:200]!r}') from None
    if not isinstance(result, dict) or not result.get('postId') or result.get('revision') != payload['revision']:
        raise RuntimeError(f'Missing confirmed post ID: {body[:200]!r}')
    return str(result['postId'])

def now():
    return datetime.now(timezone.utc).isoformat()

def image_matches(live, authored):
    if live == authored:
        return True
    # Hostinger recompresses JPEGs without changing the pictured content. Compare
    # decoded pixels as well as bytes; reject changed aspect ratios or visible changes.
    try:
        with Image.open(io.BytesIO(live)) as a, Image.open(io.BytesIO(authored)) as b:
            a, b = ImageOps.exif_transpose(a), ImageOps.exif_transpose(b)
            if abs(a.width / a.height - b.width / b.height) > 0.01:
                return False
            a = a.convert('RGB').resize((128, 128))
            b = b.convert('RGB').resize((128, 128))
            delta = ImageStat.Stat(ImageChops.difference(a, b))
            return max(delta.mean) <= 1.5 and max(delta.rms) <= 3
    except Exception:
        return False

def run():
    webhook = os.environ.get('MAKE_NEXALY_SOCIAL_WEBHOOK_URL')
    if not webhook:
        print('Social delivery disabled: configure MAKE_NEXALY_SOCIAL_WEBHOOK_URL.')
        return
    destinations = os.environ.get('SOCIAL_DESTINATIONS', 'facebook,instagram,pinterest').split(',')
    # YouTube is published separately (long videos + Shorts per topic), so site auto-posts skip it.
    destinations = [d for d in destinations if d and d != 'youtube']
    if not set(destinations) <= {'facebook', 'instagram', 'pinterest', 'youtube'}:
        raise ValueError('Unsupported destination; configure it only after a successful publishing test.')
    feed = feed_module.build_feed()
    repository = os.environ['GITHUB_REPOSITORY']
    directory = Path(tempfile.mkdtemp(prefix='nexaly-social-'))
    def git(*args, required=True):
        result = subprocess.run(['git', *args], cwd=directory, text=True, capture_output=True)
        if required and result.returncode:
            # Do not echo command output containing credentials or private webhook data.
            raise RuntimeError('Git publication-state operation failed: ' + args[0])
        return result.stdout.strip()
    git('init')
    git('remote', 'add', 'origin', f'https://github.com/{repository}.git')
    header = subprocess.run(['git', 'config', '--get', 'http.https://github.com/.extraheader'],
                            cwd=ROOT, text=True, capture_output=True).stdout.strip()
    if header:
        git('config', 'http.https://github.com/.extraheader', header)
    git('config', 'user.name', 'NexalyPlanner Automation')
    git('config', 'user.email', 'automation@nexalyplanner.com')
    existing = git('ls-remote', '--heads', 'origin', BRANCH)
    if existing:
        git('fetch', '--depth=1', 'origin', BRANCH)
        git('checkout', '-B', BRANCH, 'FETCH_HEAD')
        state = json.loads((directory / 'state.json').read_text())
    else:
        git('checkout', '--orphan', BRANCH)
        state = {'version': 1, 'records': {}}
    def save(message):
        (directory / 'state.json').write_text(json.dumps(state, indent=2) + '\n')
        git('add', 'state.json', 'media', required=False)
        git('add', 'state.json')
        if not git('status', '--porcelain'):
            return
        git('commit', '-m', message)
        for attempt in range(3):
            result = subprocess.run(['git', 'push', 'origin', f'HEAD:refs/heads/{BRANCH}'],
                                    cwd=directory, capture_output=True)
            if result.returncode == 0:
                return
            # The workflow serializes all runs. Retry transport failures, and rebase
            # any independent remote changes; a conflict stops before another delivery.
            git('fetch', 'origin', BRANCH, required=False)
            remote = git('rev-parse', '--verify', 'FETCH_HEAD', required=False)
            if remote:
                git('rebase', 'FETCH_HEAD')
            time.sleep(2 * (attempt + 1))
        raise RuntimeError('Could not persist delivery reservation; no further posts sent.')
    test_url = os.environ.get('SOCIAL_TEST_URL', '')
    smoke_url = os.environ.get('SOCIAL_FIRST_TEST_URL', '')
    untouched_test = all(state['records'].get(smoke_url + '|' + d, {}).get('status') == 'baseline' for d in destinations)
    first_test = bool(smoke_url and (not state.get('firstTestCompleted') or untouched_test))
    if first_test and not test_url:
        test_url = smoke_url
    if test_url and test_url not in {item['url'] for item in feed['items']}:
        raise ValueError('Test URL must identify one existing editorial page')
    (directory / 'media').mkdir(exist_ok=True)
    if not existing:
        for item in feed['items']:
            for destination in destinations:
                if item['url'] != test_url:
                    state['records'][item['url'] + '|' + destination] = {
                        'revision': item['revision'], 'status': 'baseline'}
        save('Baseline existing editorial content without archive publishing')
    failures = []
    unresolved = 0
    pages_sent = 0
    deferred = 0
    stopped = False
    # Stable sort: pages never sent anywhere come before edited pages.
    ordered = sorted(feed['items'], key=lambda item: any(
        item['url'] + '|' + d in state['records'] for d in destinations))
    for item in ordered:
        if test_url and item['url'] != test_url:
            continue
        pending = []
        for destination in destinations:
            previous = state['records'].get(item['url'] + '|' + destination, {})
            if previous.get('status') in ('attempting', 'needs_review'):
                # Reported as a failure by the run that sent it; never retried automatically.
                unresolved += 1
            elif previous.get('status') == 'rejected' or previous.get('revision') != item['revision'] or (test_url == item['url'] and previous.get('status') == 'baseline'):
                pending.append(destination)
        if not pending:
            continue
        if stopped or pages_sent >= MAX_PAGES_PER_RUN:
            deferred += 1
            continue
        live = False
        problem = ''
        unreachable = False
        for attempt in range(12):
            unreachable = False
            try:
                req = urllib.request.Request(item['url'] + '?social_revision=' + item['revision'],
                                             headers={'Cache-Control': 'no-cache', 'User-Agent': 'NexalyPlanner-Live-Verification/1.0'})
                with urllib.request.urlopen(req, timeout=15) as response:
                    source = response.read().decode('utf-8')
                live = feed_module.content_hash(source) == item['contentHash']
                problem = '' if live else 'live page differs from the repository'
                if live:
                    with urllib.request.urlopen(item['imageSource'], timeout=15) as response:
                        live = image_matches(response.read(), (ROOT / item['imagePath']).read_bytes())
                        problem = '' if live else 'live image differs from the repository'
            except Exception as error:
                live = False
                problem = f'{type(error).__name__}: {error}'
                unreachable = isinstance(error, OSError) and not isinstance(error, urllib.error.HTTPError)
            if live:
                break
            time.sleep(15)
        if not live:
            failures.append(item['url'] + '|deployment-not-live')
            print('Not verified live:', item['url'], problem)
            if unreachable:
                print('::error::The live site could not be reached, so no further pages were checked.')
                break
            continue
        pages_sent += 1
        filename = item['revision'] + '.jpg'
        target = directory / 'media' / filename
        with Image.open(ROOT / item['imagePath']) as original:
            image = ImageOps.exif_transpose(original).convert('RGB')
            image = ImageOps.pad(image, (1200, 675), color='#f5f8f7')
            image.save(target, 'JPEG', quality=90, optimize=True)
        git('add', 'media/' + filename)
        if 'youtube' in pending:
            video_module.render_video(item, ROOT / item['imagePath'], directory / 'media' / (item['revision'] + '.mp4'))
            git('add', 'media/' + item['revision'] + '.mp4')
        save('Store immutable JPEG for confirmed live editorial content')
        media_url = f'https://raw.githubusercontent.com/{repository}/{BRANCH}/media/{filename}'
        for attempt in range(6):
            try:
                with urllib.request.urlopen(media_url, timeout=15) as response:
                    if response.status == 200:
                        break
            except Exception:
                if attempt == 5:
                    raise RuntimeError('Social JPEG is not publicly reachable; no delivery sent.')
                time.sleep(10)
        for destination in pending:
            key = item['url'] + '|' + destination
            state['records'][key] = {'revision': item['revision'], 'status': 'attempting', 'attemptedAt': now()}
            save('Reserve ' + destination + ' delivery')
            caption = item['title'] + '\n\n' + item['description']
            if destination == 'instagram':
                caption += '\n\nExplore the guide at NexalyPlanner.com — link in bio.\n#NexalyPlanner #DigitalPlanner #SmallBusinessTools'
            else:
                caption += '\n\nRead more: ' + item['url']
            destination_media = media_url.replace('.jpg', '.mp4') if destination == 'youtube' else media_url
            payload = dict(item, kind=destination, image=destination_media, caption=caption,
                           title=item['title'][:100], description=item['description'][:700])
            try:
                post_id = deliver(webhook, payload)
            except Exception as error:
                state['records'][key]['status'] = getattr(error, 'status', 'needs_review')
                reason = f'{type(error).__name__}: {error}'.replace(webhook, '[webhook]')
                state['records'][key]['reason'] = reason
                save('Flag ' + state['records'][key]['status'] + ' ' + destination + ' delivery')
                failures.append(key)
                print('Delivery failed', key, reason)
                if isinstance(error, DeliveryStopped):
                    stopped = True
                    break
            else:
                state['records'][key] = {'revision': item['revision'], 'status': 'published',
                                         'postId': post_id, 'publishedAt': now()}
                save('Record ' + destination + ' publication')
                print('Published', destination, item['url'], post_id)
    if first_test:
        state['firstTestCompleted'] = True
        save('Record initial smoke-test completion; uncertain deliveries retain review status')
    if unresolved:
        print(f'::warning::{unresolved} earlier deliveries still need review; they are not retried.')
    if deferred:
        print(f'::notice::{deferred} changed pages were left for a later run.')
    if stopped:
        print('::error::The Make scenario is not processing deliveries. Check that it is on, '
              'its credits and its connections. Remaining pages were not sent.')
    if failures:
        raise RuntimeError('Some deliveries need review: ' + ', '.join(failures))
    print('Social publication state saved. No duplicate archive deliveries.')

if __name__ == '__main__':
    run()
