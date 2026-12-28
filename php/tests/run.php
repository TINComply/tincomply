<?php
// Unit tests. They run against a local stub server, never the real API.
//   php php/tests/run.php

declare(strict_types=1);

require __DIR__ . '/../src/Exceptions.php';
require __DIR__ . '/../src/Client.php';

use TinComply\ApiException;
use TinComply\AuthenticationException;
use TinComply\Client;
use TinComply\ConnectionException;
use TinComply\NotFoundException;
use TinComply\ResultPendingException;
use TinComply\ValidationException;

$port = 8719;
$server = proc_open([PHP_BINARY, '-S', "127.0.0.1:$port", __DIR__ . '/stub.php'], [1 => ['file', '/dev/null', 'w'], 2 => ['file', '/dev/null', 'w']], $pipes);
register_shutdown_function(static function () use ($server): void {
    proc_terminate($server);
});
$url = "http://127.0.0.1:$port";
for ($i = 0; $i < 50; $i++) {
    if (@file_get_contents("$url/reset") !== false) {
        break;
    }
    usleep(100000);
}

$failures = 0;
$checks = 0;
function check(string $label, bool $ok): void
{
    global $failures, $checks;
    $checks++;
    if (!$ok) {
        $failures++;
        echo "FAIL: $label\n";
    }
}
function thrown(callable $fn): ?Throwable
{
    try {
        $fn();
    } catch (Throwable $error) {
        return $error;
    }
    return null;
}

$c = new Client('test-key', $url . '/', 5);

// Every service goes to its endpoint with the right body.
$cases = [
    [fn () => $c->companyNameByEin('130871985'), '/validate/company-name-lookup-by-ein', ['tin' => '130871985']],
    [fn () => $c->einByCompanyName('ACME'), '/validate/company-ein-lookup-by-name', ['name' => 'ACME']],
    [fn () => $c->validateAddress(['street' => '1 Main St', 'city' => 'Austin']), '/validate/address-validation', ['street' => '1 Main St', 'city' => 'Austin']],
    [fn () => $c->validateAddress('1 Main St, Austin TX'), '/validate/address-validation', ['address' => '1 Main St, Austin TX']],
    [fn () => $c->companyDetails('ACME', ['city' => 'Austin']), '/validate/company-details-lookup-by-name-address', ['name' => 'ACME', 'city' => 'Austin']],
    [fn () => $c->screenSanctions('ACME'), '/validate/list-sanctions', ['name' => 'ACME']],
    [fn () => $c->validateGiin('98Q96B.00000.LE.250'), '/validate/fatca-giin', ['giin' => '98Q96B.00000.LE.250']],
    [fn () => $c->validateLei('5493001KJTIIGC8Y1R12'), '/validate/legal-entity-identifier', ['lei' => '5493001KJTIIGC8Y1R12']],
    [fn () => $c->npiLookup('1234567893'), '/validate/npi-registry', ['npi' => '1234567893']],
    [fn () => $c->npiLookup('1234567893', 'DR A'), '/validate/npi-registry', ['npi' => '1234567893', 'name' => 'DR A']],
    [fn () => $c->medicareEnrollment('1234567893'), '/validate/medicare-enrollment', ['npi' => '1234567893']],
    [fn () => $c->carrier(123456), '/validate/fmcsa-carrier', ['dot' => '123456']],
    [fn () => $c->revealEin('abc', 'r1'), '/request-details/reveal-ein', ['id' => 'abc', 'resultId' => 'r1']],
    [fn () => $c->requestDetails('abc'), '/request-details', ['id' => 'abc']],
    [fn () => $c->history(2, 10, 'acme', true), '/history', ['page' => 2, 'count' => 10, 'search' => 'acme', 'includeApi' => true]],
    [fn () => $c->history(), '/history', []],
    [fn () => $c->validate(['tin' => '130871985', 'name' => 'ACME'], ['irs-tin-name-matching', 'list-sanctions']), '/validate',
        ['tin' => '130871985', 'name' => 'ACME', 'requestedServices' => ['irs-tin-name-matching', 'list-sanctions']]],
    [fn () => $c->validate(['name' => 'ACME']), '/validate', ['name' => 'ACME']],
];
foreach ($cases as [$call, $path, $body]) {
    $echo = $call()['echo'];
    check("$path path", $echo['path'] === $path && $echo['method'] === 'POST' && $echo['key'] === 'test-key');
    check("$path body " . json_encode($echo['body']), $echo['body'] == $body);
}
$echo = $c->history()['echo'];
check('an empty body is sent as {}', $echo['raw'] === '{}');
check('user agent', str_starts_with($echo['agent'], 'tincomply-php/'));

// Status needs no key; a missing key is refused before any call.
$anonymous = new Client('', $url);
check('status without a key', $anonymous->status()['echo']['key'] === null);
check('service status path', $anonymous->serviceStatus('list-sanctions')['echo']['path'] === '/status/list-sanctions');
check('unknown service', thrown(fn () => $anonymous->serviceStatus('nope')) instanceof InvalidArgumentException);
check('missing key', thrown(fn () => $anonymous->screenSanctions('ACME')) instanceof AuthenticationException);

// Errors.
$error = thrown(fn () => (new Client('wrong', $url))->screenSanctions('ACME'));
check('401', $error instanceof AuthenticationException && $error->status === 401 && $error->getMessage() === 'Invalid API Key');
$error = thrown(fn () => $c->screenSanctions(''));
check('400', $error instanceof ValidationException && $error->errors['Request'] === ['Name missing for the requested List service']
    && str_contains($error->getMessage(), 'Name missing'));
$error = thrown(fn () => $c->requestDetails('missing'));
check('404', $error instanceof NotFoundException && $error->getMessage() === 'The id provided could not be found');
check('connection', thrown(fn () => (new Client('test-key', 'http://127.0.0.1:1', 2))->screenSanctions('ACME')) instanceof ConnectionException);

// Pending results.
$done = $c->tinMatch('130871985', 'ACME');
check('complete', Client::isComplete($done) && Client::irsMatch($done) === true && $c->waitForResult($done) === $done);
$waiting = $c->tinMatch('130871985', 'PENDING CO');
check('pending', Client::pendingServices($waiting) === ['irs-tin-name-matching'] && Client::irsMatch($waiting) === null);
$final = $c->waitForResult($waiting, 10, 0.01);
check('wait', Client::irsMatch($final) === false);
$error = thrown(fn () => $c->waitForResult('never', 0.05, 0.02));
check('wait timeout', $error instanceof ResultPendingException && $error->pending === ['irs-tin-name-matching'] && $error->response['id'] === 'never');

echo $failures === 0 ? "OK ($checks checks)\n" : "$failures of $checks checks failed\n";
exit($failures === 0 ? 0 : 1);
