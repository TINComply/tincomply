"""Handle a result that is not ready: keep the id, then ask again later.

Almost every result comes back at once. When the IRS is unavailable the result
has completed: false and TIN Comply retries it for you. This shows both ways
to pick up the final answer.

    pip install tincomply
    python pending_results.py
"""
from tincomply import ResultPending, TinComply, is_complete, pending_services

client = TinComply()  # reads TINCOMPLY_API_KEY

response = client.tin_match("13-0871985", "International Business Machines Corp")
check_id = response["id"]  # store this with your vendor record

if is_complete(response):
    print("Final answer straight away:", response["irsTinNameMatchingResult"]["message"])
else:
    print("Not ready yet. Waiting on:", ", ".join(pending_services(response)))

    # Way 1: let the library poll for you.
    try:
        response = client.wait_for_result(check_id, timeout=120, interval=10)
        print("Final answer:", response["irsTinNameMatchingResult"]["message"])
    except ResultPending:
        # Way 2: come back later (a scheduled job, for example) with the stored id.
        print("Still pending. Later, call client.request_details(check_id) with", check_id)

# request_details returns a check you already ran. It does not use a check.
again = client.request_details(check_id)
print("Looked up again by id:", again["irsTinNameMatchingResult"].get("message", "pending"))
