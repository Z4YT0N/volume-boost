"""Pure conversion logic between user-facing percent and Equalizer APO dB gain.

100% == 0 dB (no change). Amplitude scales linearly with percent, so the
matching gain in decibels is ``20 * log10(percent / 100)``.
"""
import math

MIN_PERCENT = 100
MAX_PERCENT = 400


def clamp_percent(percent):
    """Clamp a percent value into the allowed [MIN_PERCENT, MAX_PERCENT] range."""
    return max(MIN_PERCENT, min(MAX_PERCENT, percent))


def percent_to_db(percent):
    """Convert a volume percent (100 = normal) to a dB gain for Equalizer APO."""
    return 20.0 * math.log10(percent / 100.0)


def db_to_percent(db):
    """Convert a dB gain back to a volume percent (inverse of percent_to_db)."""
    return 100.0 * (10.0 ** (db / 20.0))
