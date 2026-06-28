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

    raise RuntimeError("G502X RawHID device not found")


def main():
    device = open_device()
    print("Connected. Press G502 X buttons; Ctrl+C to stop.")
    last_buttons = None

    while True:
        device.write([0x00, 0x0A] + [0] * 62)
        response = bytes(device.read(64))

        if b"G502X_Status" in response:
            layout = response[16]
            report_len = response[17]
            buttons = response[18] | (response[19] << 8)
            changed = response[20] | (response[21] << 8)
            raw = " ".join(f"{b:02X}" for b in response[24:24 + min(report_len, 32)])

            if buttons != last_buttons or changed:
                print(
                    f"buttons=0x{buttons:04X} changed=0x{changed:04X} "
                    f"layout={layout} len={report_len} raw=[{raw}]"
                )
                last_buttons = buttons

        time.sleep(0.05)


if __name__ == "__main__":
    main()
