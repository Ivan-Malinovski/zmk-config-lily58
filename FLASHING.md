# Lily58 dongle kit 1.0.0 — flashing guide

**Already running this tested configuration? No reflash needed.** This is a recovery copy and a reference for matching hardware. The release version is for this configuration, not ZMK itself (ZMK v0.3.0).

1. Download the three `.uf2` files and `SHA256SUMS` from [the release](https://github.com/Ivan-Malinovski/zmk-config-lily58/releases/tag/v1.0.0). The GitHub source archives are not firmware. On Linux, run `sha256sum -c SHA256SUMS` with the four files together. Expect three OK results.
2. Use a USB **data** cable. Double-tap reset on one device at a time. Open the USB drive, save `INFO_UF2.TXT` and `CURRENT.UF2` privately if present, and check the table below. **Stop if the model, bootloader or application offset differs or is unknown.** These builds are not interchangeable, even with identical drive labels. Read the [hardware notes and recovery guide](https://github.com/Ivan-Malinovski/zmk-config-lily58/blob/v1.0.0/README.md) before flashing.

| Order | Drive and tested hardware | Copy this file only |
|---|---|---|
| 1. Receiver | MDK-DONGLE, Makerdiary nRF52840-Dongle-v1, UF2 0.2.13-42-g82464f9-dirty, verified app at 0x1000 | `dongle-mdk.uf2` |
| 2. Left | NICENANO, nRF52840-nicenano, UF2 0.10.0, **no SoftDevice**, app at 0x1000 | `left-no-sd.uf2` |
| 3. Right | NICENANO, nRF52840-nicenano-v2, UF2 0.5.0, **S140 6.1.1**, app at 0x26000 | `right-s140.uf2` |

3. Let each drive disappear and the device reboot before proceeding. Leave the receiver connected. The halves pair with it, not your OS. Previous bonds may need clearing; see the recovery guide. For a keymap-only update on this setup, flash only the receiver.
4. Test `asdf` and `jkl;` on battery. Wait a minute, unplug just the dongle, reconnect and test again.
5. Open [ZMK Studio](https://zmk.studio/) in Chrome or Chromium, choose USB → Lily58 Dongle. Hold the **second right thumb key from the left** (Enter/Symbols) for half a second, tap top-left Esc, then release. Save changes in Studio. Linux serial permissions and layer details are in the README.

The left build includes USB diagnostic logging. Do not share private logs. Battery reporting and external power control are disabled. The default keymap targets Danish host input.
