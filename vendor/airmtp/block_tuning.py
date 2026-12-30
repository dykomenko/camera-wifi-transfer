"""Session-local PTP/IP tuning using only bytes needed for the download."""

from statistics import median

MIB = 1024 * 1024


class BlockTuner:
    def __init__(self, report, fixed_size=None):
        self.report = report
        self.samples = {size * MIB: [] for size in (1, 2, 4, 8)}
        self.selected = fixed_size
        self.testing = None

    def request_size(self, available):
        if self.selected:
            return min(self.selected, available)
        candidates = [size for size, rates in self.samples.items()
                      if size <= available and len(rates) < 3]
        if not candidates:
            # A file tail or a small JPEG cannot measure the next candidate.
            measured = [size for size in self.samples
                        if size <= available and len(self.samples[size]) == 3]
            self.testing = None
            return self.best(measured) if measured else available
        size = min(candidates, key=lambda n: len(self.samples[n]))
        if size != self.testing:
            self.report("test", size // MIB, 0)
            self.testing = size
        return size

    def best(self, sizes):
        speeds = {size: median(self.samples[size]) for size in sizes}
        threshold = max(speeds.values()) * 0.97
        return min(size for size, speed in speeds.items() if speed >= threshold)

    def fallback(self):
        self.selected = MIB
        self.report("fallback", 1, 0)

    def record(self, requested, received, elapsed):
        if received < requested and self.selected != MIB:
            self.fallback()
            return
        if self.selected:
            return
        rates = self.samples.get(requested)
        if rates is None or len(rates) >= 3 or elapsed <= 0:
            return
        rates.append(received / elapsed)
        if len(rates) == 3:
            self.report("median", requested // MIB, round(median(rates)))
        if all(len(values) == 3 for values in self.samples.values()):
            self.selected = self.best(self.samples)
            self.report("selected", self.selected // MIB, round(median(self.samples[self.selected])))
