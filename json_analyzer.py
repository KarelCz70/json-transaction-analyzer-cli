import os
import csv
import json
import argparse
from collections import Counter


# ----------------------------
# CLI
# ----------------------------

def parse_args():
    p = argparse.ArgumentParser(
        description="Analyze transactions from a JSON file and generate reports (CSV/TXT)."
    )
    p.add_argument("--input", default="transactions.json", help="Input JSON file (default: transactions.json)")
    p.add_argument("--outdir", default="outputs", help="Output folder (default: outputs)")
    p.add_argument("--delimiter", default=";", help="CSV delimiter for outputs (default: ;)")
    p.add_argument("--min-amount", dest="min_amount", type=float, default=0, help="Minimum allowed amount (default: 0)")
    p.add_argument("--top-invalid", dest="top_invalid", type=int, default=10, help="How many invalid records to show in report.txt (default: 10)")
    return p.parse_args()


def ensure_outdir(path):
    os.makedirs(path, exist_ok=True)


# ----------------------------
# Loading / Validation
# ----------------------------

def load_json(filename):
    with open(filename, "r", encoding="utf-8") as f:
        return json.load(f)


def validate_record(record, min_amount=0):
    """
    Valid record rules:
    - must be dict
    - must contain keys: id, amount, status
    - id must be int
    - amount must be int or float and >= min_amount
    - status must be non-empty string
    Returns: (is_valid, reason)
    """
    if not isinstance(record, dict):
        return False, "record is not an object"

    for key in ("id", "amount", "status"):
        if key not in record:
            return False, f"missing key '{key}'"

    if not isinstance(record["id"], int):
        return False, "id is not int"

    amount = record["amount"]
    if not isinstance(amount, (int, float)):
        return False, "amount is not a number"

    if amount < min_amount:
        return False, f"amount < {min_amount}"

    status = record["status"]
    if not isinstance(status, str) or status.strip() == "":
        return False, "status is empty"

    return True, ""


# ----------------------------
# Analysis
# ----------------------------

def analyze_transactions(data, min_amount=0):
    valid = []
    invalid = []  # list of (index, record, reason)

    for idx, record in enumerate(data, start=1):
        ok, reason = validate_record(record, min_amount=min_amount)
        if ok:
            valid.append(record)
        else:
            invalid.append((idx, record, reason))

    amounts = [r["amount"] for r in valid]
    status_counts = Counter([r["status"] for r in valid])

    summary = {
        "valid_count": len(valid),
        "invalid_count": len(invalid),
        "total_amount": sum(amounts) if amounts else 0,
        "average_amount": round(sum(amounts) / len(amounts), 2) if amounts else 0,
        "min_amount": min(amounts) if amounts else "",
        "max_amount": max(amounts) if amounts else "",
        "status_counts": dict(status_counts),
    }

    return valid, invalid, summary


# ----------------------------
# Outputs
# ----------------------------

def save_summary_csv(summary, filename, delimiter=";"):
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, delimiter=delimiter)
        writer.writerow(["metric", "value"])

        writer.writerow(["valid_count", summary["valid_count"]])
        writer.writerow(["invalid_count", summary["invalid_count"]])
        writer.writerow(["total_amount", summary["total_amount"]])
        writer.writerow(["average_amount", summary["average_amount"]])
        writer.writerow(["min_amount", summary["min_amount"]])
        writer.writerow(["max_amount", summary["max_amount"]])

        for status, c in summary["status_counts"].items():
            writer.writerow([f"status_{status}_count", c])


def save_invalid_records_csv(invalid, filename, delimiter=";"):
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, delimiter=delimiter)
        writer.writerow(["index", "reason", "record_json"])

        for idx, record, reason in invalid:
            writer.writerow([idx, reason, json.dumps(record, ensure_ascii=False)])


def save_report_txt(summary, invalid, filename, top_invalid=10):
    with open(filename, "w", encoding="utf-8") as f:
        f.write("TRANSACTIONS REPORT\n")
        f.write("-------------------\n")
        f.write(f"Valid records: {summary['valid_count']}\n")
        f.write(f"Invalid records: {summary['invalid_count']}\n")
        f.write(f"Total amount (valid): {summary['total_amount']}\n")
        f.write(f"Average amount (valid): {summary['average_amount']}\n")
        f.write(f"Min amount (valid): {summary['min_amount']}\n")
        f.write(f"Max amount (valid): {summary['max_amount']}\n\n")

        f.write("STATUS COUNTS (valid)\n")
        f.write("---------------------\n")
        if not summary["status_counts"]:
            f.write("None\n")
        else:
            for status, c in summary["status_counts"].items():
                f.write(f"{status}: {c}\n")

        f.write(f"\nINVALID RECORDS (first {top_invalid})\n")
        f.write("--------------------------\n")
        if not invalid:
            f.write("None\n")
        else:
            for idx, record, reason in invalid[:top_invalid]:
                f.write(f"#{idx} reason={reason} record={record}\n")


# ----------------------------
# Main
# ----------------------------

def print_terminal_summary(summary, invalid):
    print("TRANSACTIONS SUMMARY")
    print("--------------------")
    print("Valid:", summary["valid_count"])
    print("Invalid:", summary["invalid_count"])
    print("Total amount:", summary["total_amount"])
    print("Average amount:", summary["average_amount"])
    print("Min amount:", summary["min_amount"])
    print("Max amount:", summary["max_amount"])

    print("\nSTATUS COUNTS (valid only)")
    print("--------------------------")
    if not summary["status_counts"]:
        print("None")
    else:
        for status, c in summary["status_counts"].items():
            print(f"{status}: {c}")

    print("\nINVALID RECORDS (first 5)")
    print("-------------------------")
    if not invalid:
        print("None")
    else:
        for idx, record, reason in invalid[:5]:
            print(f"#{idx} reason={reason} record={record}")


def main():
    args = parse_args()
    ensure_outdir(args.outdir)

    data = load_json(args.input)
    if not isinstance(data, list):
        print("JSON must contain a list of records.")
        return

    _, invalid, summary = analyze_transactions(data, min_amount=args.min_amount)
    print_terminal_summary(summary, invalid)

    summary_path = os.path.join(args.outdir, "summary.csv")
    invalid_path = os.path.join(args.outdir, "invalid_records.csv")
    report_path = os.path.join(args.outdir, "report.txt")

    save_summary_csv(summary, filename=summary_path, delimiter=args.delimiter)
    save_invalid_records_csv(invalid, filename=invalid_path, delimiter=args.delimiter)
    save_report_txt(summary, invalid, filename=report_path, top_invalid=args.top_invalid)

    print("\nSaved:")
    print(f"- {summary_path}")
    print(f"- {invalid_path}")
    print(f"- {report_path}")


if __name__ == "__main__":
    main()
