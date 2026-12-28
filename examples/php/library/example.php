<?php
// TIN Comply API with the tincomply/tincomply library. Set TINCOMPLY_API_KEY first.
//
//   composer install
//   php example.php
require __DIR__ . '/vendor/autoload.php';

use TinComply\Client;
use TinComply\TinComplyException;

$client = new Client(); // reads TINCOMPLY_API_KEY

try {
    $response = $client->tinMatch('13-0871985', 'International Business Machines Corp');
    if (!Client::isComplete($response)) {
        // The IRS was unavailable. TIN Comply retries; wait for the final answer.
        $response = $client->waitForResult($response, timeout: 300);
    }
    echo 'IRS TIN match: ', $response['irsTinNameMatchingResult']['message'],
        ' | match: ', var_export(Client::irsMatch($response), true), PHP_EOL;

    $response = $client->screenSanctions('Acme Supply LLC');
    $hits = $response['listSanctionsMatchResult']['results'] ?? [];
    echo 'Sanctions screening: ', count($hits), ' possible match(es)', PHP_EOL;

    foreach ($client->status() as $service => $state) {
        if (is_array($state)) {
            echo $service, ': ', $state['message'] ?? '', PHP_EOL;
        }
    }
} catch (TinComplyException $error) {
    fwrite(STDERR, 'TIN Comply error: ' . $error->getMessage() . PHP_EOL);
    exit(1);
}
