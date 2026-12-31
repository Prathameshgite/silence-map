import io
import struct
import unittest
import wave
from quiet import intervals


def detect(samples, channels=1, minimum=20, db=-40, width=2):
    stream = io.BytesIO()
    with wave.open(stream, "wb") as out:
        out.setparams((channels, width, 1000, 0, "NONE", ""))
        out.writeframes(struct.pack(f"<{len(samples)}h", *samples))
    stream.seek(0)
    with wave.open(stream, "rb") as source:
        return list(intervals(source, db, minimum))


class Tests(unittest.TestCase):
    def test_boundaries(self):
        self.assertEqual(detect([0]*20 + [800]*10 + [0]*25),
                         [(0, 0.02), (0.03, 0.055)])

    def test_short_gap(self):
        self.assertEqual(detect([0]*19), [])

    def test_one_active_channel(self):
        self.assertEqual(detect([0, 400]*40, channels=2), [])

    def test_no_phase_cancellation(self):
        self.assertEqual(detect([900, -900]*40, channels=2), [])

    def test_low_noise(self):
        self.assertEqual(detect([-300]*30), [(0, 0.03)])

    def test_threshold(self):
        self.assertEqual(detect([300]*30, db=-50), [])

    def test_invalid_settings(self):
        for settings in [dict(width=1), dict(db=float("nan")), dict(minimum=0)]:
            with self.assertRaises(ValueError):
                detect([0]*40, **settings)
