# صوت+ (Volume Boost) — Design

A small Windows system-tray app that boosts **system-wide** output volume above the
normal 100% cap by driving the **Preamp** of [Equalizer APO](https://sourceforge.net/projects/equalizerapo/).

## How it works
Equalizer APO is a system-wide audio processing object. It watches its config file
(`C:\Program Files\EqualizerAPO\config\config.txt`) and applies changes live. Our app
just rewrites the `Preamp:` line; the boost takes effect instantly with no latency.

## Components (one job each)
- `boost_logic.py` — pure functions. `percent_to_db(percent)` using `20*log10(p/100)`,
  `db_to_percent(db)`, and clamping to `[MIN_PERCENT=100, MAX_PERCENT=400]`.
- `apo_config.py` — locate/parse/rewrite the `Preamp:` line.
  - `default_config_path()`, `is_apo_installed(path)`
  - `read_gain_db(path)` → float (0.0 if no Preamp line)
  - `write_gain_db(path, db)` → rewrites only the Preamp line, preserves the rest
- `app.py` — `pystray` tray icon + `tkinter` slider window.

## Gain mapping
| Percent | dB     | Effect            |
|---------|--------|-------------------|
| 100%    | 0 dB   | normal            |
| 150%    | +3.5dB | louder            |
| 200%    | +6 dB  | ~double amplitude |
| 400%    | +12 dB | max (distortion)  |

## Tray UX
- **Left click** → open slider window (100–400%, live current %, on/off, red warning above 200%).
- **Right click menu** → presets 150/200/300%, Reset (0 dB), Open, Quit.
- Tray tooltip shows current percent.

## Edge cases
1. **APO not installed** → window shows install guidance + download link; slider disabled.
2. **No write permission** (Program Files needs elevation) → message: run as administrator.
3. **Restore on launch** → read current dB from `config.txt` (no extra state file).

## Safety note
Digital amplification above ~200% clips loud content (distortion). The app warns; the
only real mitigation is lowering the percentage.

## Testing
Unit tests for `boost_logic` (percent↔dB, clamping) and `apo_config`
(parse/rewrite Preamp line against a temp file). GUI/tray is built directly.

## Run
`python app.py` — needs `pystray` and `Pillow`. Optional `.exe` via PyInstaller later.
