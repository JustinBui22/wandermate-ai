import unittest

from src.wandermate_ai.repository import MockTripRepository
from src.wandermate_ai.tools import analyze_schedule, execute_tool, get_trip


class ToolTests(unittest.TestCase):
    def setUp(self):
        self.repository = MockTripRepository()

    def test_get_trip(self):
        self.assertEqual(get_trip(self.repository, 'demo-tokyo')['name'], 'Tokyo Highlights')

    def test_missing_trip(self):
        with self.assertRaises(ValueError):
            get_trip(self.repository, 'missing')

    def test_schedule_gaps(self):
        result = analyze_schedule(self.repository, 'demo-tokyo')
        self.assertEqual(result['activity_count'], 5)
        self.assertEqual([gap['available_minutes'] for gap in result['gaps']], [150, 240, 150])

    def test_invalid_min_gap(self):
        with self.assertRaises(ValueError):
            analyze_schedule(self.repository, 'demo-tokyo', 0)

    def test_tool_allowlist(self):
        with self.assertRaises(ValueError):
            execute_tool(self.repository, 'delete_trip', {'trip_id': 'demo-tokyo'})


if __name__ == '__main__':
    unittest.main()
