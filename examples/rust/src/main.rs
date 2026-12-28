// TIN Comply API with Rust (reqwest and serde_json). Set TINCOMPLY_API_KEY first.
// Run: cargo run
use std::error::Error;
use std::time::Duration;

use reqwest::blocking::Client;
use serde_json::{json, Value};

const BASE: &str = "https://www.tincomply.com/api/v1";

/// Sends one request and returns the decoded JSON. `body` is None for GET.
fn call(client: &Client, path: &str, body: Option<Value>) -> Result<Value, Box<dyn Error>> {
    let url = format!("{BASE}{path}");
    let request = match body {
        Some(body) => client
            .post(url)
            .header("X-API-Key", std::env::var("TINCOMPLY_API_KEY")?)
            .json(&body),
        None => client.get(url),
    };
    let response = request.header("Accept", "application/json").send()?;
    let status = response.status();
    let text = response.text()?;
    if !status.is_success() {
        return Err(format!("HTTP {}: {}", status.as_u16(), text).into());
    }
    Ok(serde_json::from_str(&text)?)
}

fn run() -> Result<(), Box<dyn Error>> {
    let client = Client::builder().timeout(Duration::from_secs(60)).build()?;

    let response = call(
        &client,
        "/validate/irs-tin-name-matching",
        Some(json!({ "tin": "13-0871985", "name": "International Business Machines Corp" })),
    )?;
    let irs = &response["irsTinNameMatchingResult"];
    if irs["completed"] == json!(false) {
        // The IRS was unavailable. Call /request-details with this id later.
        println!("IRS TIN match: not ready yet, id {}", response["id"].as_str().unwrap_or(""));
    } else {
        println!("IRS TIN match: {}", irs["message"].as_str().unwrap_or(""));
    }

    let response = call(&client, "/validate/list-sanctions", Some(json!({ "name": "Acme Supply LLC" })))?;
    let hits = response["listSanctionsMatchResult"]["results"].as_array().map_or(0, |list| list.len());
    println!("Sanctions screening: {hits} possible match(es)");

    let status = call(&client, "/status", None)?;
    if let Some(services) = status.as_object() {
        for (service, state) in services {
            if let Some(message) = state["message"].as_str() {
                println!("{service}: {message}");
            }
        }
    }
    Ok(())
}

fn main() {
    if let Err(error) = run() {
        eprintln!("TIN Comply error: {error}");
        std::process::exit(1);
    }
}
