<?php

declare(strict_types=1);

namespace TinComply;

/**
 * A client for the TIN Comply API.
 *
 *     $client = new \TinComply\Client(); // reads TINCOMPLY_API_KEY
 *     $response = $client->tinMatch('13-0871985', 'International Business Machines Corp');
 *     echo $response['irsTinNameMatchingResult']['message'];
 *
 * Every method returns the API's JSON response as an array. The fields of each
 * response are described at https://www.tincomply.com/help-center/api
 */
final class Client
{
    public const VERSION = '0.1.0';
    public const DEFAULT_BASE_URL = 'https://www.tincomply.com/api/v1';

    /** The service identifiers accepted in requestedServices and by serviceStatus. */
    public const SERVICES = [
        'irs-tin-name-matching', 'company-name-lookup-by-ein', 'company-ein-lookup-by-name', 'address-validation',
        'company-details-lookup-by-name-address', 'list-sanctions', 'fatca-giin', 'legal-entity-identifier',
        'npi-registry', 'medicare-enrollment', 'fmcsa-carrier',
    ];

    /** The key each service's result is returned under in a validation response. */
    public const RESULT_KEYS = [
        'irs-tin-name-matching' => 'irsTinNameMatchingResult',
        'company-name-lookup-by-ein' => 'companyNameLookupByEinResult',
        'company-ein-lookup-by-name' => 'companyEinLookupByNameResult',
        'address-validation' => 'addressValidationResult',
        'company-details-lookup-by-name-address' => 'companyDetailsLookupByNameAddressResult',
        'list-sanctions' => 'listSanctionsMatchResult',
        'fatca-giin' => 'fatcaGiinResult',
        'legal-entity-identifier' => 'legalEntityIdentifierResult',
        'npi-registry' => 'npiRegistryResult',
        'medicare-enrollment' => 'medicareEnrollmentResult',
        'fmcsa-carrier' => 'fmcsaCarrierResult',
    ];

    /** What the result code of an IRS TIN match means. */
    public const IRS_RESULT_CODES = [
        0 => 'TIN and Name match',
        1 => 'TIN was missing or not 9-digit numeric',
        2 => 'TIN entered is not currently issued',
        3 => 'TIN and Name combination does not match IRS records',
        4 => 'Invalid TIN Matching request',
        5 => 'Duplicate TIN Matching request',
        6 => 'TIN and Name combination matches IRS SSN records',
        7 => 'TIN and Name combination matches IRS EIN records',
        8 => 'TIN and Name combination matches IRS SSN and EIN records',
    ];

    private ?string $apiKey;
    private string $baseUrl;
    private int $timeout;

    /**
     * @param string|null $apiKey Your API key. When null, the TINCOMPLY_API_KEY environment variable is used.
     * @param string $baseUrl The API root. Change it only for testing.
     * @param int $timeout Seconds to wait for each response.
     */
    public function __construct(?string $apiKey = null, string $baseUrl = self::DEFAULT_BASE_URL, int $timeout = 60)
    {
        $fromEnv = getenv('TINCOMPLY_API_KEY');
        $this->apiKey = $apiKey ?? ($fromEnv === false ? null : $fromEnv);
        $this->baseUrl = rtrim($baseUrl, '/');
        $this->timeout = $timeout;
    }

    // ---------------------------------------------------------------- validations

    /** IRS TIN and name matching. One check. */
    public function tinMatch(string $tin, string $name): array
    {
        return $this->validateOne('irs-tin-name-matching', ['tin' => $tin, 'name' => $name]);
    }

    /** Looks up the company name registered to an EIN. */
    public function companyNameByEin(string $tin): array
    {
        return $this->validateOne('company-name-lookup-by-ein', ['tin' => $tin]);
    }

    /** Finds candidate companies, with masked EINs, for a company name. */
    public function einByCompanyName(string $name): array
    {
        return $this->validateOne('company-ein-lookup-by-name', ['name' => $name]);
    }

    /** Reveals the full EIN of one candidate from einByCompanyName. */
    public function revealEin(string $id, string $resultId): array
    {
        return $this->request('POST', '/request-details/reveal-ein', ['id' => $id, 'resultId' => $resultId]);
    }

    /**
     * USPS address validation and standardization.
     *
     * @param array<string, string>|string $address The parts (street, suite, city, state, zip5, zip4),
     *     or the whole address on one line.
     */
    public function validateAddress(array|string $address): array
    {
        return $this->validateOne('address-validation', is_string($address) ? ['address' => $address] : $address);
    }

    /**
     * Looks up company details by name, address or both.
     *
     * @param array<string, string> $address street, suite, city, state, zip5, zip4 or address
     */
    public function companyDetails(?string $name = null, array $address = []): array
    {
        return $this->validateOne('company-details-lookup-by-name-address', ['name' => $name] + $address);
    }

    /** Screens a name against sanctions and watchlists (OFAC SDN and 330+ others). */
    public function screenSanctions(string $name): array
    {
        return $this->validateOne('list-sanctions', ['name' => $name]);
    }

    /** Validates a FATCA GIIN against the IRS FFI list. */
    public function validateGiin(string $giin): array
    {
        return $this->validateOne('fatca-giin', ['giin' => $giin]);
    }

    /** Validates a Legal Entity Identifier. */
    public function validateLei(string $lei): array
    {
        return $this->validateOne('legal-entity-identifier', ['lei' => $lei]);
    }

    /** Looks up a provider in the NPI registry. Send a name to have it compared. */
    public function npiLookup(string $npi, ?string $name = null): array
    {
        return $this->validateOne('npi-registry', ['npi' => $npi, 'name' => $name]);
    }

    /** Checks a provider's Medicare enrollment and opt-out status. */
    public function medicareEnrollment(string $npi): array
    {
        return $this->validateOne('medicare-enrollment', ['npi' => $npi]);
    }

    /** Verifies a motor carrier with the FMCSA by USDOT number. */
    public function carrier(string|int $dot): array
    {
        return $this->validateOne('fmcsa-carrier', ['dot' => (string) $dot]);
    }

    /**
     * Runs several services in one call, for one check.
     *
     * @param array<string, string> $fields tin, name, street, suite, city, state, zip5, zip4, address, giin, lei, npi, dot
     * @param string[]|null $services The services to run. When null, the API runs every enabled
     *     service the fields support.
     */
    public function validate(array $fields, ?array $services = null): array
    {
        $body = self::clean($fields);
        if ($services !== null) {
            $body['requestedServices'] = array_values($services);
        }
        return $this->request('POST', '/validate', $body);
    }

    // ---------------------------------------------------------------- results

    /** Returns a check you already ran, with its full results. Uses no check. */
    public function requestDetails(string $id): array
    {
        return $this->request('POST', '/request-details', ['id' => $id]);
    }

    /** Lists past checks, newest first. */
    public function history(?int $page = null, ?int $count = null, ?string $search = null, ?bool $includeApi = null): array
    {
        return $this->request('POST', '/history', self::clean([
            'page' => $page, 'count' => $count, 'search' => $search, 'includeApi' => $includeApi,
        ]));
    }

    /**
     * Polls requestDetails until every result is final. A response that is already
     * complete is returned as it is, without a call.
     *
     * @param array<string, mixed>|string $responseOrId A validation response, or its id.
     * @param float $timeout Seconds to keep trying.
     * @param float $interval Seconds between tries.
     * @throws ResultPendingException When the timeout passes and a service is still working.
     */
    public function waitForResult(array|string $responseOrId, float $timeout = 300.0, float $interval = 5.0): array
    {
        if (is_array($responseOrId)) {
            if (self::isComplete($responseOrId)) {
                return $responseOrId;
            }
            $id = $responseOrId['id'] ?? null;
            if (!is_string($id) || $id === '') {
                throw new TinComplyException('The response has no id to look up.');
            }
        } else {
            $id = $responseOrId;
        }
        $deadline = microtime(true) + $timeout;
        while (true) {
            $last = $this->requestDetails($id);
            $waiting = self::pendingServices($last);
            if ($waiting === []) {
                return $last;
            }
            if (microtime(true) + $interval > $deadline) {
                throw new ResultPendingException('Still waiting on ' . implode(', ', $waiting) . '.', $last, $waiting);
            }
            usleep((int) round($interval * 1000000));
        }
    }

    // ---------------------------------------------------------------- status

    /** The operating status of every validation service. No API key needed. */
    public function status(): array
    {
        return $this->request('GET', '/status', null, false);
    }

    /** The operating status of one service. No API key needed. */
    public function serviceStatus(string $service): array
    {
        if (!in_array($service, self::SERVICES, true)) {
            throw new \InvalidArgumentException("Unknown service \"$service\". Expected one of: " . implode(', ', self::SERVICES));
        }
        return $this->request('GET', '/status/' . rawurlencode($service), null, false);
    }

    // ---------------------------------------------------------------- helpers

    /**
     * The services in a validation response whose result is not final yet.
     *
     * @param array<string, mixed> $response
     * @return string[]
     */
    public static function pendingServices(array $response): array
    {
        $waiting = [];
        foreach (self::RESULT_KEYS as $service => $key) {
            $result = $response[$key] ?? null;
            if (is_array($result) && ($result['completed'] ?? null) === false) {
                $waiting[] = $service;
            }
        }
        return $waiting;
    }

    /**
     * True when every result in a validation response is final.
     *
     * @param array<string, mixed> $response
     */
    public static function isComplete(array $response): bool
    {
        return self::pendingServices($response) === [];
    }

    /**
     * Whether an IRS TIN match came back as a match: true for result codes 0, 6, 7 and 8,
     * false for any other code, and null when there is no final IRS result yet.
     *
     * @param array<string, mixed> $response
     */
    public static function irsMatch(array $response): ?bool
    {
        $result = $response['irsTinNameMatchingResult'] ?? null;
        if (!is_array($result) || ($result['completed'] ?? null) === false || !isset($result['result'])) {
            return null;
        }
        return in_array((int) $result['result'], [0, 6, 7, 8], true);
    }

    // ---------------------------------------------------------------- plumbing

    /** @param array<string, mixed> $fields */
    private function validateOne(string $service, array $fields): array
    {
        return $this->request('POST', '/validate/' . $service, self::clean($fields));
    }

    /**
     * @param array<string, mixed> $fields
     * @return array<string, mixed>
     */
    private static function clean(array $fields): array
    {
        return array_filter($fields, static fn ($value) => $value !== null);
    }

    /** @param array<string, mixed>|null $body */
    private function request(string $method, string $path, ?array $body = null, bool $auth = true): array
    {
        $headers = ['Accept: application/json', 'User-Agent: tincomply-php/' . self::VERSION];
        if ($auth) {
            if ($this->apiKey === null || $this->apiKey === '') {
                throw new AuthenticationException('No API key. Pass one to the constructor or set the TINCOMPLY_API_KEY environment variable.', 401);
            }
            $headers[] = 'X-API-Key: ' . $this->apiKey;
        }
        $curl = curl_init($this->baseUrl . $path);
        $options = [
            CURLOPT_CUSTOMREQUEST => $method,
            CURLOPT_RETURNTRANSFER => true,
            CURLOPT_TIMEOUT => $this->timeout,
        ];
        if ($body !== null) {
            $headers[] = 'Content-Type: application/json';
            // An empty body must be sent as {} and not [].
            $options[CURLOPT_POSTFIELDS] = json_encode($body === [] ? new \stdClass() : $body, JSON_THROW_ON_ERROR);
        }
        $options[CURLOPT_HTTPHEADER] = $headers;
        curl_setopt_array($curl, $options);

        $text = curl_exec($curl);
        if ($text === false) {
            $reason = curl_error($curl);
            curl_close($curl);
            throw new ConnectionException("Could not reach {$this->baseUrl}: $reason");
        }
        $status = (int) curl_getinfo($curl, CURLINFO_RESPONSE_CODE);
        curl_close($curl);

        $parsed = json_decode((string) $text, true);
        if ($status >= 200 && $status < 300) {
            if (!is_array($parsed)) {
                throw new ApiException("The API answered $status without a JSON body.", $status, $text);
            }
            return $parsed;
        }
        throw self::errorFor($status, is_array($parsed) ? $parsed : $text);
    }

    private static function errorFor(int $status, mixed $body): ApiException
    {
        $message = "The API answered HTTP $status.";
        $errors = [];
        if (is_array($body)) {
            if (isset($body['message']) && is_string($body['message'])) {
                $message = $body['message'];
            } elseif (isset($body['errors']) && is_array($body['errors']) && $body['errors'] !== []) {
                $message = implode('; ', array_map('strval', $body['errors']));
            } else {
                $problems = [];
                foreach ($body as $field => $items) {
                    $field = (string) $field;
                    foreach (is_array($items) ? $items : [$items] as $item) {
                        $errors[$field][] = (string) $item;
                        $problems[] = ($field === '*' || $field === 'Request') ? (string) $item : "$field: $item";
                    }
                }
                if ($problems !== []) {
                    $message = implode('; ', $problems);
                }
            }
        }
        switch ($status) {
            case 400:
                $error = new ValidationException($message, $status, $body);
                $error->errors = $errors;
                return $error;
            case 401:
                return new AuthenticationException($message, $status, $body);
            case 404:
                return new NotFoundException($message, $status, $body);
            default:
                return new ApiException($message, $status, $body);
        }
    }
}
