<?php
// TIN Comply API with PHP's curl extension. Set TINCOMPLY_API_KEY first.
const BASE = 'https://www.tincomply.com/api/v1';

/** Sends one request and returns the decoded JSON. $body is null for GET. */
function call(string $method, string $path, ?array $body = null): array
{
    $headers = ['Accept: application/json'];
    $curl = curl_init(BASE . $path);
    if ($body !== null) {
        $headers[] = 'Content-Type: application/json';
        $headers[] = 'X-API-Key: ' . getenv('TINCOMPLY_API_KEY');
        curl_setopt($curl, CURLOPT_POSTFIELDS, json_encode($body));
    }
    curl_setopt_array($curl, [
        CURLOPT_CUSTOMREQUEST => $method,
        CURLOPT_HTTPHEADER => $headers,
        CURLOPT_RETURNTRANSFER => true,
        CURLOPT_TIMEOUT => 60,
    ]);
    $text = curl_exec($curl);
    if ($text === false) {
        throw new RuntimeException('Could not reach the API: ' . curl_error($curl));
    }
    $status = curl_getinfo($curl, CURLINFO_RESPONSE_CODE);
    curl_close($curl);
    if ($status !== 200) {
        throw new RuntimeException("HTTP $status: $text");
    }
    return json_decode($text, true);
}

try {
    $response = call('POST', '/validate/irs-tin-name-matching', [
        'tin' => '13-0871985',
        'name' => 'International Business Machines Corp',
    ]);
    $irs = $response['irsTinNameMatchingResult'];
    if (($irs['completed'] ?? true) === false) {
        // The IRS was unavailable. Call /request-details with this id later.
        echo "IRS TIN match: not ready yet, id {$response['id']}\n";
    } else {
        echo "IRS TIN match: {$irs['message']}\n";
    }

    $response = call('POST', '/validate/list-sanctions', ['name' => 'Acme Supply LLC']);
    $hits = $response['listSanctionsMatchResult']['results'] ?? [];
    echo 'Sanctions screening: ' . count($hits) . " possible match(es)\n";

    foreach (call('GET', '/status') as $service => $state) {
        if (is_array($state)) {
            echo "$service: {$state['message']}\n";
        }
    }
} catch (RuntimeException $error) {
    fwrite(STDERR, 'TIN Comply error: ' . $error->getMessage() . "\n");
    exit(1);
}
