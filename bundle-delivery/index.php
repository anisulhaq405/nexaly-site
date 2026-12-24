<?php
declare(strict_types=1);
require_once __DIR__ . '/lib.php';
header('X-Robots-Tag: noindex, nofollow, noarchive'); header('Cache-Control: no-store'); header('Referrer-Policy: no-referrer');
$token = is_string($_GET['t'] ?? null) ? $_GET['t'] : '';
$checkoutId = is_string($_GET['checkout_id'] ?? null) ? $_GET['checkout_id'] : '';
$waiting = false; $try = max(0, (int)($_GET['n'] ?? 0));
if ($token === '' && preg_match('/^[a-f0-9-]{36}$/', $checkoutId)) {
    $found = bundle_checkout_token($checkoutId);
    if ($found !== '') { header('Location: ?t=' . $found, true, 303); exit; }
    // Polar's webhook can arrive a few seconds after the buyer does.
    $waiting = true;
    if ($try < 20) header('Refresh: 3; url=?checkout_id=' . $checkoutId . '&n=' . ($try + 1));
}
$order = bundle_find($token);
$open = $order && empty($order['refunded']);
$h = static fn(string $text): string => htmlspecialchars($text, ENT_QUOTES, 'UTF-8');
$error = '';

if ($open && !$order['picks'] && ($_SERVER['REQUEST_METHOD'] ?? '') === 'POST') {
    $picks = bundle_valid_picks((array)($_POST['pick'] ?? []), $order['limit']);
    if ($picks) {
        $order = bundle_update($order['id'], static fn($saved) => $saved['picks'] ? $saved : ['picks' => $picks] + $saved);
        header('Location: ?t=' . $token, true, 303); exit;
    }
    $error = 'Please choose exactly ' . $order['limit'] . ' products.';
}
if ($open && isset($_GET['f'])) {
    $id = (string)$_GET['f'];
    if (in_array($id, $order['picks'], true) && is_file(bundle_file($id))) {
        while (ob_get_level()) ob_end_clean();
        header('Content-Type: application/zip'); header('Content-Length: ' . filesize(bundle_file($id)));
        header('Content-Disposition: attachment; filename="nexalyplanner-' . $id . '.zip"');
        readfile(bundle_file($id)); exit;
    }
    http_response_code(404); $error = 'That file is not available right now. Please email nexalyplanner@gmail.com and we will send it.';
}
if (!$open && !$waiting) http_response_code(404);
?>
<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>Your bundle downloads | NexalyPlanner</title>
<style>*{box-sizing:border-box}body{margin:0;background:#f7f9fc;color:#0b1f3f;font:16px/1.55 Inter,system-ui,sans-serif}main{max-width:680px;margin:auto;padding:48px 20px}h1{font:700 32px/1.2 Georgia,serif;margin:0 0 10px}.row{display:flex;align-items:center;justify-content:space-between;gap:14px;background:#fff;border:1px solid #dbe3ef;border-radius:12px;padding:14px 16px;margin:10px 0}label.row{justify-content:flex-start;cursor:pointer}input{width:20px;height:20px;flex:none}.btn{flex:none;border:0;border-radius:9px;padding:11px 18px;background:#2563eb;color:#fff;font:700 15px Inter,system-ui,sans-serif;text-decoration:none;cursor:pointer}.err{background:#fdecec;color:#8b1e1e;border-radius:10px;padding:12px 16px}a{color:#1d4ed8}</style></head><body><main>
<?php if ($error !== ''): ?><p class="err" role="alert"><?= $h($error) ?></p><?php endif; ?>
<?php if ($waiting && $try < 20): ?>
<h1>Preparing your downloads</h1><p role="status">Thank you for your order. This page will open your files in a few seconds.</p>
<?php elseif ($waiting): ?>
<h1>Your downloads are taking longer than usual</h1><p>Your order is safe. <a href="?checkout_id=<?= $h($checkoutId) ?>">Try again</a>, or email <a href="mailto:nexalyplanner@gmail.com">nexalyplanner@gmail.com</a> with your order email address and we will send your files.</p>
<?php elseif (!$open): ?>
<h1>This download link is not active</h1><p>Please check that you opened the full link from your order email. If it still does not work, email <a href="mailto:nexalyplanner@gmail.com">nexalyplanner@gmail.com</a> with your order email address.</p>
<?php elseif ($order['picks']): ?>
<h1>Your bundle is ready</h1><p>Download each file below. Bookmark this page: the link is private to your order and you can use it again any time.</p>
<?php foreach ($order['picks'] as $id): ?><div class="row"><strong><?= $h(BUNDLE_PRODUCTS[$id]) ?></strong><a class="btn" href="?t=<?= $h($token) ?>&amp;f=<?= $h($id) ?>">Download</a></div>
<?php endforeach; ?><p>Need help? Email <a href="mailto:nexalyplanner@gmail.com">nexalyplanner@gmail.com</a>.</p>
<?php else: ?>
<h1>Choose your <?= $order['limit'] ?> products</h1><p>Pick exactly <?= $order['limit'] ?>. Your choice is final once you continue.</p>
<form method="post"><?php foreach (BUNDLE_PRODUCTS as $id => $name): ?><label class="row"><input type="checkbox" name="pick[]" value="<?= $h($id) ?>"><?= $h($name) ?></label>
<?php endforeach; ?><button class="btn">Continue to downloads</button></form>
<?php endif; ?>
</main></body></html>
