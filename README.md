# Fugazi

Offline-first defensive Bluetooth intelligence and leak-analysis platform.

This repository currently focuses on the passive capture, decoding, analysis,
evidence, policy, and reporting layers for Ninebot-class devices while keeping
the architecture generic enough for future multi-device support.

## Bluetooth runtime support

The repo includes a portable installer for the current checkout:

```bash
sh install.sh
```

Use `--test` to install the dev dependencies and run the test suite after the
editable install:

```bash
sh install.sh --test
```

Bleak selects the platform backend automatically:

- Linux via BlueZ
- macOS via CoreBluetooth
- Windows via WinRT

For live capture on Linux or macOS, install the optional Bluetooth extras:

```bash
pip install ".[bluetooth]"
```

If you only need one platform, narrower extras are also available:

```bash
pip install ".[bluetooth-linux]"
pip install ".[bluetooth-macos]"
```

Bleak documents Linux support through BlueZ, macOS support through CoreBluetooth
and pyobjc, and Windows support through WinRT.

## Fugazi TUI

Install the TUI extra and launch the terminal interface:

```bash
pip install -e ".[tui]"
python -m fugazi.cli.tui
```

The TUI renders a header, target summary, metrics, findings, evidence, and
controls panels. It starts in an empty state when no session data is attached.
The legacy `python -m fugazi_tui` path remains available for compatibility.