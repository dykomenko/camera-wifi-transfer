import unittest

from vendor.airmtp.block_tuning import BlockTuner, MIB


class BlockTuningTests(unittest.TestCase):
    def setUp(self):
        self.events = []
        self.tuner = BlockTuner(lambda *event: self.events.append(event))

    def test_multiple_files_and_one_outlier(self):
        speeds = {1: 3.0, 2: 3.5, 4: 3.95, 8: 4.0}
        for _ in range(3):
            remaining = 23 * MIB + 123
            while remaining:
                size = self.tuner.request_size(remaining)
                self.assertTrue(0 < size <= remaining)
                speed = speeds.get(size // MIB, 3.0)
                if size == MIB and not self.tuner.samples[MIB]:
                    speed = 10.0
                self.tuner.record(size, size, size / (speed * 1e6))
                remaining -= size
        self.assertEqual(self.events[-1], ("selected", 4, 3950000))
        self.assertEqual(self.tuner.request_size(20 * MIB), 4 * MIB)
        self.assertEqual(self.tuner.request_size(123), 123)

    def test_fixed_size_skips_benchmark_and_handles_short_reply(self):
        tuner = BlockTuner(lambda *event: self.events.append(event), 4 * MIB)
        self.assertEqual(tuner.request_size(24 * MIB), 4 * MIB)
        tuner.record(4 * MIB, 4 * MIB, 1)
        self.assertEqual(tuner.request_size(123), 123)
        self.assertEqual(self.events, [])
        tuner.record(4 * MIB, 2 * MIB, 0.5)
        self.assertEqual(tuner.request_size(24 * MIB), MIB)

    def test_short_reply_disables_large_requests(self):
        self.tuner.record(4 * MIB, 2 * MIB, 0.5)
        self.assertEqual(self.tuner.request_size(8 * MIB), MIB)
        self.assertEqual(self.events, [("fallback", 1, 0)])

    def test_small_files_use_best_available_size(self):
        for _ in range(6):
            size = self.tuner.request_size(3 * MIB)
            self.tuner.record(size, size, 0.5)
        self.assertEqual(self.tuner.request_size(3 * MIB), 2 * MIB)
        self.assertEqual(self.tuner.request_size(10 * MIB), 4 * MIB)
