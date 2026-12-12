"""
raw_core.py - Bruker RAW V3/V4 binary parser, zero-dependency core.

This module extracts the binary parsing logic shared by `raw_to_table.py` and
`raw_to_origin.py` into a single, importable, NumPy-free implementation.

Why this exists
---------------
The original scripts required NumPy solely for `linspace`, `array` and `.max()`.
For a drag-and-drop tool aimed at lab users, that dependency is unnecessary.
This core uses only the Python standard library, so the toolchain runs on any
Python 3.8+ installation without a scientific stack.

Supported layout (empirically reverse-engineered, Bruker RAW V3/V4)
-------------------------------------------------------------------
offset  16 (10B) : measurement date
offset  26 (10B) : measurement time
offset 326 (60B) : sample id
offset 386 (160B): comment
offset 712 ( 4B) : range-header length
offset 716 ( 4B) : number of 2theta steps
offset 728 ( 8B) : start 2theta (float64)
offset 808 ( 4B) : tube high voltage (float32)
offset 888 ( 8B) : step size (float64, fallback 0.01637)
offset 952 ( 8B) : wavelength (float64)
tail         : one float32 intensity per step

License: MIT
"""

import math
import os
import struct

RANGE_OFFSET = 712
DEFAULT_STEP = 0.01637
MIN_PLAUSIBLE_INTENSITY = 50.0
MAX_PLAUSIBLE_INTENSITY = 200000.0
SYNC_SEARCH_WINDOW = 400


def _read_u32(data, offset):
    return struct.unpack_from('<I', data, offset)[0]


def _read_f64(data, offset):
    return struct.unpack_from('<d', data, offset)[0]


def _read_f32(data, offset):
    return struct.unpack_from('<f', data, offset)[0]


def _read_text(data, offset, length):
    return data[offset:offset + length].decode('latin-1', errors='replace').rstrip('\x00').strip()


def parse_raw_bytes(data, name='sample'):
    """Parse Bruker RAW V3/V4 bytes into (angles, intensities, meta).

    Pure-stdlib counterpart of the numpy-based parser. Intensities are returned
    as ``list[float]`` and angles as ``list[float]`` so downstream code needs no
    third-party array type.
    """
    if len(data) < RANGE_OFFSET + 248:
        raise ValueError('File too short to be a Bruker RAW V3/V4 scan.')

    r = RANGE_OFFSET
    steps = _read_u32(data, r + 4)
    if steps <= 0 or steps > 5_000_000:
        raise ValueError(f'Implausible step count: {steps}')

    start = _read_f64(data, r + 16)
    if not 0 <= start <= 180:
        raise ValueError(f'Implausible start angle: {start}')

    step = _read_f64(data, r + 176)
    if not 0.001 < step < 0.2:
        step = DEFAULT_STEP

    high_voltage = _read_f32(data, r + 96)
    wavelength = _read_f64(data, r + 240)
    if not 0.5 < wavelength < 3.0:
        wavelength = 1.5406

    data_start = len(data) - steps * 4
    if data_start < 0:
        raise ValueError('Declared step count exceeds file size.')

    first = _read_f32(data, data_start)
    if not MIN_PLAUSIBLE_INTENSITY < first < MAX_PLAUSIBLE_INTENSITY:
        limit = min(data_start + SYNC_SEARCH_WINDOW, len(data) - 4)
        for offset in range(data_start, limit):
            value = _read_f32(data, offset)
            if MIN_PLAUSIBLE_INTENSITY < value < MAX_PLAUSIBLE_INTENSITY:
                data_start = offset
                break

    intensities = [
        _read_f32(data, data_start + 4 * i) for i in range(steps)
    ]
    angles = [start + step * i for i in range(steps)]

    meta = {
        'filename': name,
        'num_points': steps,
        'start': start,
        'end': start + step * (steps - 1),
        'step': step,
        'wavelength': wavelength,
        'voltage': high_voltage,
        'date': _read_text(data, 16, 10),
        'time': _read_text(data, 26, 10),
        'sample_id': _read_text(data, 326, 60),
        'comment': _read_text(data, 386, 160),
        'data_offset': data_start,
    }
    return angles, intensities, meta


def parse_raw(filepath):
    """Parse a RAW file from disk. Mirrors the legacy parser signature."""
    with open(filepath, 'rb') as handle:
        data = handle.read()
    return parse_raw_bytes(data, os.path.splitext(os.path.basename(filepath))[0])


def relative_intensity(intensities):
    """Normalize counts to percent of the strongest peak."""
    peak = max(intensities) if intensities else 0.0
    if peak <= 0:
        return list(intensities)
    return [value / peak * 100.0 for value in intensities]


def synthesize_raw(steps=64, start=10.0, step=0.02, sample='SYNTHETIC', comment='unit-test fixture'):
    """Build a synthetic RAW V3/V4 file with a known Gaussian peak.

    Used by the test suite to verify the parser without requiring proprietary
    instrument files. This is what makes the contribution reproducible.
    """
    header = bytearray(RANGE_OFFSET + 248)
    header[16:26] = b'20261212  '
    header[26:36] = b'123456    '
    header[326:326 + len(sample)] = sample.encode('latin-1')
    header[386:386 + len(comment)] = comment.encode('latin-1')

    struct.pack_into('<I', header, RANGE_OFFSET, 248)
    struct.pack_into('<I', header, RANGE_OFFSET + 4, steps)
    struct.pack_into('<d', header, RANGE_OFFSET + 16, start)
    struct.pack_into('<f', header, RANGE_OFFSET + 96, 40.0)
    struct.pack_into('<d', header, RANGE_OFFSET + 176, step)
    struct.pack_into('<f', header, RANGE_OFFSET + 192, 0.1)
    struct.pack_into('<d', header, RANGE_OFFSET + 240, 1.5406)

    peak_center = start + step * steps * 0.5
    intensities = [
        500.0 + 15000.0 * math.exp(-((start + step * i - peak_center) / 2.0) ** 2)
        for i in range(steps)
    ]
    return bytes(header) + struct.pack('<' + 'f' * steps, *intensities)
