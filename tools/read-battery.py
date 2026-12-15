#!/usr/bin/env python3
"""Read the Lily58 receiver's USB feature report, without opening Studio."""
import fcntl
import sys
from pathlib import Path


def display(report):
    if len(report) == 6 and report[:2] == bytes([0x58, 1]):
        levels = {report[i]: (report[i+1], 0) for i in (2, 4)}
    elif len(report) == 10 and report[:2] == bytes([0x58, 2]):
        levels = {report[i]: (report[i+1], int.from_bytes(report[i+2:i+4], 'little'))
                  for i in (2, 6)}
    else:
        raise ValueError('Unexpected Lily58 report version')
    for side, name in [(1, 'Left'), (2, 'Right')]:
        level, mv = levels.get(side, (255, 0))
        status = f'{level}%' if level <= 100 else 'waiting for battery reading'
        if mv:
            status = f'{status:5} {mv/1000:.3f} V'
        if side not in levels:
            status = 'press a key on this half to identify it'
        print(f'{name:5}  {status}')


def main():
    for entry in Path('/sys/class/hidraw').glob('hidraw*'):
        device = entry / 'device'
        if 'HID_NAME=ZMK Project Lily58 Dongle' not in (device / 'uevent').read_text():
            continue
        if b'\x06\x58\xff\x09\x01\xa1\x01\x85\x58' not in (device / 'report_descriptor').read_bytes():
            continue
        size = 10 if bytes([0x95, 9, 0xb1, 2, 0xc0]) in (device / 'report_descriptor').read_bytes() else 6
        report = bytearray(size)
        report[0] = 0x58
        with open('/dev/' + entry.name, 'rb', buffering=0) as hid:
            n = fcntl.ioctl(hid, 0xc0004807 | (size << 16), report)  # HIDIOCGFEATURE(size), Linux x86_64
        display(report[:n])
        return
    sys.exit('Battery-enabled Lily58 USB dongle not found.')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(f'lily58-battery: {error}')
