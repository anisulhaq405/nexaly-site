"""End-to-end check of bundle-delivery/ with PHP's built-in server and a throwaway data folder."""
import base64, hashlib, hmac, json, os, re, subprocess, tempfile, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = 'http://127.0.0.1:8137/bundle-delivery/'
KEY = b'0123456789abcdef0123456789abcdef'
SECRET = 'whsec_' + base64.b64encode(KEY).decode()
BUNDLE3 = '1d742623-124b-4de4-81a2-9f1d2f41e4e2'


def http(url, data=None, headers=None):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data, headers or {})) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


def send(event, key=KEY, age=0):
    body = json.dumps(event).encode()
    ts = str(int(time.time()) - age)
    sig = base64.b64encode(hmac.new(key, f'msg.{ts}.'.encode() + body, hashlib.sha256).digest()).decode()
    return http(BASE + 'webhook.php', body, {'webhook-id': 'msg', 'webhook-timestamp': ts, 'webhook-signature': 'v1,' + sig, 'Content-Type': 'application/json'})[0]


def order(oid, reference='', product=BUNDLE3, kind='order.paid', status='paid', checkout=None):
    return {'type': kind, 'data': {'id': oid, 'paid': True, 'status': status, 'product_id': product, 'checkout_id': checkout, 'customer': {'email': 'buyer@example.com'}, 'metadata': {'reference_id': reference}}}


page = (ROOT / 'bundles/index.html').read_text(encoding='utf-8')
picker = re.findall(r'^\{id:"(\w+)"', page, re.M)
lib = (ROOT / 'bundle-delivery/lib.php').read_text(encoding='utf-8')
delivery = re.findall(r"^    '(\w+)' => '\D", lib, re.M)
assert picker == delivery, 'The /bundles/ picker and delivery list differ'

with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    (tmp / 'files').mkdir()
    (tmp / 'files/student.zip').write_bytes(b'PK-student')
    (tmp / 'files/sales.zip').write_bytes(b'PK-sales')
    log = tmp / 'mail.txt'
    log.touch()
    env = {**os.environ, 'NEXALY_BUNDLE_DIR': str(tmp), 'NEXALY_BUNDLE_MAIL_LOG': str(log),
           'NEXALY_SETUP_HASH': hashlib.sha256(b'setup-code').hexdigest()}
    server = subprocess.Popen(['php', '-S', '127.0.0.1:8137', '-t', str(ROOT)], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(50):
            try:
                http(BASE); break
            except urllib.error.URLError:
                time.sleep(.1)
        mails = lambda: re.findall(r'\?t=([a-f0-9]{48})', log.read_text())
        good = order('o1', 'b3-student.adhd.sales')
        # Nothing is accepted until the owner saves the secret through the one-time link.
        assert send(good) == 403
        setup = lambda code, secret: http(BASE + 'setup.php', urllib.parse.urlencode({'code': code, 'secret': secret}).encode())
        assert setup('wrong', SECRET)[0] == 403
        assert b'does not look right' in setup('setup-code', 'hello')[1]
        assert send(good) == 403
        assert b'Saved' in setup('setup-code', SECRET)[1]
        assert setup('setup-code', SECRET)[0] == 404, 'the setup link must work only once'
        assert send(good, key=b'wrong') == 403
        assert send(good, age=900) == 403
        assert not mails()
        assert send(order('x', product='other')) == 202
        assert send(good) == 200 and send(good) == 200
        assert len(mails()) == 1, 'a webhook retry must not email twice'
        t = mails()[0]
        status, html = http(BASE + '?t=' + t)
        assert status == 200 and html.count(b'>Download<') == 3
        assert http(f'{BASE}?t={t}&f=student') == (200, b'PK-student')
        assert http(f'{BASE}?t={t}&f=adhd')[0] == 404      # chosen, file not uploaded
        assert http(f'{BASE}?t={t}&f=rentflow')[0] == 404  # not chosen
        assert http(BASE + '?t=' + '0' * 48)[0] == 404
        # The buyer lands here from Polar, sometimes before the webhook does.
        checkout = '11111111-2222-4333-8444-555555555555'
        assert b'Preparing your downloads' in http(BASE + '?checkout_id=' + checkout)[1]
        assert b'longer than usual' in http(BASE + '?n=20&checkout_id=' + checkout)[1]
        saved = log.read_text(); log.unlink(); log.mkdir()  # the email fails, the order must not
        assert send(order('o3', 'b3-student.adhd.sales', checkout=checkout)) == 200
        log.rmdir(); log.write_text(saved)
        assert b'bundle is ready' in http(BASE + '?checkout_id=' + checkout)[1]
        assert http(BASE + '?checkout_id=../../etc')[0] == 404
        # A tampered or missing selection lets the buyer choose, once.
        assert send(order('o2', 'b3-student.adhd.sales.rentflow')) == 200
        t2 = mails()[1]
        assert b'Choose your 3 products' in http(BASE + '?t=' + t2)[1]
        pick = lambda *ids: http(BASE + '?t=' + t2, urllib.parse.urlencode([('pick[]', i) for i in ids]).encode())[1]
        assert b'exactly 3' in pick('student', 'sales')
        assert b'exactly 3' in pick('student', 'sales', 'adhd', 'rentflow')
        assert b'bundle is ready' in pick('student', 'sales', 'adhd')
        pick('rentflow', 'owneros', 'batchtrace')
        assert b'RentFlow' not in http(BASE + '?t=' + t2)[1]
        # The owner setup page never opens without a review-admin sign-in.
        assert b'webhook secret' not in http(BASE.replace('bundle-delivery', 'review-admin') + 'bundles.php')[1]
        # A partial refund keeps access, a full refund closes it.
        assert send(order('o1', kind='order.refunded', status='partially_refunded')) == 200
        assert http(BASE + '?t=' + t)[0] == 200
        assert send(order('o1', kind='order.refunded', status='refunded')) == 200
        assert http(f'{BASE}?t={t}&f=student')[0] == 404
    finally:
        server.terminate()
        server.wait()
print('Bundle delivery checks passed.')
