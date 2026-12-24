<?php
declare(strict_types=1);
// Owner-only setup for bundle delivery. Sign in at /review-admin/ first.
require_once dirname(__DIR__) . '/bundle-delivery/lib.php';
session_start(); header('X-Robots-Tag: noindex, nofollow, noarchive'); header('Cache-Control: no-store');
if (empty($_SESSION['nexaly_review_admin']) || ($_SESSION['nexaly_review_admin_at'] ?? 0) <= time() - 7200) { header('Location: /review-admin/', true, 302); exit; }
$message = '';
if (($_SERVER['REQUEST_METHOD'] ?? '') === 'POST') {
    $secret = trim((string)($_POST['secret'] ?? ''));
    if (!hash_equals((string)($_SESSION['nexaly_review_csrf'] ?? ''), (string)($_POST['csrf'] ?? '')) || $_SESSION['nexaly_review_csrf'] === '') $message = 'Security check failed. Refresh and try again.';
    elseif (!preg_match('/^whsec_[A-Za-z0-9+\/=_-]{16,200}$/', $secret)) $message = 'That does not look right. The secret starts with whsec_';
    else {
        $saved = file_put_contents(bundle_dir() . '/webhook-secret.php', '<?php return ' . var_export($secret, true) . ';', LOCK_EX);
        if (function_exists('opcache_invalidate')) opcache_invalidate(bundle_dir() . '/webhook-secret.php', true);
        $message = $saved === false ? 'It could not be saved.' : 'Saved.';
    }
}
$missing = array_filter(BUNDLE_PRODUCTS, static fn($id) => !is_file(bundle_file($id)), ARRAY_FILTER_USE_KEY);
$h = static fn(string $text): string => htmlspecialchars($text, ENT_QUOTES, 'UTF-8');
?>
<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow,noarchive"><title>Bundle delivery setup | NexalyPlanner</title>
<style>body{margin:0;background:#f5f1e8;color:#2c2117;font:16px/1.55 Inter,system-ui,sans-serif}main{max-width:620px;margin:auto;padding:42px 20px}input{width:100%;box-sizing:border-box;margin:8px 0 14px;padding:13px;border:1px solid #cdbfa8;border-radius:10px}button{border:0;border-radius:9px;padding:12px 18px;font-weight:700;background:#2c2117;color:#fff;cursor:pointer}</style></head><body><main>
<h1>Bundle delivery</h1>
<?php if ($message !== ''): ?><p role="status"><strong><?= $h($message) ?></strong></p><?php endif; ?>
<p>Polar secret: <strong><?= bundle_secret() === '' ? 'not saved yet' : 'saved' ?></strong><br>Product files: <strong><?= count(BUNDLE_PRODUCTS) - count($missing) ?> of <?= count(BUNDLE_PRODUCTS) ?></strong><?= $missing ? '<br>Missing: ' . $h(implode(', ', $missing)) : '' ?></p>
<form method="post" autocomplete="off"><input type="hidden" name="csrf" value="<?= $h((string)($_SESSION['nexaly_review_csrf'] ?? '')) ?>"><label>Polar webhook secret<input type="password" name="secret" required placeholder="whsec_..."></label><button>Save</button></form>
</main></body></html>
