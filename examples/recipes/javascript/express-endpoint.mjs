// A small web endpoint that keeps your API key on the server.
// Your front end calls POST /check-vendor; only this server talks to TIN Comply.
//
//   npm install tincomply
//   node express-endpoint.mjs
//   curl -X POST localhost:3000/check-vendor -H "Content-Type: application/json" \
//     -d '{"tin": "13-0871985", "name": "International Business Machines Corp"}'
//
// Uses Node's built-in http module, so there is nothing else to install.
import http from "node:http";
import { TinComply, ValidationError, TinComplyError, irsMatch } from "tincomply";

const client = new TinComply(); // reads TINCOMPLY_API_KEY

const server = http.createServer(async (req, res) => {
  const send = (status, body) => {
    res.writeHead(status, { "Content-Type": "application/json" });
    res.end(JSON.stringify(body));
  };
  if (req.method !== "POST" || req.url !== "/check-vendor") return send(404, { error: "Not found" });

  let raw = "";
  for await (const chunk of req) raw += chunk;
  let input;
  try {
    input = JSON.parse(raw);
  } catch {
    return send(400, { error: "Send JSON with tin and name." });
  }

  try {
    const response = await client.validate({ tin: input.tin, name: input.name }, ["irs-tin-name-matching", "list-sanctions"]);
    // Return only what the front end needs, never the raw TIN or your key.
    send(200, {
      checkId: response.id,
      tinMatch: irsMatch(response), // true, false, or null while the IRS answer is pending
      sanctionsHits: (response.listSanctionsMatchResult.results ?? []).length,
    });
  } catch (error) {
    if (error instanceof ValidationError) return send(400, { error: error.message, fields: error.errors });
    if (error instanceof TinComplyError) return send(502, { error: "The check could not be completed. Try again." });
    throw error;
  }
});

server.listen(3000, () => console.log("Listening on http://localhost:3000"));
