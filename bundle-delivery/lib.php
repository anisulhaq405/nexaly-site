<?php
declare(strict_types=1);
// Delivers "Any 3 / 5 / 10" bundles: Polar webhook -> stored order -> emailed download page.
// ZIP files and orders live in private-bundles/ (denied over HTTP) and are never committed.
// private-bundles/.gitignore must stay: each deploy deletes untracked files that Git does not ignore.

// Polar product id => how many products the buyer may take.
const BUNDLE_LIMITS = [
    '1d742623-124b-4de4-81a2-9f1d2f41e4e2' => 3,
    'd7299982-2178-49e3-b0cd-3670a7f7d30a' => 5,
    '3afd0297-03f3-4b7b-b859-cbf5172503a1' => 10,
];
// Ids match the picker on /bundles/. Each file is private-bundles/files/<id>.zip.
const BUNDLE_PRODUCTS = [
    'student' => 'AI Student Offline Study Planner',
    'repairbench' => 'RepairBench OS',
    'homeschool' => 'Digital Homeschool Planner',
    'adhd' => 'ADHD Digital Planner',
    'boutique' => 'Boutique Business Planner',
    'smallbiz' => 'Small Business Planner 2026–2028',
    'caregiver' => 'Caregiver Planner for Aging Parents',
    'inventory' => 'Inventory & Procurement Planner',
    'owneros' => 'OwnerOS Core',
    'batchtrace' => 'BatchTrace OS',
    'content' => 'Content Marketing Planner',
    'vendorpulse' => 'VendorPulse OS',
    'sales' => 'Sales Management System',
    'rentflow' => 'RentFlow OS',
    'copilot' => 'Offline AI Business Copilot',
    'runway' => 'Business Runway & Burn Rate OS',
    'cashflow13' => 'CashFlow 13 OS',
    'agency' => 'Agency Client Profitability & Capacity OS',
    'renewguard' => 'RenewGuard OS',
    'consignclear' => 'ConsignClear OS',
    'calibratrack' => 'CalibraTrack OS',
    'ownerpay' => 'Owner Pay Planner',
    'clientcapacity' => 'Client Capacity & Revenue Planner',
    'margin' => 'Contribution Margin & Product Mix Planner',
    'arcollections' => 'AR Risk & Collections OS',
    'saasaudit' => 'SaaS Expense Audit OS',
];

function bundle_dir(string $sub = ''): string {
    $dir = (getenv('NEXALY_BUNDLE_DIR') ?: dirname(__DIR__) . '/private-bundles') . ($sub === '' ? '' : '/' . $sub);
    if (!is_dir($dir)) @mkdir($dir, 0750, true);
    return $dir;
}
function bundle_secret(): string {
    $file = bundle_dir() . '/webhook-secret.php';
    return is_file($file) ? (string)(include $file) : '';
}
/** Returns '' when saved, otherwise a message for the owner. */
function bundle_save_secret(string $secret): string {
    if (!preg_match('/^whsec_[A-Za-z0-9+\/=_-]{16,200}$/', $secret)) return 'That does not look right. The secret starts with whsec_';
    $file = bundle_dir() . '/webhook-secret.php';
    if (file_put_contents($file, '<?php return ' . var_export($secret, true) . ';', LOCK_EX) === false) return 'It could not be saved.';
    if (function_exists('opcache_invalidate')) opcache_invalidate($file, true);
    return '';
}
function bundle_file(string $id): string { return bundle_dir('files') . '/' . $id . '.zip'; }

/** Polar signs with the Standard Webhooks scheme; older secrets use the raw secret string as the key. */
function bundle_signature_ok(string $secret, string $id, string $time, string $header, string $body, int $now): bool {
    if ($secret === '' || $id === '' || !ctype_digit($time) || abs($now - (int)$time) > 300) return false;
    $keys = [$secret];
    if (str_starts_with($secret, 'whsec_')) {
        $decoded = base64_decode(substr($secret, 6), true);
        if ($decoded !== false && $decoded !== '') $keys[] = $decoded;
    }
    foreach ($keys as $key) {
        $expected = base64_encode(hash_hmac('sha256', "$id.$time.$body", $key, true));
        foreach (explode(' ', $header) as $part) {
            if (str_starts_with($part, 'v1,') && hash_equals($expected, substr($part, 3))) return true;
        }
    }
    return false;
}
/** Turns "b3-student.adhd.sales" into ids, or [] unless it is exactly the paid-for number of known products. */
function bundle_picks(string $reference, int $limit): array {
    if (!preg_match('/^b' . $limit . '-([a-z0-9.]+)$/', $reference, $m)) return [];
    return bundle_valid_picks(explode('.', $m[1]), $limit);
}
function bundle_valid_picks(array $ids, int $limit): array {
    $ids = array_values(array_unique(array_filter($ids, static fn($id) => is_string($id) && isset(BUNDLE_PRODUCTS[$id]))));
    return count($ids) === $limit ? $ids : [];
}
function bundle_order_path(string $orderId): string { return bundle_dir('orders') . '/' . hash('sha256', $orderId) . '.json'; }
function bundle_token_path(string $token): string { return bundle_dir('tokens') . '/' . hash('sha256', $token) . '.txt'; }
function bundle_find(string $token): ?array {
    if (!preg_match('/^[a-f0-9]{48}$/', $token) || !is_file(bundle_token_path($token))) return null;
    return bundle_update(trim((string)file_get_contents(bundle_token_path($token))), static fn($order) => $order);
}
/** After payment Polar sends the buyer back with the checkout id; it leads to the same private page as the email. */
function bundle_checkout_token(string $checkoutId): string {
    if (!preg_match('/^[a-f0-9-]{36}$/', $checkoutId) || !is_file(bundle_token_path($checkoutId))) return '';
    $order = bundle_update(trim((string)file_get_contents(bundle_token_path($checkoutId))), static fn($order) => $order);
    return $order['token'] ?? '';
}
/** Reads and rewrites one order under a lock, so retries and double clicks cannot race. */
function bundle_update(string $orderId, callable $change): ?array {
    $handle = fopen(bundle_order_path($orderId), 'c+b');
    if (!$handle) throw new RuntimeException('Order store unavailable.');
    flock($handle, LOCK_EX);
    $before = json_decode((string)stream_get_contents($handle), true);
    $after = $change(is_array($before) ? $before : null);
    if ($after !== null && $after !== $before) {
        rewind($handle); ftruncate($handle, 0);
        if (fwrite($handle, json_encode($after, JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE)) === false) throw new RuntimeException('Order could not be saved.');
        fflush($handle);
    }
    flock($handle, LOCK_UN); fclose($handle);
    return $after;
}
function bundle_send_mail(array $order): bool {
    $link = 'https://nexalyplanner.com/bundle-delivery/?t=' . $order['token'];
    $names = array_map(static fn($id) => '- ' . BUNDLE_PRODUCTS[$id], $order['picks']);
    $body = "Thank you for your NexalyPlanner order.\n\n"
        . ($names ? "Your bundle:\n" . implode("\n", $names) . "\n\nDownload your files here:\n" : "Choose your {$order['limit']} products and download them here:\n")
        . $link . "\n\nKeep this email. The link is private to your order and you can use it again.\n\nNeed help? Reply to this email.\nNexalyPlanner\n";
    if (getenv('NEXALY_BUNDLE_MAIL_LOG')) return file_put_contents(getenv('NEXALY_BUNDLE_MAIL_LOG'), $order['email'] . "\n" . $body, FILE_APPEND) !== false;
    return mail($order['email'], 'Your NexalyPlanner bundle downloads', $body, [
        'From' => 'NexalyPlanner <info@nexalyplanner.com>', 'Reply-To' => 'nexalyplanner@gmail.com', 'Content-Type' => 'text/plain; charset=UTF-8',
    ], '-finfo@nexalyplanner.com');
}
