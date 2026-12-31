import csv
import sys
import tempfile
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from simulator import validate_and_flag, run  # noqa: E402


class SimulatorTests(unittest.TestCase):
    def test_normal_record_is_accepted(self):
        record = {
            "timestamp": "2026-01-01T08:00:00Z",
            "sensor_id": "SENSOR-001",
            "watts": "368",
            "voltage": "9",
            "status": "open",
        }
        result = validate_and_flag(record)
        self.assertFalse(result["has_missing_values"])
        self.assertEqual(result["missing_fields"], "")
        self.assertEqual(result["watts"], 368.0)

    def test_missing_watts_is_flagged(self):
        record = {
            "timestamp": "2026-01-01T08:00:00Z",
            "sensor_id": "SENSOR-001",
            "watts": "",
            "voltage": "9",
            "status": "open",
        }
        result = validate_and_flag(record)
        self.assertTrue(result["has_missing_values"])
        self.assertEqual(result["missing_fields"], "watts")

    def test_invalid_negative_watts_is_rejected(self):
        record = {
            "timestamp": "2026-01-01T08:00:00Z",
            "sensor_id": "SENSOR-001",
            "watts": "-5",
            "voltage": "9",
            "status": "open",
        }
        with self.assertRaisesRegex(ValueError, "must not be negative"):
            validate_and_flag(record)

    def test_full_supplied_dataset_processes(self):
        input_path = PROJECT_ROOT / "input" / "practice-data.csv"
        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / "result.csv"
            summary = run(input_path, output_path, generate_count=2)
            self.assertEqual(summary["input_records"], 160)
            self.assertEqual(summary["generated_records"], 2)
            self.assertEqual(summary["output_records"], 162)
            with output_path.open(newline="", encoding="utf-8") as handle:
                self.assertEqual(len(list(csv.DictReader(handle))), 162)


if __name__ == "__main__":
    unittest.main(verbosity=2)
