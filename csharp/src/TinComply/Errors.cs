using System;
using System.Collections.Generic;
using System.Text.Json;

namespace TinComply
{
    /// <summary>Base class for every error this library throws.</summary>
    public class TinComplyException : Exception
    {
        /// <summary>Creates the exception.</summary>
        public TinComplyException(string message, Exception? inner = null) : base(message, inner) { }
    }

    /// <summary>The API answered with an error status.</summary>
    public class ApiException : TinComplyException
    {
        /// <summary>The HTTP status code.</summary>
        public int Status { get; }

        /// <summary>The raw response body.</summary>
        public string Body { get; }

        /// <summary>Creates the exception.</summary>
        public ApiException(string message, int status, string body) : base(message)
        {
            Status = status;
            Body = body;
        }
    }

    /// <summary>401: the API key is missing, not recognized, or lacks the permission the endpoint needs.</summary>
    public class AuthenticationException : ApiException
    {
        /// <summary>Creates the exception.</summary>
        public AuthenticationException(string message, int status = 401, string body = "") : base(message, status, body) { }
    }

    /// <summary>400: the request could not be processed.</summary>
    public class ValidationException : ApiException
    {
        /// <summary>Each field at fault, with the problems found.</summary>
        public IReadOnlyDictionary<string, IReadOnlyList<string>> Errors { get; }

        /// <summary>Creates the exception.</summary>
        public ValidationException(string message, int status, string body, IReadOnlyDictionary<string, IReadOnlyList<string>> errors)
            : base(message, status, body)
        {
            Errors = errors;
        }
    }

    /// <summary>404: the request id was not found on your account.</summary>
    public class NotFoundException : ApiException
    {
        /// <summary>Creates the exception.</summary>
        public NotFoundException(string message, int status, string body) : base(message, status, body) { }
    }

    /// <summary>The API could not be reached (DNS, TLS, timeout, connection refused).</summary>
    public class ConnectionFailedException : TinComplyException
    {
        /// <summary>Creates the exception.</summary>
        public ConnectionFailedException(string message, Exception? inner = null) : base(message, inner) { }
    }

    /// <summary>WaitForResultAsync gave up before every service had a final answer.</summary>
    public class ResultPendingException : TinComplyException
    {
        /// <summary>The last response seen.</summary>
        public JsonElement Response { get; }

        /// <summary>The services still working.</summary>
        public IReadOnlyList<string> Pending { get; }

        /// <summary>Creates the exception.</summary>
        public ResultPendingException(string message, JsonElement response, IReadOnlyList<string> pending) : base(message)
        {
            Response = response;
            Pending = pending;
        }
    }
}
