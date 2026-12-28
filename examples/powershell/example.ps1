# TIN Comply API with PowerShell. Set $env:TINCOMPLY_API_KEY first.
$Base = 'https://www.tincomply.com/api/v1'
$Headers = @{ 'X-API-Key' = $env:TINCOMPLY_API_KEY; 'Accept' = 'application/json' }

function Invoke-TinComply([string]$Path, [hashtable]$Body) {
    Invoke-RestMethod -Method Post -Uri "$Base$Path" -Headers $Headers -ContentType 'application/json' -Body ($Body | ConvertTo-Json)
}

try {
    $response = Invoke-TinComply '/validate/irs-tin-name-matching' @{ tin = '13-0871985'; name = 'International Business Machines Corp' }
    $irs = $response.irsTinNameMatchingResult
    if ($irs.completed -eq $false) {
        # The IRS was unavailable. Call /request-details with this id later.
        "IRS TIN match: not ready yet, id $($response.id)"
    } else {
        "IRS TIN match: $($irs.message)"
    }

    $response = Invoke-TinComply '/validate/list-sanctions' @{ name = 'Acme Supply LLC' }
    $hits = @($response.listSanctionsMatchResult.results).Count
    "Sanctions screening: $hits possible match(es)"

    $status = Invoke-RestMethod -Uri "$Base/status" -Headers @{ Accept = 'application/json' }
    foreach ($service in $status.PSObject.Properties) {
        if ($service.Value.message) { "$($service.Name): $($service.Value.message)" }
    }
} catch {
    Write-Error "TIN Comply error: $($_.Exception.Message)"
    exit 1
}
