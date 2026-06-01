"""Read and write the ``Preamp:`` line in an Equalizer APO config file.

Equalizer APO watches its config file and applies changes live, so writing the
Preamp line is all that is needed to change the system-wide gain.
"""
import os
import re

DEFAULT_CONFIG_PATH = r"C:\Program Files\EqualizerAPO\config\config.txt"

_PREAMP_RE = re.compile(r"^\s*Preamp:\s*([+-]?\d+(?:\.\d+)?)\s*dB", re.IGNORECASE)


def default_config_path():
    """Return the standard Equalizer APO config path."""
    return DEFAULT_CONFIG_PATH


def is_apo_installed(path=None):
    """Return True if an Equalizer APO config file exists at ``path``."""
    return os.path.isfile(path or DEFAULT_CONFIG_PATH)


def read_gain_db(path=None):
    """Return the current Preamp gain in dB, or 0.0 if absent/unreadable."""
    path = path or DEFAULT_CONFIG_PATH
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                m = _PREAMP_RE.match(line)
                if m:
                    return float(m.group(1))
    except OSError:
        return 0.0
    return 0.0


def write_gain_db(path, db):
    """Rewrite only the Preamp line to ``db`` dB, preserving the rest of the file.

    Appends a Preamp line if none exists. May raise ``PermissionError`` when the
    config lives under Program Files and the app is not elevated.
    """
    new_line = "Preamp: {:.1f} dB".format(db)
    try:
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
    except OSError:
        lines = []

    replaced = False
    for i, line in enumerate(lines):
        if _PREAMP_RE.match(line):
            lines[i] = new_line
            replaced = True
            break
    if not replaced:
        lines.insert(0, new_line)

    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
