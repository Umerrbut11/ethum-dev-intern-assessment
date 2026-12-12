import csv
import re
import sys
from datetime import datetime

COLUMNS = ["id", "full_name", "email", "company", "updated_at"]
EMAIL = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")  # something@something.something, only one @


def normalize(row):
    row = {key: value.strip() for key, value in row.items()}  # trim every field
    row["email"] = row["email"].lower()
    row["full_name"] = " ".join(row["full_name"].split()).title()  # also squeezes inner spaces
    return row


def is_valid_date(text):
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", text):  # must look exactly like YYYY-MM-DD
        return False
    try:
        datetime.strptime(text, "%Y-%m-%d")  # must also be a real day (no 2026-02-30)
        return True
    except ValueError:
        return False


def check(row):
    # return why the row is rejected, or None if it is fine
    if not row["email"]:
        return "missing_email"
    if not EMAIL.fullmatch(row["email"]):
        return "invalid_email"
    if not is_valid_date(row["updated_at"]):
        return "invalid_date"
    return None


def merge(old, new):
    if new["updated_at"] < old["updated_at"]:  # YYYY-MM-DD strings sort like dates
        old, new = new, old
    # newer row wins field by field, but an empty field is filled from the older row
    return {key: new[key] or old[key] for key in new}


def run(path):
    by_email = {}  # email -> merged row (a dict keeps the order emails were first seen)
    rejected = []  # (id, reason)

    # errors="replace": a bad (non-UTF-8) byte becomes the "replacement character" instead of crashing
    with open(path, newline="", encoding="utf-8-sig", errors="replace") as f:
        reader = csv.reader(f)
        next(reader, None)  # skip the header line
        for fields in reader:
            if not fields:  # blank line
                continue
            # wrong number of columns: pad short rows with "", cut long rows to 5
            fields = (fields + [""] * len(COLUMNS))[:len(COLUMNS)]
            row = normalize(dict(zip(COLUMNS, fields)))
            reason = check(row)
            if reason:
                rejected.append((row["id"], reason))
            elif row["email"] in by_email:  # duplicate: merge with the one we already have
                by_email[row["email"]] = merge(by_email[row["email"]], row)
            else:
                by_email[row["email"]] = row

    clean = []
    for row in by_email.values():
        domain = row["email"].split("@")[1]
        clean.append([row["full_name"], row["email"], domain, row["company"], row["updated_at"]])
    return clean, rejected


def main():
    if len(sys.argv) != 2:
        print("usage: python pipeline.py contacts.csv")
        sys.exit(1)

    clean, rejected = run(sys.argv[1])

    with open("clean.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["full_name", "email", "domain", "company", "updated_at"])
        writer.writerows(clean)

    with open("rejected.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["id", "reason"])
        writer.writerows(rejected)

    print(f"{len(clean)} clean rows -> clean.csv, {len(rejected)} rejected rows -> rejected.csv")


if __name__ == "__main__":
    main()
