// TIN Comply API with the TinComply package.  dotnet add package TinComply
using System.Text.Json;
using TinComply;

using var client = new TinComplyClient(); // reads TINCOMPLY_API_KEY

try
{
    var response = await client.TinMatchAsync("13-0871985", "International Business Machines Corp");
    if (!TinComplyClient.IsComplete(response))
    {
        // The IRS was unavailable. TIN Comply retries; wait for the final answer.
        response = await client.WaitForResultAsync(response, TimeSpan.FromMinutes(5));
    }
    var message = response.GetProperty("irsTinNameMatchingResult").GetProperty("message").GetString();
    Console.WriteLine($"IRS TIN match: {message} | match: {TinComplyClient.IrsMatch(response)}");

    response = await client.ScreenSanctionsAsync("Acme Supply LLC");
    var hits = response.GetProperty("listSanctionsMatchResult").TryGetProperty("results", out var results) ? results.GetArrayLength() : 0;
    Console.WriteLine($"Sanctions screening: {hits} possible match(es)");

    foreach (var service in (await client.StatusAsync()).EnumerateObject())
    {
        if (service.Value.ValueKind == JsonValueKind.Object)
            Console.WriteLine($"{service.Name}: {service.Value.GetProperty("message").GetString()}");
    }
}
catch (TinComplyException error)
{
    Console.Error.WriteLine($"TIN Comply error: {error.Message}");
    Environment.Exit(1);
}
