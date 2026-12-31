# IoT Internship – Task 02: Generate Simulated Readings

## Project objective
This project processes the supplied fictional energy-monitoring practice data, preserves its timestamps, flags missing values, and can generate additional clearly labelled synthetic readings.

## Project structure
```text
iot-task-02/
├── input/
│   ├── practice-data.csv
│   ├── data-dictionary.csv
│   └── mock-input.json
├── src/
│   └── simulator.py
├── output/
│   └── simulated_readings.csv
├── validation/
│   ├── validation-template.csv
│   ├── validation-results.csv
│   └── test_simulator.py
├── README.md
└── .gitignore
```

## Requirements
- Python 3.9 or newer
- No third-party packages are required (Python standard library only)

## Setup and run
Open a terminal in the project root.

Process the supplied data:
```bash
python src/simulator.py
```

Process the supplied data and append 24 additional synthetic readings:
```bash
python src/simulator.py --generate 24
```

Generate 12 readings at 30-minute intervals:
```bash
python src/simulator.py --generate 12 --interval-minutes 30 --seed 7
```

The default output is `output/simulated_readings.csv`. You can override input and output paths with `--input` and `--output`.

## Processing workflow
1. Read `input/practice-data.csv`.
2. Confirm that the required columns exist: `timestamp`, `sensor_id`, `watts`, `voltage`, and `status`.
3. Parse timestamps as ISO-8601 date/time values.
4. Check each required field for a blank or missing value.
5. Add `has_missing_values` and `missing_fields` to each output row.
6. Optionally generate additional synthetic readings with a reproducible random seed.
7. Write the processed records to the output CSV.

## Output fields
The output retains the five input fields and adds:
- `has_missing_values`: `True` if one or more required fields are missing; otherwise `False`.
- `missing_fields`: semicolon-separated names of missing fields; blank when none are missing.
- `record_source`: `supplied_input` or `synthetic_generated`.

Missing values are flagged, not automatically replaced. This avoids inventing measurements.

## Assumptions and limitations
- The supplied data is a fictional practice dataset, not live sensor data.
- The input timestamps are retained as supplied; generated timestamps are UTC ISO-8601 values.
- Generated sensor IDs cycle through `SENSOR-001` to `SENSOR-008`.
- Generated watts and voltage values are synthetic integer values. The ranges used by this simulator are 20–500 watts and 3–12 volts; these are exercise assumptions, not specifications from a real device.
- Numeric watts and voltage values must be non-negative. Blank values are flagged; non-numeric values, invalid timestamps, and negative numeric readings are rejected with an error.
- The program does not connect to hardware, accounts, or production systems.

## Validation
Run the automated checks:
```bash
python -m unittest discover -s validation -v
```

The validation evidence is recorded in `validation/validation-results.csv`. The test script also checks that the full supplied dataset can be processed and that generated records are appended.

## Reproducibility
The generator uses a fixed default random seed (`42`). Re-running the same command with the same input, count, interval, and seed produces the same generated readings.
