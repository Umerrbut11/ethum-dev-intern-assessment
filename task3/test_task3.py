import csv
import os
import sys

from pipeline import normalize, check, merge, run, main

HERE = os.path.dirname(__file__)


def make_row(full_name="Ann Lee", email="ann@x.com", company="X", updated_at="2026-01-01"):
    return {"id": "1", "full_name": full_name, "email": email,
            "company": company, "updated_at": updated_at}


# --- normalization ---

def test_normalize_trims_lowercases_and_title_cases():
    row = normalize(make_row(" john SMITH ", " John.Smith@Acme.com ", " Acme Inc ", " 2026-11-01 "))
    assert row["full_name"] == "John Smith"
    assert row["email"] == "john.smith@acme.com"
    assert row["company"] == "Acme Inc"
    assert row["updated_at"] == "2026-11-01"


# --- validation ---

def test_check_email():
    assert check(make_row(email="")) == "missing_email"
    assert check(make_row(email="sara@@globex.io")) == "invalid_email"
    assert check(make_row(email="tom.hardy@gmail")) == "invalid_email"
    assert check(make_row(email="ann@x.com")) is None


def test_check_date():
    assert check(make_row(updated_at="not-a-date")) == "invalid_date"
    assert check(make_row(updated_at="2026-02-30")) == "invalid_date"  # no such day
    assert check(make_row(updated_at="2026-1-5")) == "invalid_date"    # not YYYY-MM-DD
    assert check(make_row(updated_at="")) == "invalid_date"


# --- merge ---

def test_merge_newer_wins_and_fills_empty_fields():
    old = make_row(full_name="Maria Lopez", company="", updated_at="2026-10-01")
    new = make_row(full_name="", company="Umbrella Corp", updated_at="2026-11-05")
    merged = merge(old, new)
    assert merged["full_name"] == "Maria Lopez"     # filled from the older row
    assert merged["company"] == "Umbrella Corp"     # newer row wins
    assert merged["updated_at"] == "2026-11-05"


def test_merge_order_does_not_matter():
    old = make_row(company="Initech", updated_at="2026-09-30")
    new = make_row(company="Initech LLC", updated_at="2026-12-01")
    assert merge(old, new) == merge(new, old)
    assert merge(new, old)["company"] == "Initech LLC"


# --- whole pipeline ---

def test_run_on_given_file():
    clean, rejected = run(os.path.join(HERE, "contacts.csv"))
    assert rejected == [("2", "invalid_email"), ("7", "invalid_email"),
                        ("9", "invalid_date"), ("10", "missing_email")]
    assert clean == [
        ["John Smith", "john.smith@acme.com", "acme.com", "Acme Inc", "2026-11-20"],
        ["Ali Raza", "ali.raza@initech.co", "initech.co", "Initech LLC", "2026-12-01"],
        ["Maria Lopez", "maria@umbrella.org", "umbrella.org", "Umbrella Corp", "2026-11-05"],
    ]


def test_malformed_rows_do_not_crash(tmp_path):
    path = tmp_path / "bad.csv"
    path.write_text("id,full_name,email,company,updated_at\n"
                    "1,Ann Lee\n"                                    # too few: no email
                    "2,Ann Lee,ann@x.com\n"                          # too few: no date
                    "3,Bob,bob@x.com,X,2026-01-01,extra\n"           # too many: extra is cut
                    "\n")                                            # blank line
    clean, rejected = run(str(path))
    # reasons are always one of the 3 allowed values
    assert rejected == [("1", "missing_email"), ("2", "invalid_date")]
    assert clean == [["Bob", "bob@x.com", "x.com", "X", "2026-01-01"]]


def test_cli_writes_both_files(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)  # output files go to the current folder
    monkeypatch.setattr(sys, "argv", ["pipeline.py", os.path.join(HERE, "contacts.csv")])
    main()
    with open("clean.csv", newline="") as f:
        rows = list(csv.reader(f))
    assert rows[0] == ["full_name", "email", "domain", "company", "updated_at"]
    assert len(rows) == 4
    with open("rejected.csv", newline="") as f:
        rows = list(csv.reader(f))
    assert rows[0] == ["id", "reason"]
    assert len(rows) == 5


def test_bad_byte_does_not_crash(tmp_path):
    path = tmp_path / "bytes.csv"
    # \xe9 is "e with accent" in Latin-1, which is not valid UTF-8
    path.write_bytes(b"id,full_name,email,company,updated_at\n"
                     b"1,Jos\xe9 Ruiz,jose@x.com,X,2026-01-01\n")
    clean, rejected = run(str(path))
    assert rejected == []
    assert len(clean) == 1 and clean[0][1] == "jose@x.com"
