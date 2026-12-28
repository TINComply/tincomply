using System;
using System.Collections.Generic;
using System.Linq;
using System.Net.Http;
using System.Text;
using System.Text.Json;
using System.Text.Json.Serialization;
using System.Threading;
using System.Threading.Tasks;

namespace TinComply
{
    /// <summary>
    /// A client for the TIN Comply API. Every call returns the API's JSON response as a
    /// <see cref="JsonElement"/>; see https://www.tincomply.com/help-center/api for the fields.
    /// </summary>
    /// <example>
    /// <code>
    /// using var client = new TinComplyClient(); // reads TINCOMPLY_API_KEY
    /// var response = await client.TinMatchAsync("13-0871985", "International Business Machines Corp");
    /// Console.WriteLine(TinComplyClient.IrsMatch(response));
    /// </code>
    /// </example>
    public sealed class TinComplyClient : IDisposable
    {
        /// <summary>The library version.</summary>
        public const string Version = "0.1.0";

        /// <summary>The production API root.</summary>
        public const string DefaultBaseUrl = "https://www.tincomply.com/api/v1";

        /// <summary>The service identifiers accepted in requestedServices and in the status endpoint.</summary>
        public static readonly IReadOnlyList<string> Services = new[]
        {
            "irs-tin-name-matching", "company-name-lookup-by-ein", "company-ein-lookup-by-name", "address-validation",
            "company-details-lookup-by-name-address", "list-sanctions", "fatca-giin", "legal-entity-identifier",
            "npi-registry", "medicare-enrollment", "fmcsa-carrier",
        };

        /// <summary>The key each service's result is returned under in a validation response.</summary>
        public static readonly IReadOnlyDictionary<string, string> ResultKeys = new Dictionary<string, string>
        {
            ["irs-tin-name-matching"] = "irsTinNameMatchingResult",
            ["company-name-lookup-by-ein"] = "companyNameLookupByEinResult",
            ["company-ein-lookup-by-name"] = "companyEinLookupByNameResult",
            ["address-validation"] = "addressValidationResult",
            ["company-details-lookup-by-name-address"] = "companyDetailsLookupByNameAddressResult",
            ["list-sanctions"] = "listSanctionsMatchResult",
            ["fatca-giin"] = "fatcaGiinResult",
            ["legal-entity-identifier"] = "legalEntityIdentifierResult",
            ["npi-registry"] = "npiRegistryResult",
            ["medicare-enrollment"] = "medicareEnrollmentResult",
            ["fmcsa-carrier"] = "fmcsaCarrierResult",
        };

        /// <summary>What the result code of an IRS TIN match means.</summary>
        public static readonly IReadOnlyDictionary<int, string> IrsResultCodes = new Dictionary<int, string>
        {
            [0] = "TIN and Name match",
            [1] = "TIN was missing or not 9-digit numeric",
            [2] = "TIN entered is not currently issued",
            [3] = "TIN and Name combination does not match IRS records",
            [4] = "Invalid TIN Matching request",
            [5] = "Duplicate TIN Matching request",
            [6] = "TIN and Name combination matches IRS SSN records",
            [7] = "TIN and Name combination matches IRS EIN records",
            [8] = "TIN and Name combination matches IRS SSN and EIN records",
        };

        private static readonly JsonSerializerOptions Json = new JsonSerializerOptions
        {
            DefaultIgnoreCondition = JsonIgnoreCondition.WhenWritingNull,
        };

        private readonly HttpClient _http;
        private readonly bool _ownsHttp;
        private readonly string? _apiKey;

        /// <summary>The API root in use.</summary>
        public string BaseUrl { get; }

        /// <summary>Creates a client.</summary>
        /// <param name="apiKey">Your API key. When null, the TINCOMPLY_API_KEY environment variable is used.</param>
        /// <param name="baseUrl">The API root. Change it only for testing.</param>
        /// <param name="httpClient">An HttpClient to use. When null, the client creates and owns one with a 60 second timeout.</param>
        public TinComplyClient(string? apiKey = null, string? baseUrl = null, HttpClient? httpClient = null)
        {
            _apiKey = apiKey ?? Environment.GetEnvironmentVariable("TINCOMPLY_API_KEY");
            BaseUrl = (baseUrl ?? DefaultBaseUrl).TrimEnd('/');
            _ownsHttp = httpClient == null;
            _http = httpClient ?? new HttpClient { Timeout = TimeSpan.FromSeconds(60) };
        }

        // ------------------------------------------------------------ validations

        /// <summary>IRS TIN and name matching. One check.</summary>
        public Task<JsonElement> TinMatchAsync(string tin, string name, CancellationToken cancel = default) =>
            ValidateOne("irs-tin-name-matching", new ValidateFields { Tin = tin, Name = name }, cancel);

        /// <summary>Looks up the company name registered to an EIN.</summary>
        public Task<JsonElement> CompanyNameByEinAsync(string tin, CancellationToken cancel = default) =>
            ValidateOne("company-name-lookup-by-ein", new ValidateFields { Tin = tin }, cancel);

        /// <summary>Finds candidate companies, with masked EINs, for a company name.</summary>
        public Task<JsonElement> EinByCompanyNameAsync(string name, CancellationToken cancel = default) =>
            ValidateOne("company-ein-lookup-by-name", new ValidateFields { Name = name }, cancel);

        /// <summary>Reveals the full EIN of one candidate from <see cref="EinByCompanyNameAsync"/>.</summary>
        /// <param name="id">The id of the lookup response.</param>
        /// <param name="resultId">The id of the candidate in its results.</param>
        /// <param name="cancel">Cancels the call.</param>
        public Task<JsonElement> RevealEinAsync(string id, string resultId, CancellationToken cancel = default) =>
            Send(HttpMethod.Post, "/request-details/reveal-ein", new Dictionary<string, object?> { ["id"] = id, ["resultId"] = resultId }, true, cancel);

        /// <summary>USPS address validation and standardization.</summary>
        public Task<JsonElement> ValidateAddressAsync(Address address, CancellationToken cancel = default) =>
            ValidateOne("address-validation", address, cancel);

        /// <summary>Looks up company details by name, address or both.</summary>
        public Task<JsonElement> CompanyDetailsAsync(string? name, Address? address = null, CancellationToken cancel = default)
        {
            var a = address ?? new Address();
            return ValidateOne("company-details-lookup-by-name-address", new ValidateFields
            {
                Name = name, Street = a.Street, Suite = a.Suite, City = a.City, State = a.State, Zip5 = a.Zip5, Zip4 = a.Zip4, OneLine = a.OneLine,
            }, cancel);
        }

        /// <summary>Screens a name against sanctions and watchlists (OFAC SDN and 330+ others).</summary>
        public Task<JsonElement> ScreenSanctionsAsync(string name, CancellationToken cancel = default) =>
            ValidateOne("list-sanctions", new ValidateFields { Name = name }, cancel);

        /// <summary>Validates a FATCA GIIN against the IRS FFI list.</summary>
        public Task<JsonElement> ValidateGiinAsync(string giin, CancellationToken cancel = default) =>
            ValidateOne("fatca-giin", new ValidateFields { Giin = giin }, cancel);

        /// <summary>Validates a Legal Entity Identifier.</summary>
        public Task<JsonElement> ValidateLeiAsync(string lei, CancellationToken cancel = default) =>
            ValidateOne("legal-entity-identifier", new ValidateFields { Lei = lei }, cancel);

        /// <summary>Looks up a provider in the NPI registry. Send a name to have it compared.</summary>
        public Task<JsonElement> NpiLookupAsync(string npi, string? name = null, CancellationToken cancel = default) =>
            ValidateOne("npi-registry", new ValidateFields { Npi = npi, Name = name }, cancel);

        /// <summary>Checks a provider's Medicare enrollment and opt-out status.</summary>
        public Task<JsonElement> MedicareEnrollmentAsync(string npi, CancellationToken cancel = default) =>
            ValidateOne("medicare-enrollment", new ValidateFields { Npi = npi }, cancel);

        /// <summary>Verifies a motor carrier with the FMCSA by USDOT number.</summary>
        public Task<JsonElement> CarrierAsync(string dot, CancellationToken cancel = default) =>
            ValidateOne("fmcsa-carrier", new ValidateFields { Dot = dot }, cancel);

        /// <summary>Runs several services in one call, for one check.</summary>
        /// <param name="fields">The fields the services need.</param>
        /// <param name="services">The services to run. When null, the API runs every enabled service the fields support.</param>
        /// <param name="cancel">Cancels the call.</param>
        public Task<JsonElement> ValidateAsync(ValidateFields fields, IEnumerable<string>? services = null, CancellationToken cancel = default)
        {
            var body = JsonSerializer.Deserialize<Dictionary<string, object?>>(JsonSerializer.Serialize(fields, Json))!;
            if (services != null) body["requestedServices"] = services.ToArray();
            return Send(HttpMethod.Post, "/validate", body, true, cancel);
        }

        // ------------------------------------------------------------ results

        /// <summary>Returns a check you already ran, with its full results. Uses no check.</summary>
        public Task<JsonElement> RequestDetailsAsync(string id, CancellationToken cancel = default) =>
            Send(HttpMethod.Post, "/request-details", new Dictionary<string, object?> { ["id"] = id }, true, cancel);

        /// <summary>Lists past checks, newest first.</summary>
        /// <param name="page">Page number, starting at 1.</param>
        /// <param name="count">Page size.</param>
        /// <param name="search">A name or the last four digits of a TIN.</param>
        /// <param name="includeApi">Include checks made with API keys, not only portal checks.</param>
        /// <param name="cancel">Cancels the call.</param>
        public Task<JsonElement> HistoryAsync(int? page = null, int? count = null, string? search = null, bool? includeApi = null, CancellationToken cancel = default) =>
            Send(HttpMethod.Post, "/history", new Dictionary<string, object?> { ["page"] = page, ["count"] = count, ["search"] = search, ["includeApi"] = includeApi }, true, cancel);

        /// <summary>
        /// Polls <see cref="RequestDetailsAsync"/> until every result is final. A response that is already
        /// complete is returned as it is, without a call.
        /// </summary>
        /// <exception cref="ResultPendingException">The timeout passed and a service was still working.</exception>
        public Task<JsonElement> WaitForResultAsync(JsonElement response, TimeSpan? timeout = null, TimeSpan? interval = null, CancellationToken cancel = default)
        {
            if (IsComplete(response)) return Task.FromResult(response);
            if (response.ValueKind != JsonValueKind.Object || !response.TryGetProperty("id", out var id) || id.ValueKind != JsonValueKind.String)
                throw new TinComplyException("The response has no id to look up.");
            return WaitForResultAsync(id.GetString()!, timeout, interval, cancel);
        }

        /// <summary>Polls <see cref="RequestDetailsAsync"/> for the check with this id until every result is final.</summary>
        /// <exception cref="ResultPendingException">The timeout passed and a service was still working.</exception>
        public async Task<JsonElement> WaitForResultAsync(string id, TimeSpan? timeout = null, TimeSpan? interval = null, CancellationToken cancel = default)
        {
            var limit = timeout ?? TimeSpan.FromMinutes(5);
            var pause = interval ?? TimeSpan.FromSeconds(5);
            var deadline = DateTime.UtcNow + limit;
            while (true)
            {
                var last = await RequestDetailsAsync(id, cancel).ConfigureAwait(false);
                var waiting = PendingServices(last);
                if (waiting.Count == 0) return last;
                if (DateTime.UtcNow + pause > deadline)
                    throw new ResultPendingException($"Still waiting on {string.Join(", ", waiting)} after {limit.TotalSeconds:0.##} seconds.", last, waiting);
                await Task.Delay(pause, cancel).ConfigureAwait(false);
            }
        }

        // ------------------------------------------------------------ status

        /// <summary>The operating status of every validation service. No API key needed.</summary>
        public Task<JsonElement> StatusAsync(CancellationToken cancel = default) =>
            Send(HttpMethod.Get, "/status", null, false, cancel);

        /// <summary>The operating status of one service. No API key needed.</summary>
        public Task<JsonElement> ServiceStatusAsync(string service, CancellationToken cancel = default)
        {
            if (!Services.Contains(service))
                throw new ArgumentException($"Unknown service \"{service}\". Expected one of: {string.Join(", ", Services)}", nameof(service));
            return Send(HttpMethod.Get, "/status/" + Uri.EscapeDataString(service), null, false, cancel);
        }

        // ------------------------------------------------------------ helpers

        /// <summary>The services in a validation response whose result is not final yet.</summary>
        public static IReadOnlyList<string> PendingServices(JsonElement response)
        {
            var waiting = new List<string>();
            if (response.ValueKind != JsonValueKind.Object) return waiting;
            foreach (var service in Services)
            {
                if (response.TryGetProperty(ResultKeys[service], out var result) && result.ValueKind == JsonValueKind.Object
                    && result.TryGetProperty("completed", out var completed) && completed.ValueKind == JsonValueKind.False)
                    waiting.Add(service);
            }
            return waiting;
        }

        /// <summary>True when every result in a validation response is final.</summary>
        public static bool IsComplete(JsonElement response) => PendingServices(response).Count == 0;

        /// <summary>
        /// Whether an IRS TIN match came back as a match: true for result codes 0, 6, 7 and 8, false for
        /// any other code, and null when there is no final IRS result yet.
        /// </summary>
        public static bool? IrsMatch(JsonElement response)
        {
            if (response.ValueKind != JsonValueKind.Object || !response.TryGetProperty("irsTinNameMatchingResult", out var result) || result.ValueKind != JsonValueKind.Object)
                return null;
            if (result.TryGetProperty("completed", out var completed) && completed.ValueKind == JsonValueKind.False) return null;
            if (!result.TryGetProperty("result", out var code) || code.ValueKind != JsonValueKind.Number) return null;
            var value = code.GetInt32();
            return value == 0 || value == 6 || value == 7 || value == 8;
        }

        /// <summary>Releases the HttpClient when this client created it.</summary>
        public void Dispose()
        {
            if (_ownsHttp) _http.Dispose();
        }

        // ------------------------------------------------------------ plumbing

        private Task<JsonElement> ValidateOne(string service, object fields, CancellationToken cancel) =>
            Send(HttpMethod.Post, "/validate/" + service, fields, true, cancel);

        private async Task<JsonElement> Send(HttpMethod method, string path, object? body, bool auth, CancellationToken cancel)
        {
            using var request = new HttpRequestMessage(method, BaseUrl + path);
            request.Headers.TryAddWithoutValidation("Accept", "application/json");
            request.Headers.TryAddWithoutValidation("User-Agent", "tincomply-dotnet/" + Version);
            if (auth)
            {
                if (string.IsNullOrEmpty(_apiKey))
                    throw new AuthenticationException("No API key. Pass apiKey or set the TINCOMPLY_API_KEY environment variable.");
                request.Headers.TryAddWithoutValidation("X-API-Key", _apiKey);
            }
            if (body is Dictionary<string, object?> map)
                body = map.Where(entry => entry.Value != null).ToDictionary(entry => entry.Key, entry => entry.Value);
            if (body != null)
                request.Content = new StringContent(JsonSerializer.Serialize(body, body.GetType(), Json), Encoding.UTF8, "application/json");

            int status;
            string text;
            try
            {
                using var response = await _http.SendAsync(request, cancel).ConfigureAwait(false);
                status = (int)response.StatusCode;
                text = await response.Content.ReadAsStringAsync().ConfigureAwait(false);
            }
            catch (HttpRequestException error)
            {
                throw new ConnectionFailedException($"Could not reach {BaseUrl}: {error.InnerException?.Message ?? error.Message}", error);
            }
            catch (TaskCanceledException error) when (!cancel.IsCancellationRequested)
            {
                throw new ConnectionFailedException($"Could not reach {BaseUrl}: no response within {_http.Timeout.TotalSeconds:0.##} seconds", error);
            }

            JsonElement? parsed = null;
            if (!string.IsNullOrWhiteSpace(text))
            {
                try
                {
                    using var document = JsonDocument.Parse(text);
                    parsed = document.RootElement.Clone();
                }
                catch (JsonException)
                {
                    parsed = null;
                }
            }

            if (status >= 200 && status < 300)
            {
                if (parsed == null) throw new ApiException($"The API answered {status} without a JSON body.", status, text);
                return parsed.Value;
            }
            throw ErrorFor(status, parsed, text);
        }

        private static ApiException ErrorFor(int status, JsonElement? body, string text)
        {
            var errors = new Dictionary<string, IReadOnlyList<string>>();
            string? message = null;
            if (body is JsonElement b && b.ValueKind == JsonValueKind.Object)
            {
                if (b.TryGetProperty("message", out var m) && m.ValueKind == JsonValueKind.String)
                {
                    message = m.GetString();
                }
                else if (b.TryGetProperty("errors", out var list) && list.ValueKind == JsonValueKind.Array && list.GetArrayLength() > 0)
                {
                    message = string.Join("; ", list.EnumerateArray().Select(Text));
                }
                else
                {
                    var problems = new List<string>();
                    foreach (var field in b.EnumerateObject())
                    {
                        var items = field.Value.ValueKind == JsonValueKind.Array
                            ? field.Value.EnumerateArray().Select(Text).ToList()
                            : new List<string> { Text(field.Value) };
                        errors[field.Name] = items;
                        problems.AddRange(items.Select(i => field.Name == "*" || field.Name == "Request" ? i : $"{field.Name}: {i}"));
                    }
                    if (problems.Count > 0) message = string.Join("; ", problems);
                }
            }
            message ??= $"The API answered HTTP {status}.";
            switch (status)
            {
                case 400: return new ValidationException(message, status, text, errors);
                case 401: return new AuthenticationException(message, status, text);
                case 404: return new NotFoundException(message, status, text);
                default: return new ApiException(message, status, text);
            }
        }

        private static string Text(JsonElement value) =>
            value.ValueKind == JsonValueKind.String ? value.GetString() ?? "" : value.ToString();
    }
}
