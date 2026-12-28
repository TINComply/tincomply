// Unit tests. They run against a fake HTTP handler, never the real API.
using System.Net;
using System.Text;
using System.Text.Json;
using TinComply;
using Xunit;

public class ClientTests
{
    const string Key = "test-key";

    sealed class Fake : HttpMessageHandler
    {
        public readonly List<(string Method, string Path, string? Key, string? Body)> Calls = new();
        public int DetailsCalls;

        protected override async Task<HttpResponseMessage> SendAsync(HttpRequestMessage request, CancellationToken cancel)
        {
            var text = request.Content == null ? null : await request.Content.ReadAsStringAsync(cancel);
            var key = request.Headers.TryGetValues("X-API-Key", out var v) ? v.First() : null;
            var path = request.RequestUri!.AbsolutePath;
            Calls.Add((request.Method.Method, path, key, text));
            var body = text == null ? default : JsonDocument.Parse(text).RootElement;
            string Field(string name) => body.ValueKind == JsonValueKind.Object && body.TryGetProperty(name, out var f) ? f.GetString() ?? "" : "";

            if (request.Method == HttpMethod.Get)
                return path.StartsWith("/status") ? Reply(200, """{"list-sanctions":{"code":0,"message":"Operational"}}""") : Reply(405, "<html>nope</html>");
            if (key != Key) return Reply(401, """{"message":"Invalid API Key"}""");
            switch (path)
            {
                case "/validate/list-sanctions":
                    return Field("name") == ""
                        ? Reply(400, """{"*":["At least one field is required."],"Request":["Name missing for the requested List service"]}""")
                        : Reply(200, """{"id":"abc","listSanctionsMatchResult":{"completed":true,"anyFiltered":false}}""");
                case "/validate/irs-tin-name-matching":
                    return Field("name") == "PENDING CO"
                        ? Reply(200, """{"id":"pend","irsTinNameMatchingResult":{"completed":false}}""")
                        : Reply(200, """{"id":"irs1","irsTinNameMatchingResult":{"result":7,"message":"TIN and Name combination matches IRS EIN records","completed":true}}""");
                case "/request-details":
                    if (Field("id") == "pend")
                        return ++DetailsCalls >= 2
                            ? Reply(200, """{"id":"pend","irsTinNameMatchingResult":{"result":3,"completed":true}}""")
                            : Reply(200, """{"id":"pend","irsTinNameMatchingResult":{"completed":false}}""");
                    if (Field("id") == "never") return Reply(200, """{"id":"never","irsTinNameMatchingResult":{"completed":false}}""");
                    return Reply(404, """{"url":"/api/v1/request-details","errors":["The id provided could not be found"]}""");
                case "/boom":
                    return Reply(500, "boom");
                default:
                    return Reply(200, """{"id":"x"}""");
            }
        }

        static HttpResponseMessage Reply(int status, string body) =>
            new((HttpStatusCode)status) { Content = new StringContent(body, Encoding.UTF8, body.StartsWith("{") ? "application/json" : "text/html") };
    }

    static (TinComplyClient Client, Fake Fake) Make(string? key = Key)
    {
        var fake = new Fake();
        return (new TinComplyClient(key, "http://stub.test/", new HttpClient(fake)), fake);
    }

    static JsonElement Body(Fake fake) => JsonDocument.Parse(fake.Calls[^1].Body ?? "{}").RootElement;
    static string Canon(JsonElement e) => JsonSerializer.Serialize(e.EnumerateObject().OrderBy(p => p.Name).ToDictionary(p => p.Name, p => p.Value));
    static string Canon(string json) => Canon(JsonDocument.Parse(json).RootElement);

    [Fact]
    public async Task Sends_key_and_json()
    {
        var (c, f) = Make();
        await c.ScreenSanctionsAsync("ACME SUPPLY LLC");
        Assert.Equal(("POST", "/validate/list-sanctions", Key), (f.Calls[^1].Method, f.Calls[^1].Path, f.Calls[^1].Key));
        Assert.Equal("""{"name":"ACME SUPPLY LLC"}""", f.Calls[^1].Body);
    }

    [Fact]
    public async Task Every_service_goes_to_its_endpoint()
    {
        var (c, f) = Make();
        var cases = new (Func<Task> Call, string Path, string Body)[]
        {
            (() => c.TinMatchAsync("130871985", "ACME"), "/validate/irs-tin-name-matching", """{"tin":"130871985","name":"ACME"}"""),
            (() => c.CompanyNameByEinAsync("130871985"), "/validate/company-name-lookup-by-ein", """{"tin":"130871985"}"""),
            (() => c.EinByCompanyNameAsync("ACME"), "/validate/company-ein-lookup-by-name", """{"name":"ACME"}"""),
            (() => c.ValidateAddressAsync(new Address { Street = "1 Main St", City = "Austin", State = "TX", Zip5 = "78701" }), "/validate/address-validation",
                """{"street":"1 Main St","city":"Austin","state":"TX","zip5":"78701"}"""),
            (() => c.ValidateAddressAsync(new Address { OneLine = "1 Main St, Austin TX 78701" }), "/validate/address-validation", """{"address":"1 Main St, Austin TX 78701"}"""),
            (() => c.CompanyDetailsAsync("ACME", new Address { City = "Austin" }), "/validate/company-details-lookup-by-name-address", """{"name":"ACME","city":"Austin"}"""),
            (() => c.ValidateGiinAsync("98Q96B.00000.LE.250"), "/validate/fatca-giin", """{"giin":"98Q96B.00000.LE.250"}"""),
            (() => c.ValidateLeiAsync("5493001KJTIIGC8Y1R12"), "/validate/legal-entity-identifier", """{"lei":"5493001KJTIIGC8Y1R12"}"""),
            (() => c.NpiLookupAsync("1234567893"), "/validate/npi-registry", """{"npi":"1234567893"}"""),
            (() => c.NpiLookupAsync("1234567893", "DR A"), "/validate/npi-registry", """{"npi":"1234567893","name":"DR A"}"""),
            (() => c.MedicareEnrollmentAsync("1234567893"), "/validate/medicare-enrollment", """{"npi":"1234567893"}"""),
            (() => c.CarrierAsync("123456"), "/validate/fmcsa-carrier", """{"dot":"123456"}"""),
            (() => c.RevealEinAsync("abc", "r1"), "/request-details/reveal-ein", """{"id":"abc","resultId":"r1"}"""),
            (() => c.HistoryAsync(2, 10, "acme", true), "/history", """{"page":2,"count":10,"search":"acme","includeApi":true}"""),
            (() => c.HistoryAsync(), "/history", "{}"),
            (() => c.ValidateAsync(new ValidateFields { Tin = "130871985", Name = "ACME" }, new[] { "irs-tin-name-matching", "list-sanctions" }), "/validate",
                """{"tin":"130871985","name":"ACME","requestedServices":["irs-tin-name-matching","list-sanctions"]}"""),
            (() => c.ValidateAsync(new ValidateFields { Name = "ACME" }), "/validate", """{"name":"ACME"}"""),
        };
        foreach (var (call, path, body) in cases)
        {
            await call();
            Assert.Equal(path, f.Calls[^1].Path);
            Assert.Equal(Canon(body), Canon(Body(f)));
        }
    }

    [Fact]
    public async Task Status_needs_no_key()
    {
        var (c, f) = Make("");
        Assert.True((await c.StatusAsync()).TryGetProperty("list-sanctions", out _));
        Assert.Null(f.Calls[^1].Key);
        await c.ServiceStatusAsync("list-sanctions");
        Assert.Equal("/status/list-sanctions", f.Calls[^1].Path);
        await Assert.ThrowsAsync<ArgumentException>(() => c.ServiceStatusAsync("nope"));
        var before = f.Calls.Count;
        await Assert.ThrowsAsync<AuthenticationException>(() => c.ScreenSanctionsAsync("ACME"));
        Assert.Equal(before, f.Calls.Count);
    }

    [Fact]
    public async Task Errors()
    {
        var (bad, _) = Make("wrong");
        var auth = await Assert.ThrowsAsync<AuthenticationException>(() => bad.ScreenSanctionsAsync("ACME"));
        Assert.Equal((401, "Invalid API Key"), (auth.Status, auth.Message));

        var (c, _) = Make();
        var invalid = await Assert.ThrowsAsync<ValidationException>(() => c.ScreenSanctionsAsync(""));
        Assert.Equal(new[] { "Name missing for the requested List service" }, invalid.Errors["Request"]);
        Assert.Contains("Name missing", invalid.Message);

        var missing = await Assert.ThrowsAsync<NotFoundException>(() => c.RequestDetailsAsync("missing"));
        Assert.Equal("The id provided could not be found", missing.Message);

        var down = new TinComplyClient(Key, "http://127.0.0.1:1", new HttpClient { Timeout = TimeSpan.FromSeconds(3) });
        await Assert.ThrowsAsync<ConnectionFailedException>(() => down.ScreenSanctionsAsync("ACME"));
    }

    [Fact]
    public async Task Pending_helpers_and_wait()
    {
        var (c, f) = Make();
        var done = await c.TinMatchAsync("130871985", "ACME");
        Assert.True(TinComplyClient.IsComplete(done));
        Assert.True(TinComplyClient.IrsMatch(done));
        var before = f.Calls.Count;
        await c.WaitForResultAsync(done);
        Assert.Equal(before, f.Calls.Count);

        var waiting = await c.TinMatchAsync("130871985", "PENDING CO");
        Assert.Equal(new[] { "irs-tin-name-matching" }, TinComplyClient.PendingServices(waiting));
        Assert.Null(TinComplyClient.IrsMatch(waiting));
        var final = await c.WaitForResultAsync(waiting, TimeSpan.FromSeconds(10), TimeSpan.FromMilliseconds(10));
        Assert.False(TinComplyClient.IrsMatch(final));
        Assert.Equal(2, f.DetailsCalls);

        var pending = await Assert.ThrowsAsync<ResultPendingException>(() => c.WaitForResultAsync("never", TimeSpan.FromMilliseconds(50), TimeSpan.FromMilliseconds(20)));
        Assert.Equal(new[] { "irs-tin-name-matching" }, pending.Pending);
    }
}
