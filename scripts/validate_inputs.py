"""Validate one JSON or CSV input file against a package JSON Schema."""

import argparse
import csv
import json
import sys
from pathlib import Path

from jsonschema import FormatChecker, validate


def convert_cell(value, property_schema):
    types = property_schema.get("type")
    if isinstance(types, list):
        if value == "" and "null" in types:
            return None
        types = next((kind for kind in types if kind != "null"), "string")
    if value == "" and types in {"string", None}:
        return value
    if types == "integer":
        return int(value)
    if types == "number":
        return float(value)
    if types == "boolean":
        lowered = value.strip().lower()
        if lowered not in {"true", "false"}:
            raise ValueError(f"Expected true/false, received {value!r}")
        return lowered == "true"
    return value


def read_payload(path, schema, csv_mode):
    if not csv_mode:
        return json.loads(path.read_text(encoding="utf-8"))
    item_schema = schema.get("items", {})
    properties = item_schema.get("properties", {})
    with path.open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames is None:
            raise ValueError("CSV file needs a header row")
        rows = []
        for line_number, row in enumerate(reader, start=2):
            converted = {}
            for key, value in row.items():
                if key not in properties:
                    converted[key] = value
                    continue
                converted[key] = convert_cell(value, properties[key])
            if None in row:
                raise ValueError(f"CSV row {line_number} has more values than the header")
            rows.append(converted)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--schema", required=True, type=Path)
    parser.add_argument("--csv", action="store_true", help="Read a CSV with a header row instead of JSON")
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    schema = json.loads(args.schema.read_text(encoding="utf-8"))
    payload = read_payload(args.input, schema, args.csv)
    validate(instance=payload, schema=schema, format_checker=FormatChecker())
    print(f"VALID: {args.input} matches {args.schema}")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"INVALID: {error}", file=sys.stderr)
        sys.exit(1)
