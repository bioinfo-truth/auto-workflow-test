import unittest

from delivery_intervals import merge_intervals


class MergeIntervalsTests(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(merge_intervals([]), [])

    def test_unsorted_overlaps_and_gaps_preserve_input(self):
        intervals = [(12, 14), (5, 9), (1, 6), (0, 2), (10, 11)]
        original = intervals.copy()
        self.assertEqual(merge_intervals(intervals), [(0, 9), (10, 11), (12, 14)])
        self.assertEqual(intervals, original)

    def test_nested_and_duplicate_spans_do_not_shorten_union(self):
        intervals = [(1, 10), (2, 4), (1, 10), (8, 12)]
        self.assertEqual(merge_intervals(intervals), [(1, 12)])

    def test_touching_chain(self):
        self.assertEqual(merge_intervals([(6, 8), (0, 3), (3, 6)]), [(0, 8)])

    def test_invalid_endpoint_types(self):
        for value in (False, True, 1.0, "1", None):
            for interval in ((value, 2), (0, value)):
                with self.subTest(interval=interval), self.assertRaises(TypeError):
                    merge_intervals([(0, 3), interval])

    def test_negative_empty_and_reversed_intervals(self):
        for interval in ((-1, 2), (-3, -1), (0, -1), (2, 2), (4, 1)):
            with self.subTest(interval=interval), self.assertRaises(ValueError):
                merge_intervals([(0, 5), interval])


if __name__ == "__main__":
    unittest.main()
