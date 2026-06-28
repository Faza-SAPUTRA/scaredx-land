import time

import hid


def open_device():
    for device_info in hid.enumerate():
        if device_info.get("usage_page") != 65472 or device_info.get("usage") != 3072:
            continue

        device = hid.device()
        if "path" in device_info:
            device.open_path(device_info["path"])
        else:
            device.open(device_info["vendor_id"], device_info["product_id"])

        device.set_nonblocking(0)
        device.write([0x00, 0x01] + [0] * 62)
        response = bytes(device.read(64))
        if b"Optical_Mouse" in response:
            return device

        device.close()

    raise RuntimeError("UniversalRawHIDMouse RawHID device not found")


def main():
    device = open_device()
    print("Connected. Move/click the physical mouse; Ctrl+C to stop.")
    last_raw = None

    while True:
        device.write([0x00, 0x09] + [0] * 62)
        response = bytes(device.read(64))
        if b"Mouse_Report" in response:
            layout = response[16]
            report_len = response[17]
            raw_bytes = response[24:24 + min(report_len, 16)]
            raw = " ".join(f"{item:02X}" for item in raw_bytes)
            if raw != last_raw:
                print(f"layout={layout} len={report_len} raw=[{raw}]")
                last_raw = raw
        time.sleep(0.04)


if __name__ == "__main__":
    main()
