import argparse
import csv
from collections import defaultdict
from pathlib import Path


def build_report(paths):
    required_columns = {"record_id", "week", "site", "units"}
    records = {}
    exceptions = []
    input_rows = 0

    for path in paths:
        with path.open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.DictReader(stream)
            if not required_columns.issubset(reader.fieldnames or []):
                raise ValueError(f"{path.name}: required columns are {', '.join(sorted(required_columns))}")

            for row in reader:
                input_rows += 1
                location = f"{path.name}, line {reader.line_num}"
                record_id = (row["record_id"] or "").strip()
                week = (row["week"] or "").strip()
                site = (row["site"] or "").strip()
                units = (row["units"] or "").strip()
                if not all((record_id, week, site)) or not units.isascii() or not units.isdecimal():
                    exceptions.append(f"- {location} · rejected incomplete record or invalid units")
                    continue

                record = (week, site, int(units))
                previous = records.get(record_id)
                if previous is not None:
                    if previous != record:
                        raise ValueError(f"{location}: conflicting values for record {record_id}")
                    exceptions.append(f"- {location} · skipped repeated record {record_id}")
                    continue
                records[record_id] = record

    totals = defaultdict(int)
    for week, site, units in records.values():
        totals[week, site] += units
    accepted_units = sum(units for _, _, units in records.values())
    report_units = sum(totals.values())
    if accepted_units != report_units:
        raise ValueError("the report total does not match the accepted records")

    def escape_cell(text):
        return text.replace("|", r"\|").replace("\n", " ").replace("\r", " ")

    lines = [
        "# Weekly operations report", "", "| Period | Site | Units |",
        "| --- | --- | ---: |",
    ]
    for (week, site), units in sorted(totals.items()):
        lines.append(f"| {escape_cell(week)} | {escape_cell(site)} | {units} |")
    lines.extend([
        "",
        f"Accepted {len(records)} of {input_rows} input rows.",
        f"Accepted input total and grouped report total both equal {report_units} units.",
        "", "## Rows to review", "",
    ])
    lines.extend(exceptions or ["All input rows passed the checks."])
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Merge weekly exports and report exceptions.")
    parser.add_argument("exports", type=Path, nargs="+")
    args = parser.parse_args()
    try:
        report = build_report(args.exports)
    except (OSError, ValueError, csv.Error) as error:
        parser.exit(1, f"Refresh stopped: {error}\n")
    print(report)


if __name__ == "__main__":
    main()
