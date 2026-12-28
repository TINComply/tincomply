<?php
// A stand-in for the API, run with PHP's built-in web server during the tests.
$method = $_SERVER['REQUEST_METHOD'];
$path = parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH);
$raw = file_get_contents('php://input');
$body = json_decode($raw === '' ? '{}' : $raw, true) ?? [];
$key = $_SERVER['HTTP_X_API_KEY'] ?? null;
$state = sys_get_temp_dir() . '/tincomply-stub-details';

function reply(int $status, array $payload): void
{
    http_response_code($status);
    header('Content-Type: application/json');
    echo json_encode($payload);
    exit;
}

if ($path === '/reset') {
    @unlink($state);
    reply(200, ['ok' => true]);
}
// Echo endpoint so the tests can see exactly what was sent.
$echo = ['method' => $method, 'path' => $path, 'key' => $key, 'body' => $body, 'raw' => $raw, 'agent' => $_SERVER['HTTP_USER_AGENT'] ?? ''];

if ($method === 'GET') {
    if (str_starts_with($path, '/status')) {
        reply(200, ['list-sanctions' => ['code' => 0, 'message' => 'Operational'], 'echo' => $echo]);
    }
    http_response_code(405);
    echo '<html>nope</html>';
    exit;
}
if ($key !== 'test-key') {
    reply(401, ['message' => 'Invalid API Key']);
}
if ($path === '/validate/list-sanctions' && ($body['name'] ?? '') === '') {
    reply(400, ['*' => ['At least one field is required.'], 'Request' => ['Name missing for the requested List service']]);
}
if ($path === '/validate/irs-tin-name-matching') {
    if (($body['name'] ?? '') === 'PENDING CO') {
        reply(200, ['id' => 'pend', 'irsTinNameMatchingResult' => ['completed' => false]]);
    }
    reply(200, ['id' => 'irs1', 'irsTinNameMatchingResult' => ['result' => 7, 'message' => 'TIN and Name combination matches IRS EIN records', 'completed' => true]]);
}
if ($path === '/request-details') {
    $id = $body['id'] ?? '';
    if ($id === 'pend') {
        $count = (int) @file_get_contents($state) + 1;
        file_put_contents($state, (string) $count);
        reply(200, ['id' => 'pend', 'irsTinNameMatchingResult' => $count >= 2 ? ['result' => 3, 'completed' => true] : ['completed' => false]]);
    }
    if ($id === 'never') {
        reply(200, ['id' => 'never', 'irsTinNameMatchingResult' => ['completed' => false]]);
    }
    if ($id !== 'abc') {
        reply(404, ['url' => '/api/v1/request-details', 'errors' => ['The id provided could not be found']]);
    }
}
reply(200, ['id' => 'x', 'echo' => $echo]);
