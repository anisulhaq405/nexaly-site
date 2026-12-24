<?php
declare(strict_types=1);
require_once __DIR__ . '/lib.php';
header('Content-Type: application/json'); header('Cache-Control: no-store');
function done(int $status, string $message): never { http_response_code($status); echo json_encode(['message' => $message]); exit; }

if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') done(405, 'POST only');
$body = (string)file_get_contents('php://input');
if (!bundle_signature_ok(bundle_secret(), $_SERVER['HTTP_WEBHOOK_ID'] ?? '', $_SERVER['HTTP_WEBHOOK_TIMESTAMP'] ?? '', $_SERVER['HTTP_WEBHOOK_SIGNATURE'] ?? '', $body, time())) done(403, 'Invalid signature');

$event = json_decode($body, true); $type = $event['type'] ?? ''; $data = $event['data'] ?? [];
$limit = BUNDLE_LIMITS[$data['product_id'] ?? ''] ?? 0;
if (!in_array($type, ['order.paid', 'order.refunded'], true) || !$limit) done(202, 'Ignored');
$orderId = (string)($data['id'] ?? ''); $email = (string)($data['customer']['email'] ?? '');
if ($orderId === '') done(422, 'Order id missing');

if ($type === 'order.refunded') {
    // Only a full refund closes the downloads.
    if (($data['status'] ?? '') === 'refunded') bundle_update($orderId, static fn($order) => ['refunded' => true] + ($order ?? []));
    done(200, 'Recorded');
}
if (empty($data['paid']) || !filter_var($email, FILTER_VALIDATE_EMAIL)) done(422, 'Order not deliverable');

$order = bundle_update($orderId, static function (?array $order) use ($orderId, $email, $limit, $data): array {
    if (isset($order['token'])) return $order;
    return ($order ?? []) + [
        'id' => $orderId, 'email' => $email, 'limit' => $limit, 'token' => bin2hex(random_bytes(24)),
        'picks' => bundle_picks((string)($data['metadata']['reference_id'] ?? ''), $limit),
        'created_at' => gmdate('c'), 'mailed' => false, 'refunded' => false,
    ];
});
if (file_put_contents(bundle_token_path($order['token']), $orderId, LOCK_EX) === false) done(500, 'Token could not be saved');
$checkoutId = (string)($data['checkout_id'] ?? '');
if ($checkoutId !== '' && file_put_contents(bundle_token_path($checkoutId), $orderId, LOCK_EX) === false) done(500, 'Checkout could not be saved');
if (!$order['mailed'] && !$order['refunded']) {
    // The buyer already has the download page after checkout. An error here would make Polar
    // switch the webhook off after repeated failures; use Redeliver in Polar to try the email again.
    if (!bundle_send_mail($order)) done(200, 'Order saved, email not sent');
    bundle_update($orderId, static fn($saved) => ['mailed' => true] + $saved);
}
done(200, 'Delivered');
