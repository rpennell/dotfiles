"""Package Toucan application UF2s for the Adafruit legacy BLE DFU bootloader."""
import argparse
from pathlib import Path
import struct
import subprocess
import tempfile


def application(uf2):
    """Only accept contiguous XIAO nRF52840 application blocks, never settings or boot code."""
    image = bytearray()
    data = uf2.read_bytes()
    if not data or len(data) % 512:
        raise ValueError(f"Truncated UF2: {uf2}")
    for index in range(len(data) // 512):
        block = data[index * 512:(index + 1) * 512]
        header = struct.unpack_from("<8I", block)
        expected = (0x0A324655, 0x9E5D5157, 0x2000, 0x27000 + len(image),
                    256, index, len(data) // 512, 0xADA52840)
        if header != expected or struct.unpack_from("<I", block, 508)[0] != 0x0AB16F30:
            raise ValueError(f"Unexpected application block {index}: {uf2}")
        image.extend(block[32:288])
    if 0x27000 + len(image) > 0xEC000:
        raise ValueError("Application overlaps settings")
    return image


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("firmware", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        for half in ("left", "right"):
            uf2, = args.firmware.glob(f"toucan_{half} *.uf2")
            binary = Path(tmp) / f"toucan-{half}.bin"
            binary.write_bytes(application(uf2))
            subprocess.run(["adafruit-nrfutil", "dfu", "genpkg", "--dev-type", "0x0052",
                            "--sd-req", "0x0100,0x0123", "--application", str(binary),
                            str(args.output / f"toucan-{half}-ble.zip")], check=True)


if __name__ == "__main__":
    main()
