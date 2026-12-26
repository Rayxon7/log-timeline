import unittest
from timeline import before_first_error, parse_line, read_log


class TestTimeline(unittest.TestCase):
    def test_broken_line(self):
        self.assertIsNone(parse_line("this line is broken"))
        self.assertIsNone(parse_line("2026-13-01 10:00:00 | app | ERROR | bad month"))

    def test_sorted(self):
        events, broken = read_log("sample.log")
        self.assertEqual(broken, 1)
        times = [event["time"] for event in events]
        self.assertEqual(times, sorted(times))

    def test_first_error_and_window(self):
        events, _ = read_log("sample.log")
        first, window = before_first_error(events, 5)
        self.assertEqual(first["message"], "disk usage 100 percent")
        self.assertEqual([event["message"] for event in window],
                         ["disk usage 95 percent", "connection opened"])


if __name__ == "__main__":
    unittest.main()
