import argparse
from pprint import pprint

from mendline.analyzer import analyze_with_report, clean_csv


def main():
    # Get the input and optional output paths from the terminal.
    parser = argparse.ArgumentParser(description="Analyze CSV data quality.")
    parser.add_argument("csv_file", help="Path to a CSV file")
    parser.add_argument("--output", help="Save a cleaned CSV")
    args = parser.parse_args()

    # Analyze the CSV and display the report.
    result = analyze_with_report(args.csv_file)
    pprint(result["report"])

    # Save a cleaned copy if an output path was provided.
    if args.output:
        cleaned = clean_csv(args.csv_file)
        cleaned.to_csv(args.output, index=False, mode="x")
        print(f"Cleaned CSV saved to {args.output}")


if __name__ == "__main__":
    main()
