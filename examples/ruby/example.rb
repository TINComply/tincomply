# TIN Comply API with Ruby's standard library. Set TINCOMPLY_API_KEY first.
require "json"
require "net/http"
require "uri"

BASE = "https://www.tincomply.com/api/v1"

# Sends one request and returns the decoded JSON. body is nil for GET.
def call(method, path, body = nil)
  uri = URI(BASE + path)
  request = (method == "GET" ? Net::HTTP::Get : Net::HTTP::Post).new(uri)
  request["Accept"] = "application/json"
  if body
    request["Content-Type"] = "application/json"
    request["X-API-Key"] = ENV.fetch("TINCOMPLY_API_KEY")
    request.body = JSON.generate(body)
  end
  response = Net::HTTP.start(uri.host, uri.port, use_ssl: true, read_timeout: 60) { |http| http.request(request) }
  raise "HTTP #{response.code}: #{response.body}" unless response.code == "200"
  JSON.parse(response.body)
end

begin
  response = call("POST", "/validate/irs-tin-name-matching",
                  { tin: "13-0871985", name: "International Business Machines Corp" })
  irs = response["irsTinNameMatchingResult"]
  if irs["completed"] == false
    # The IRS was unavailable. Call /request-details with this id later.
    puts "IRS TIN match: not ready yet, id #{response['id']}"
  else
    puts "IRS TIN match: #{irs['message']}"
  end

  response = call("POST", "/validate/list-sanctions", { name: "Acme Supply LLC" })
  hits = response["listSanctionsMatchResult"]["results"] || []
  puts "Sanctions screening: #{hits.length} possible match(es)"

  call("GET", "/status").each do |service, state|
    puts "#{service}: #{state['message']}" if state.is_a?(Hash)
  end
rescue StandardError => error
  warn "TIN Comply error: #{error.message}"
  exit 1
end
