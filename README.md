# Lily58 • two BLE halves, one USB receiver

A working ZMK setup for a Lily58 with **two different nice!nano bootloaders** and a **Makerdiary nRF52840 MDK USB Dongle**. Both halves are wireless peripherals. The dongle runs the keymap and ZMK Studio and presents a USB keyboard to the computer. Do **not** pair the halves with the computer.

Tested on the original hardware: typing with both halves, left-half reconnection after unplugging the receiver, and unlocking [ZMK Studio](https://zmk.studio/) over USB. This is a hardware-specific reference, not a generic nice!nano firmware pack.

[Build workflow](../../actions/workflows/build.yml) · [Download firmware](https://github.com/Ivan-Malinovski/zmk-config-lily58/releases/latest) · [Flashing guide](FLASHING.md) · [Troubleshooting](#troubleshooting)

## Check the hardware first

Double-tap reset on **one device at a time**. Read `INFO_UF2.TXT` on the USB drive. Save that file and `CURRENT.UF2` privately if available. A bootloader export is not necessarily a complete backup of settings. Never publish device dumps, Bluetooth keys or logs.

| Image | Tested hardware and bootloader | App start | Settings start |
|---|---|---|---|
| `left-no-sd.uf2` | `NICENANO`, ID `nRF52840-nicenano`, UF2 0.10.0, **SoftDevice not found** | `0x1000` | `0xe0000` |
| `right-s140.uf2` | `NICENANO`, ID `nRF52840-nicenano-v2`, UF2 0.5.0, **S140 6.1.1** | `0x26000` | `0xec000` |
| `dongle-mdk.uf2` | `MDK-DONGLE`, ID `nRF52840-Dongle-v1`, UF2 0.2.13-42-g82464f9-dirty, original app verified at `0x1000` | `0x1000` | `0xb0000` |

**Do not swap images.** Both halves build against `nice_nano_v2`, but the left uses a custom no-SoftDevice overlay and UF2 ID `0x239a00b3`; the right uses the stock target. The dongle's bootloader banner mentions S140, but its actual application starts at `0x1000`. Do not infer the application offset from the chip or banner alone. If your controllers or offsets differ, adapt the build before flashing. In particular two stock v2 halves need a stock left build, not this left UF2. Each settings partition is 32 KiB. Changing its address hides existing settings; it does not migrate or erase them.

## [Battery status in the terminal](BATTERY.md)

Run `lily58-battery` for independent left and right percentages. Use all three current builds; v1.0.0 predates this feature. [Linux installation and troubleshooting](BATTERY.md).

## Install and test

1. Download the matching release or build locally. Run `sha256sum -c SHA256SUMS` inside the extracted directory.
2. Double-tap the dongle, verify the drive, copy **only** `dongle-mdk.uf2` to it and let it reboot. Leave it plugged in.
3. For each half, double-tap reset, verify its ID, copy its matching image and wait for reboot. For previously bonded devices see recovery below. A peripheral does not type directly over USB.
4. Test `asdf` and `jkl;`, then disconnect the halves' USB cables and test on battery. Wait at least a minute for settings to settle. Unplug only the dongle for five seconds, reconnect, wait for both halves and test again. No host BLE pairing needed.

For keymap changes, normally **only the dongle needs updating**. Keep the settings partitions unchanged. Studio overrides can persist over a reflash; reset the keymap in Studio to see new compiled defaults if needed. Record any custom changes first.

## Sofle-inspired Danish keymap

Adapted from a Vial W-Sofle, not a one-to-one physical copy. Use Danish input on the host for the intended symbols. [All 58 bindings per layer](config/sofle58.keymap) use HID names, not printed Danish characters. The two inner keys are Mute and Enter. Thumb keys from left to right as seen while typing:

```text
Left:  Alt   GUI   Nav   Space      Right:  Backspace   Enter/Symbols   AltGr   ] (HID RBKT)
```

- **Base**: QWERTY. Tap the second right thumb key for Enter, hold for Symbols (200 ms layer-tap, not a full Vial tap dance).
- **Nav**: hold the left thumb key immediately left of Space. ASDF = left/down/up/right; H/J/K and U give another arrow cluster. Esc = Alt+F4, top row F1–F11, Å position F12, right inner thumbs Delete.
- **Volume**: hold Nav and tap T for louder or G for quieter with the left hand; N (down) and M (up) also work. The inner left key beside B toggles mute.
- **Left EC11 encoder**: volume on all three layers. The receiver uses 40 triggers per revolution (twice the stock 20). Upgrading from v1.0.0 requires the new left and dongle images from the same Actions build; the right image is unchanged.
- **Symbols**: Danish punctuation and AltGr combinations including brackets and braces; arrows on ASDF and H/J/K/U. Esc unlocks Studio.

## Studio over USB

In a Web Serial browser such as Chrome or Chromium, open [zmk.studio](https://zmk.studio/), choose USB and select **Lily58 Dongle**, not the left half's diagnostic port. Hold the **second right thumb key from the left** for half a second, tap the far top-left **Esc**, then release. Save changes in Studio. The browser does not edit this repository. Studio is locked by default; BLE Studio transport is disabled.

On Linux, if the serial port fails to open, close other clients and check `ls -l /dev/serial/by-id/`. Port numbers can change. For a permanent desktop rule use `udevadm info -q property -n /dev/ttyACM1` (substitute the actual dongle port), then install a rule like this in `/etc/udev/rules.d/70-lily58-studio.rules`:

```udev
SUBSYSTEM=="tty", KERNEL=="ttyACM*", ATTRS{idVendor}=="1d50", ATTRS{idProduct}=="615e", ATTRS{serial}=="YOUR_DONGLE_SERIAL", TAG+="uaccess"
```

Replace the serial with `ID_SERIAL_SHORT`. On a single-user machine without logind, use `OWNER="YOUR_USERNAME", MODE="0660"` instead of `TAG+="uaccess"`. Run `sudo udevadm control --reload-rules`, reconnect the dongle and refresh Studio. Do not grant global access to all serial ports.

## Build

Use Linux with Git and rootless Podman (or Docker). Clone this repo and run `./build.sh` or `ENGINE=docker ./build.sh`. The first run downloads the ARM toolchain and west dependencies. Outputs go to `dist/`; `zmk/` is a disposable build cache. Start from a clean clone when changing dependency pins. GitHub Actions runs the same script and uploads a ZIP artifact.

- [ZMK v0.3.0](https://github.com/zmkfirmware/zmk/releases/tag/v0.3.0), commit `edf5c0814fd3ea202e43aad2d68fd32e882a518c`, **not** rolling `main`. [Build script](firmware.sh) pins Zephyr and checks NVS, Bluetooth settings, Studio USB and two peripheral slots. The container is pinned by digest in [build.sh](build.sh).
- [Dongle overlay](config/sofle58.overlay) uses the upstream Lily58 matrix transform and physical layout with an empty mock scanner. [Dongle settings](config/studio.conf) enable USB, split BLE central, flash-backed settings and Studio. [Left overlay](config/left-pair.overlay) overrides partitions for this particular controller.
- Both halves report battery levels; external power control is disabled; no OLED or RGB setup is included. Left USB logging is enabled for troubleshooting and may expose key events: keep logs private. Remove `-DSNIPPET=zmk-usb-logging` from the left build if not needed. Optional ZMK features are not all enabled or editable in Studio.

## Troubleshooting

**One or both halves silent after a dongle update?** Leave the dongle plugged in. Single-tap reset on each affected half and wait a few seconds. This restored both connections on the tested hardware without clearing bonds. Double-tapping enters the bootloader instead.

**Both halves worked until the dongle rebooted:** check `zmk/build-dongle-mdk/zephyr/.config`. The failed setup had `CONFIG_SETTINGS_NONE=y`: bonds lived only in RAM. Reserving flash alone did not fix it. This build requires `CONFIG_FLASH`, `CONFIG_FLASH_MAP`, `CONFIG_NVS`, `CONFIG_SETTINGS_NVS` and `CONFIG_BT_SETTINGS`. Reverting the application cannot restore lost pairing keys. A single reset restarts the controller but does not erase bonds.

**Stale pairing:** reset only affected devices if possible. For a full rebuild of all bonds, reset the dongle and both halves. A settings reset erases saved pairings and Studio changes on the target. Use [ZMK settings reset](https://zmk.dev/docs/troubleshooting/connection-issues) with the **same board, application offset and storage partition** as the installed firmware. A generic reset UF2 will not target these custom partitions. To generate temporary reset-on-boot images, in a separate clean checkout add `-DCONFIG_ZMK_SETTINGS_RESET_ON_START=y` immediately after `app --` in the `west build` command in `firmware.sh`, then run `./build.sh`. Keep reset images separate. Flash only the matching reset build, let it boot, then double-tap again and **immediately reinstall normal firmware**. Never leave reset-on-boot enabled. Keep unrelated keyboards out of pairing mode.

**Wrong image or reset loop:** enter the UF2 bootloader again, check the board ID, and restore the last matching known-good application. Do not replace the bootloader or SoftDevice to make a mismatched image fit.

Based on [ZMK](https://github.com/zmkfirmware/zmk), including Pete Johanson's Lily58 matrix definition. See [MIT license](LICENSE). Upstream firmware dependencies retain their respective licenses.
