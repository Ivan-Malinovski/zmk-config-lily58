#!/usr/bin/env bash
set -euo pipefail
cd /work
zmk=edf5c0814fd3ea202e43aad2d68fd32e882a518c
zephyr=dacab4875df72109b96cc8977547a0dc04875bcd
if [ ! -d zmk ]; then
  git clone --depth 1 -b v0.3.0 https://github.com/zmkfirmware/zmk.git zmk
fi
cd zmk
test "$(git rev-parse HEAD)" = "$zmk"
if [ ! -d .west ]; then west init -l app; fi
if [ ! -f .west/ready ]; then
  sed -i "s/v3.5.0+zmk-fixes/$zephyr/" app/west.yml
  west update --narrow -o=--depth=1
  touch .west/ready
fi
test "$(git -C zephyr rev-parse HEAD)" = "$zephyr"
if git apply --check /work/config/battery.patch 2>/dev/null; then git apply /work/config/battery.patch; else git apply --reverse --check /work/config/battery.patch; fi
mkdir -p /work/dist
build() {
  local name=$1 board=$2
  shift 2
  west build -p always -o=-j6 -d "build-$name" -b "$board" app -- "$@"
  local dir="build-$name/zephyr"
  for flag in SETTINGS_NVS BT_SETTINGS FLASH_MAP; do grep -qx "CONFIG_$flag=y" "$dir/.config"; done
  cp "$dir/zmk.uf2" "/work/dist/$name.uf2"
}
peripheral=(-DCONFIG_ZMK_SPLIT_ROLE_CENTRAL=n -DCONFIG_ZMK_EXT_POWER=n -DCONFIG_ZMK_BATTERY_REPORTING=y)
build left-no-sd nice_nano_v2 -DEXTRA_DTC_OVERLAY_FILE=/work/config/left-pair.overlay \
  '-DCONFIG_BUILD_OUTPUT_UF2_FAMILY_ID="0x239a00b3"' -DSNIPPET=zmk-usb-logging \
  -DSHIELD=lily58_left -DCONFIG_EC11=y -DCONFIG_EC11_TRIGGER_GLOBAL_THREAD=y "${peripheral[@]}"
build right-s140 nice_nano_v2 -DSHIELD=lily58_right "${peripheral[@]}"
build dongle-mdk nrf52840_mdk_usb_dongle -DSNIPPET=studio-rpc-usb-uart \
  -DDTC_OVERLAY_FILE=/work/config/sofle58.overlay -DKEYMAP_FILE=/work/config/sofle58.keymap \
  -DEXTRA_CONF_FILE=/work/config/studio.conf
grep -qx CONFIG_ZMK_STUDIO_TRANSPORT_UART=y build-dongle-mdk/zephyr/.config
grep -qx CONFIG_ZMK_SPLIT_BLE_CENTRAL_PERIPHERALS=2 build-dongle-mdk/zephyr/.config
cd /work/dist
sha256sum left-no-sd.uf2 right-s140.uf2 dongle-mdk.uf2 >SHA256SUMS
