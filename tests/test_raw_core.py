"""Reproducible unit tests for the zero-dependency RAW parser."""

import os
import struct
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from raw_core import (
    parse_raw,
    parse_raw_bytes,
    relative_intensity,
    synthesize_raw,
)


def expected_intensities(steps, start, step):
    """Reference signal used by synthesize_raw (known Gaussian peak)."""
    center = start + step * steps * 0.5
    return [
        500.0 + 15000.0 * __import__('math').exp(-((start + step * i - center) / 2.0) ** 2)
        for i in range(steps)
    ]


class TestRawCore(unittest.TestCase):
    def test_roundtrip_angles_and_intensities(self):
        blob = synthesize_raw(steps=64, start=10.0, step=0.02)
        expected = expected_intensities(64, 10.0, 0.02)
        angles, intensities, meta = parse_raw_bytes(blob, 'roundtrip.raw')
        self.assertEqual(len(angles), 64)
        self.assertEqual(len(intensities), 64)
        self.assertAlmostEqual(angles[0], 10.0, places=6)
        self.assertAlmostEqual(angles[-1], 10.0 + 0.02 * 63, places=6)
        for actual, expected_value in zip(intensities, expected):
            self.assertAlmostEqual(actual, expected_value, places=1)
        self.assertEqual(meta['num_points'], 64)
        self.assertAlmostEqual(meta['step'], 0.02, places=6)

    def test_metadata_fields(self):
        blob = synthesize_raw(sample='MXENE', comment='Ti3C2Tx')
        _, _, meta = parse_raw_bytes(blob)
        self.assertEqual(meta['sample_id'], 'MXENE')
        self.assertEqual(meta['comment'], 'Ti3C2Tx')
        self.assertAlmostEqual(meta['wavelength'], 1.5406, places=6)
        self.assertEqual(meta['date'], '20261212')

    def test_relative_intensity_normalization(self):
        self.assertEqual(relative_intensity([0, 50, 100]), [0.0, 50.0, 100.0])
        self.assertEqual(relative_intensity([]), [])
        self.assertEqual(relative_intensity([0, 0]), [0, 0])

    def test_parse_from_disk(self):
        blob = synthesize_raw(steps=32, sample='DISK')
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, 'sample.raw')
            with open(path, 'wb') as handle:
                handle.write(blob)
            angles, _, meta = parse_raw(path)
        self.assertEqual(len(angles), 32)
        self.assertEqual(meta['sample_id'], 'DISK')

    def test_rejects_truncated_file(self):
        with self.assertRaises(ValueError):
            parse_raw_bytes(b'RAW' * 10)


if __name__ == '__main__':
    unittest.main(verbosity=2)
