<?php
declare(strict_types=1);
// One-time page for the owner to save the Polar webhook secret without the review-admin password.
// The link carries a random code after '#'; only its hash is here. It stops working once a secret is saved or it expires.
require_once __DIR__ . '/lib.php';
define('SETUP_HASH', getenv('NEXALY_SETUP_HASH') ?: 'd671794f108d0c1560f54c02844eec45175faa56424e39163cf83e9bd1d6d86b');
define('SETUP_UNTIL', strtotime('2026-12-27T00:00:00Z'));
header('X-Robots-Tag: noindex, nofollow, noarchive'); header('Cache-Control: no-store'); header('Referrer-Policy: no-referrer');
$open = bundle_secret() === '' && (time() < SETUP_UNTIL || getenv('NEXALY_SETUP_HASH'));
$message = ''; $saved = false;
if ($open && ($_SERVER['REQUEST_METHOD'] ?? '') === 'POST') {
    if (!hash_equals(SETUP_HASH, hash('sha256', (string)($_POST['code'] ?? '')))) { http_response_code(403); $message = 'Please open the full link again.'; }
    else { $message = bundle_save_secret(trim((string)($_POST['secret'] ?? ''))); $saved = $message === ''; }
}
?>
<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow,noarchive"><title>Bundle delivery setup | NexalyPlanner</title>
<style>body{margin:0;background:#f7f9fc;color:#0b1f3f;font:17px/1.55 Inter,system-ui,sans-serif}main{max-width:560px;margin:auto;padding:56px 20px}input{width:100%;box-sizing:border-box;margin:8px 0 16px;padding:15px;border:1px solid #b9c5d6;border-radius:10px;font-size:16px}button{border:0;border-radius:10px;padding:14px 26px;font:700 16px Inter,system-ui,sans-serif;background:#2563eb;color:#fff;cursor:pointer}.msg{background:#fdecec;color:#8b1e1e;border-radius:10px;padding:12px 16px}</style></head><body><main>
<?php if ($saved): ?><h1>Saved ✓</h1><p>Ho gaya. Ab ye page band kar dein.</p>
<?php elseif (!$open): http_response_code(404); ?><h1>This setup page is closed</h1>
<?php else: ?><h1>Polar secret</h1>
<?php if ($message !== ''): ?><p class="msg" role="alert"><?= htmlspecialchars($message, ENT_QUOTES, 'UTF-8') ?></p><?php endif; ?>
<form method="post" autocomplete="off"><input type="hidden" name="code" id="code"><label for="secret">Polar se copy kiya hua secret yahan paste karein</label><input type="password" name="secret" id="secret" required placeholder="whsec_..."><button>Save</button></form>
<script>document.getElementById('code').value = location.hash.slice(1);</script>
<?php endif; ?>
</main></body></html>
