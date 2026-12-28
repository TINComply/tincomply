using System.Text.Json.Serialization;

namespace TinComply
{
    /// <summary>An address, as its parts or on one line.</summary>
    public class Address
    {
        /// <summary>Street line.</summary>
        [JsonPropertyName("street")] public string? Street { get; set; }
        /// <summary>Apartment or suite.</summary>
        [JsonPropertyName("suite")] public string? Suite { get; set; }
        /// <summary>City.</summary>
        [JsonPropertyName("city")] public string? City { get; set; }
        /// <summary>Two-letter state.</summary>
        [JsonPropertyName("state")] public string? State { get; set; }
        /// <summary>Five-digit ZIP code.</summary>
        [JsonPropertyName("zip5")] public string? Zip5 { get; set; }
        /// <summary>ZIP+4 extension.</summary>
        [JsonPropertyName("zip4")] public string? Zip4 { get; set; }
        /// <summary>The whole address on one line, instead of the parts.</summary>
        [JsonPropertyName("address")] public string? OneLine { get; set; }
    }

    /// <summary>The fields of a multi-service validation. Set the ones your services need.</summary>
    public class ValidateFields : Address
    {
        /// <summary>TIN (EIN or SSN).</summary>
        [JsonPropertyName("tin")] public string? Tin { get; set; }
        /// <summary>Person or business name.</summary>
        [JsonPropertyName("name")] public string? Name { get; set; }
        /// <summary>FATCA GIIN.</summary>
        [JsonPropertyName("giin")] public string? Giin { get; set; }
        /// <summary>Legal Entity Identifier.</summary>
        [JsonPropertyName("lei")] public string? Lei { get; set; }
        /// <summary>National Provider Identifier.</summary>
        [JsonPropertyName("npi")] public string? Npi { get; set; }
        /// <summary>USDOT number.</summary>
        [JsonPropertyName("dot")] public string? Dot { get; set; }
    }
}
