// TIN Comply API with the tincomply package.  npm install tincomply
import { TinComply, TinComplyError, irsMatch, isComplete } from "tincomply";

const client = new TinComply(); // reads TINCOMPLY_API_KEY

try {
  let response = await client.tinMatch("13-0871985", "International Business Machines Corp");
  if (!isComplete(response)) {
    // The IRS was unavailable. TIN Comply retries; wait for the final answer.
    response = await client.waitForResult(response, { timeout: 300_000 });
  }
  console.log("IRS TIN match:", response.irsTinNameMatchingResult.message, "| match:", irsMatch(response));

  response = await client.screenSanctions("Acme Supply LLC");
  const hits = response.listSanctionsMatchResult.results ?? [];
  console.log("Sanctions screening:", hits.length, "possible match(es)");

  for (const [service, state] of Object.entries(await client.status())) {
    if (typeof state === "object") console.log(`${service}: ${state.message}`);
  }
} catch (error) {
  if (!(error instanceof TinComplyError)) throw error;
  console.error("TIN Comply error:", error.message);
  process.exitCode = 1;
}
