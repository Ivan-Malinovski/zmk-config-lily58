#!/usr/bin/env python3
"""Read the Lily58 receiver's USB feature report, without opening Studio."""
import fcntl
import sys
from pathlib import Path


def display(report):
    if len(report) != 6 or report[:2] != b'\x58\x01':
        raise ValueError('Unexpected Lily58 report version')
    levels = dict(zip(report[2::2], report[3::2]))
    for side, name in [(1, 'Left'), (2, 'Right')]:
        level = levels.get(side, 255)
        status = f'{level}%' if level <= 100 else 'waiting for battery reading'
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
        report = bytearray([0x58, 0, 0, 0, 0, 0])
        with open('/dev/' + entry.name, 'rb', buffering=0) as hid:
            n = fcntl.ioctl(hid, 0xc0064807, report)  # HIDIOCGFEATURE(6), Linux x86_64
        display(report[:n])
        return
    sys.exit('Battery-enabled Lily58 USB dongle not found.')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(f'lily58-battery: {error}')
