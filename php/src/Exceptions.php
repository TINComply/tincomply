<?php

declare(strict_types=1);

namespace TinComply;

/** Base class for every error this library throws. */
class TinComplyException extends \RuntimeException
{
}

/** The API answered with an error status. */
class ApiException extends TinComplyException
{
    /** @param mixed $body The decoded JSON body, or the raw text when it was not JSON. */
    public function __construct(string $message, public readonly int $status, public readonly mixed $body = null)
    {
        parent::__construct($message, $status);
    }
}

/** 401: the API key is missing, not recognized, or lacks the permission the endpoint needs. */
class AuthenticationException extends ApiException
{
}

/** 400: the request could not be processed. */
class ValidationException extends ApiException
{
    /** @var array<string, string[]> Each field at fault, with the problems found. */
    public array $errors = [];
}

/** 404: the request id was not found on your account. */
class NotFoundException extends ApiException
{
}

/** The API could not be reached (DNS, TLS, timeout, connection refused). */
class ConnectionException extends TinComplyException
{
}

/** waitForResult gave up before every service had a final answer. */
class ResultPendingException extends TinComplyException
{
    /**
     * @param array<string, mixed> $response The last response seen.
     * @param string[] $pending The services still working.
     */
    public function __construct(string $message, public readonly array $response, public readonly array $pending)
    {
        parent::__construct($message);
    }
}
