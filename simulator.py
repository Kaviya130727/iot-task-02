#!/usr/bin/env python3
"""Simulated energy readings processor for IoT Internship Task 02."""

from __future__ import annotations

import argparse
import csv
import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

REQUIRED_FIELDS = ["timestamp", "sensor_id", "watts", "voltage", "status"]
OUTPUT_FIELDS = REQUIRED_FIELDS + ["has_missing_values", "missing_fields", "record_source"]


def parse_timestamp(value: str) -> datetime:
    """Parse an ISO-8601 timestamp, accepting a trailing Z."""
    if not value or not value.strip():
        raise ValueError("timestamp is missing")
    normalized = value.strip().replace("Z", "+00:00")
    parsed = datetime.fromisoformat(normalized)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed


def read_input_csv(path: Path) -> list[dict[str, Any]]:
    """Read the supplied CSV and check that required columns exist."""
    with path.open("r", newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise ValueError("input CSV is empty or has no header")
        missing_columns = [name for name in REQUIRED_FIELDS if name not in reader.fieldnames]
        if missing_columns:
            raise ValueError(f"missing required columns: {', '.join(missing_columns)}")
        return [dict(row) for row in reader]


def validate_and_flag(record: dict[str, Any], record_source: str = "input") -> dict[str, Any]:
    """Normalize a record and flag missing values without silently filling them."""
    normalized = {field: record.get(field) for field in REQUIRED_FIELDS}
    missing = [
        field for field in REQUIRED_FIELDS
        if normalized[field] is None or str(normalized[field]).strip() == ""
    ]

    timestamp_value = normalized["timestamp"]
    if timestamp_value is not None and str(timestamp_value).strip():
        parse_timestamp(str(timestamp_value))

    for numeric_field in ("watts", "voltage"):
        value = normalized[numeric_field]
        if value is not None and str(value).strip():
            try:
                number = float(value)
            except (TypeError, ValueError) as exc:
                raise ValueError(f"{numeric_field} must be numeric") from exc
            if number < 0:
                raise ValueError(f"{numeric_field} must not be negative")
            normalized[numeric_field] = number

    normalized["has_missing_values"] = bool(missing)
    normalized["missing_fields"] = ";".join(missing)
    normalized["record_source"] = record_source
    return normalized


def generate_readings(
    count: int,
    start: datetime,
    interval_minutes: int = 60,
    seed: int = 42,
) -> list[dict[str, Any]]:
    """Create clearly synthetic timestamped readings for the fictional exercise."""
    if count < 0:
        raise ValueError("count must be zero or greater")
    if interval_minutes <= 0:
        raise ValueError("interval_minutes must be greater than zero")

    rng = random.Random(seed)
    generated = []
    for index in range(count):
        timestamp = start + timedelta(minutes=interval_minutes * index)
        generated.append({
            "timestamp": timestamp.astimezone(timezone.utc).isoformat().replace("+00:00", "Z"),
            "sensor_id": f"SENSOR-{(index % 8) + 1:03d}",
            "watts": rng.randint(20, 500),
            "voltage": rng.randint(3, 12),
            "status": rng.choice(["open", "pending", "closed"]),
        })
    return generated


def write_output_csv(records: list[dict[str, Any]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=OUTPUT_FIELDS)
        writer.writeheader()
        writer.writerows(records)


def run(input_path: Path, output_path: Path, generate_count: int = 0,
        interval_minutes: int = 60, seed: int = 42) -> dict[str, int]:
    raw_records = read_input_csv(input_path)
    processed = [validate_and_flag(row, "supplied_input") for row in raw_records]

    if generate_count:
        valid_timestamps = [
            parse_timestamp(str(row["timestamp"]))
            for row in raw_records
            if row.get("timestamp") and str(row["timestamp"]).strip()
        ]
        start = max(valid_timestamps) + timedelta(minutes=interval_minutes) if valid_timestamps else datetime.now(timezone.utc)
        generated = generate_readings(generate_count, start, interval_minutes, seed)
        processed.extend(validate_and_flag(row, "synthetic_generated") for row in generated)

    write_output_csv(processed, output_path)
    missing_count = sum(1 for row in processed if row["has_missing_values"])
    return {
        "input_records": len(raw_records),
        "generated_records": generate_count,
        "output_records": len(processed),
        "records_with_missing_values": missing_count,
    }


def main() -> None:
    project_root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser(description="Process and generate simulated energy readings.")
    parser.add_argument("--input", type=Path, default=project_root / "input" / "practice-data.csv")
    parser.add_argument("--output", type=Path, default=project_root / "output" / "simulated_readings.csv")
    parser.add_argument("--generate", type=int, default=0,
                        help="number of additional synthetic readings to generate")
    parser.add_argument("--interval-minutes", type=int, default=60)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    summary = run(args.input, args.output, args.generate, args.interval_minutes, args.seed)
    print("Simulation completed.")
    print(json.dumps(summary, indent=2))
    print(f"Output saved to: {args.output}")


if __name__ == "__main__":
    main()
