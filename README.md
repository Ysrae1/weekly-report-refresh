# Weekly report refresh and reconciliation

Two weekly operations exports can contain overlapping records. This Python sample produces a report by week and site and gives the report owner a short list of rows to review before handoff. The [first export](export-a.csv) and [second export](export-b.csv) use synthetic data.

## Review the output

The [example report](report.md) accepts four of six rows. North contributes 25 units (12 + 8 + 5) and South contributes 10, for 35 accepted units. The report lists the file and line for the repeated record and for the row with a negative quantity.

## Reproduce the report

Download the files in this folder. From that folder, run the following with Python 3. The script uses the standard library and runs offline.

```sh
python3 refresh.py export-a.csv export-b.csv > reproduced.md && diff -u report.md reproduced.md
```

An empty diff means the generated report matches the example. You can also inspect the [source script](refresh.py).

## Check the input rules

- Each row needs a record ID, a week label, a site label, and a non-negative whole number of units. A record ID must refer to the same event across both exports.
- An exact repeat counts once. An incomplete row or invalid quantity appears in the review list. If two valid rows share an ID but disagree on week, site, or units, the script exits with an error before printing a report.
- The total check compares the grouped report with the accepted input rows. Period and site labels come from the exports.

## Scope a first handoff

Start with one approved export and one existing report. Agree on the record key, exception rules, and expected totals. Deliver the rerunnable script, a comparison with the existing report, exceptions for review, and a one-page run note. Check a second reporting period before handoff if a second export is available.
