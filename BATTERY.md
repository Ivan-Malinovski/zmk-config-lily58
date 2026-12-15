# Lily58 battery command (Linux x86-64, systemd)

Use the matched **three** firmware images built from this branch, not the original v1.0.0 release. Check the [hardware table](README.md#check-the-hardware-first) before flashing. Battery reporting changes the Bluetooth services. After flashing, unplug the receiver for five seconds, reconnect, then press a key on each half. If a half stays silent, single-tap its reset and retry. Existing bonds normally survive.

## Install from the repository root

Requires Python 3 and systemd. Review the helper and units in `tools/` before installation. Run these commands as the intended desktop user, not in a root shell:

```sh
install -Dm755 lily58-battery "$HOME/.local/bin/lily58-battery"
sudo install -Dm644 tools/read-battery.py /usr/local/libexec/lily58-read-battery.py
sudo install -m644 tools/lily58-battery@.service /etc/systemd/system/
sed "s/@USER@/$(id -u)/" tools/lily58-battery.socket | sudo tee /etc/systemd/system/lily58-battery.socket >/dev/null
sudo systemctl daemon-reload
sudo systemctl enable --now lily58-battery.socket
"$HOME/.local/bin/lily58-battery"
```

With `~/.local/bin` on PATH, run `lily58-battery` or `watch -n 10 lily58-battery`. No KDE plugin, host Bluetooth pairing or Studio session required. Running the command does not force a new battery sample. The receiver reports cached estimates; charging can affect readings. After each receiver reboot press a key on both halves to assign sides. Missing data is not 0%.

The socket is restricted to the configured user. A short-lived privileged helper queries only HID feature report `0x58` and exits; do not grant the user blanket keyboard input access. The six bytes are report ID, version (1), then two (side, percent) pairs. Side 0 means unidentified, 1 left, 2 right. Level 255 means unavailable. The [patch](config/battery.patch) targets the pinned ZMK revision; the position mapping assumes the Lily58 matrix. Studio uses a separate serial interface.

## Uninstall the Linux helper

```sh
sudo systemctl disable --now lily58-battery.socket
sudo rm /etc/systemd/system/lily58-battery.socket /etc/systemd/system/lily58-battery@.service /usr/local/libexec/lily58-read-battery.py
sudo systemctl daemon-reload
rm "$HOME/.local/bin/lily58-battery"
```

## Experimental voltage branch (not yet flashed)

Firmware and helper built locally; hardware validation pending. Report v2 is ten bytes: `58 02` (hex), then two records of side, percent, and little-endian uint16 millivolts (zero means unavailable). Same sampled VDDH value as the percentage calculation. Split position notifications retain the first 16 bytes and add 0x58, side, and little-endian mV. Install the updated helper first (accepts v1 too), then update dongle, right and left. Test typing, reconnection, Studio and battery readings off USB before merging. Voltage alone is not a capacity measurement.
