// Vendor onboarding: one check that runs TIN matching, sanctions screening and
// address validation together, then a simple pass or review decision.
//
//   npm install tincomply
//   node vendor-onboarding.mjs
import { TinComply, irsMatch } from "tincomply";

const client = new TinComply(); // reads TINCOMPLY_API_KEY

const vendor = {
  tin: "13-0871985",
  name: "International Business Machines Corp",
  address: "1 New Orchard Rd, Armonk NY 10504",
};

// One call, one check, three services.
let response = await client.validate(vendor, ["irs-tin-name-matching", "list-sanctions", "address-validation"]);
// If the IRS was unavailable, wait for the final answer (up to 5 minutes).
response = await client.waitForResult(response, { timeout: 300_000 });

const tinOk = irsMatch(response) === true;
const sanctionsHits = response.listSanctionsMatchResult.results ?? [];
const address = response.addressValidationResult;
const addressOk = address.found === true;

console.log("TIN and name match: ", tinOk ? "yes" : "no", "-", response.irsTinNameMatchingResult.message);
console.log("Sanctions screening:", `${sanctionsHits.length} possible match(es)`);
console.log("Address:            ", addressOk ? "confirmed by USPS" : "not confirmed by USPS", "-", address.street ?? "", address.city ?? "", address.state ?? "", address.zip5 ?? "");

if (tinOk && addressOk && sanctionsHits.length === 0) {
  console.log("Decision: approve");
} else {
  console.log("Decision: send to review. Check id:", response.id);
}
