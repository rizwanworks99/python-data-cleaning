# Python Data Cleaning

A small command-line tool that cleans a messy CSV file — using **only the
Python standard library** (no pandas, no installs).

I'm Mohammed Rizwan, a 2nd-year BCA (AI & ML) student in Bangalore learning
Python data automation. This is a beginner portfolio project; the sample
data is fictional practice data, not client work.

## What it does

- Normalises headers: `" Customer Name "` → `customer_name`
- Trims whitespace and collapses repeated spaces in every cell
- Lower-cases email columns
- Drops fully-empty rows
- Removes exact duplicate rows (after cleaning), keeping the first copy
- Writes a short Markdown report of what changed

## Run it

```bash
python clean_csv.py sample/messy_customers.csv
# 7 rows in -> 4 rows out (2 duplicates, 1 empty removed)
# -> sample/messy_customers_cleaned.csv + sample/messy_customers_report.md
```

Options: `-o out.csv`, `--report report.md`, `--no-report`.

## Tests

```bash
python -m pytest tests/ -q
```

## What I learned

- `csv.DictReader`/`DictWriter` and handling `utf-8-sig` (Excel BOM)
- Why cleaning must happen *before* de-duplication
- Writing small, testable functions instead of one big script

## Next steps

- Date/number standardisation
- Flagging (not deleting) rows with invalid emails
- Optional pandas version for large files
