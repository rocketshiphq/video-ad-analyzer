import importlib.util
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "timeline_parser", ROOT / "src/video_analysis/timeline_parser.py"
)
timeline_parser = importlib.util.module_from_spec(spec)
spec.loader.exec_module(timeline_parser)


class TimelineParserTests(unittest.TestCase):
    def test_clock_timestamp_uses_minutes_and_seconds(self):
        self.assertEqual(
            timeline_parser.parse_timeline_line("0:08: Intro"),
            {"timestamp": 8.0, "description": "[NATIVE] Intro"},
        )

    def test_bracketed_fractional_clock_and_colons_in_description(self):
        self.assertEqual(
            timeline_parser.parse_timeline_line("[1:02.5]: label: text"),
            {"timestamp": 62.5, "description": "[NATIVE] label: text"},
        )

    def test_decimal_seconds_with_suffix(self):
        self.assertEqual(
            timeline_parser.parse_timeline_line("3.5s: transition"),
            {"timestamp": 3.5, "description": "[NATIVE] transition"},
        )

    def test_decimal_seconds_without_suffix(self):
        self.assertEqual(
            timeline_parser.parse_timeline_line("70.0: final frame"),
            {"timestamp": 70.0, "description": "[NATIVE] final frame"},
        )

    def test_malformed_lines_and_out_of_range_clock_are_skipped(self):
        for line in (
            "not a timestamp: scene",
            "1:60: invalid seconds",
            "9" * 400 + ":05: oversized minute value",
            "9" * 400 + "s: non-finite seconds",
            "1.0:",
            "[1:02.5 label: missing bracket",
            "# 0:08: heading",
        ):
            with self.subTest(line=line):
                self.assertIsNone(timeline_parser.parse_timeline_line(line))


if __name__ == "__main__":
    unittest.main()
