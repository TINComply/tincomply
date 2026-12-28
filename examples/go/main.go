// TIN Comply API with Go's standard library. Set TINCOMPLY_API_KEY first.
package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"os"
	"time"
)

const base = "https://www.tincomply.com/api/v1"

var client = &http.Client{Timeout: 60 * time.Second}

// call sends one request and decodes the JSON response. body may be nil for GET.
func call(method, path string, body any) (map[string]any, error) {
	var payload io.Reader
	if body != nil {
		data, err := json.Marshal(body)
		if err != nil {
			return nil, err
		}
		payload = bytes.NewReader(data)
	}
	req, err := http.NewRequest(method, base+path, payload)
	if err != nil {
		return nil, err
	}
	req.Header.Set("Accept", "application/json")
	if body != nil {
		req.Header.Set("Content-Type", "application/json")
		req.Header.Set("X-API-Key", os.Getenv("TINCOMPLY_API_KEY"))
	}
	resp, err := client.Do(req)
	if err != nil {
		return nil, err
	}
	defer resp.Body.Close()
	text, err := io.ReadAll(resp.Body)
	if err != nil {
		return nil, err
	}
	if resp.StatusCode != http.StatusOK {
		return nil, fmt.Errorf("HTTP %d: %s", resp.StatusCode, text)
	}
	var result map[string]any
	return result, json.Unmarshal(text, &result)
}

func main() {
	response, err := call("POST", "/validate/irs-tin-name-matching", map[string]string{
		"tin": "13-0871985", "name": "International Business Machines Corp",
	})
	if err != nil {
		fmt.Fprintln(os.Stderr, "TIN Comply error:", err)
		os.Exit(1)
	}
	irs := response["irsTinNameMatchingResult"].(map[string]any)
	if irs["completed"] == false {
		// The IRS was unavailable. Call /request-details with this id later.
		fmt.Println("IRS TIN match: not ready yet, id", response["id"])
	} else {
		fmt.Println("IRS TIN match:", irs["message"])
	}

	response, err = call("POST", "/validate/list-sanctions", map[string]string{"name": "Acme Supply LLC"})
	if err != nil {
		fmt.Fprintln(os.Stderr, "TIN Comply error:", err)
		os.Exit(1)
	}
	hits, _ := response["listSanctionsMatchResult"].(map[string]any)["results"].([]any)
	fmt.Println("Sanctions screening:", len(hits), "possible match(es)")

	status, err := call("GET", "/status", nil)
	if err != nil {
		fmt.Fprintln(os.Stderr, "TIN Comply error:", err)
		os.Exit(1)
	}
	for service, state := range status {
		if s, ok := state.(map[string]any); ok {
			fmt.Printf("%s: %v\n", service, s["message"])
		}
	}
}
