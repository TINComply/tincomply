// TIN Comply API with the tincomply-go module. Set TINCOMPLY_API_KEY first.
//
//	go run .
package main

import (
	"context"
	"fmt"
	"os"
	"time"

	tincomply "github.com/TINComply/tincomply-go"
)

func main() {
	ctx := context.Background()
	client := tincomply.New("") // reads TINCOMPLY_API_KEY

	response, err := client.TinMatch(ctx, "13-0871985", "International Business Machines Corp")
	if err != nil {
		fail(err)
	}
	if !response.Complete() {
		// The IRS was unavailable. TIN Comply retries; wait for the final answer.
		response, err = client.WaitForResult(ctx, response.ID(), 5*time.Minute, 5*time.Second)
		if err != nil {
			fail(err)
		}
	}
	match, _ := response.IRSMatch()
	fmt.Println("IRS TIN match:", response.Result("irs-tin-name-matching")["message"], "| match:", match)

	response, err = client.ScreenSanctions(ctx, "Acme Supply LLC")
	if err != nil {
		fail(err)
	}
	hits, _ := response.Result("list-sanctions")["results"].([]any)
	fmt.Println("Sanctions screening:", len(hits), "possible match(es)")

	status, err := client.Status(ctx)
	if err != nil {
		fail(err)
	}
	for service, state := range status {
		if s, ok := state.(map[string]any); ok {
			fmt.Printf("%s: %v\n", service, s["message"])
		}
	}
}

func fail(err error) {
	fmt.Fprintln(os.Stderr, "TIN Comply error:", err)
	os.Exit(1)
}
