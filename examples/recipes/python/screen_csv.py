"""Check every vendor in a CSV file and write the results to a new CSV.

    pip install tincomply
    python screen_csv.py ../vendors.csv results.csv

The input needs the columns vendor_id, name and tin. Each row uses one check.
"""
import csv
import sys

from tincomply import TinComply, TinComplyError, irs_match

source = sys.argv[1] if len(sys.argv) > 1 else "../vendors.csv"
target = sys.argv[2] if len(sys.argv) > 2 else "results.csv"
client = TinComply()  # reads TINCOMPLY_API_KEY

with open(source, newline="", encoding="utf-8") as infile, open(target, "w", newline="", encoding="utf-8") as outfile:
    writer = csv.writer(outfile)
    writer.writerow(["vendor_id", "name", "tin_match", "irs_message", "sanctions_hits", "check_id"])
    for row in csv.DictReader(infile):
        try:
            response = client.validate(
                ["irs-tin-name-matching", "list-sanctions"], tin=row["tin"], name=row["name"]
            )
            match = irs_match(response)  # True, False, or None when the IRS answer is still pending
            hits = len(response["listSanctionsMatchResult"].get("results") or [])
            writer.writerow([
                row["vendor_id"], row["name"],
                "pending" if match is None else ("yes" if match else "no"),
                response["irsTinNameMatchingResult"].get("message", ""), hits, response["id"],
            ])
            print(f"{row['vendor_id']}: TIN match {match}, {hits} sanctions hit(s)")
        except TinComplyError as error:
            # One bad row should not stop the file.
            writer.writerow([row["vendor_id"], row["name"], "error", str(error), "", ""])
            print(f"{row['vendor_id']}: error: {error}")

print("Wrote", target)
