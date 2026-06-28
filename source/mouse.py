import hid
import time
import struct
import threading
from settings import Settings

class Mouse:

    settings = Settings()

    def __init__(self, filter_length=None, state=None, logger=None):
        self.settings = Settings()
        self.state = state
        self.logger = logger
        self.device = None
        self.device_lock = threading.RLock()
        self.filter_length = self._get_filter_length(filter_length)
        self.smoothing_mode = self._get_smoothing_mode()
        self._reset_history()
        self.last_move_time = 0
        self.connect()

    def _reset_history(self):
        self.x_history = [0] * self.filter_length
        self.y_history = [0] * self.filter_length

    def _get_filter_length(self, filter_length):
        if filter_length is not None:
            return max(1, int(filter_length))

        try:
            if self.settings.config.has_option('MOUSE', 'SMOOTHING-FILTER-LENGTH'):
                return max(1, self.settings.get_int('MOUSE', 'SMOOTHING-FILTER-LENGTH'))
        except Exception:
            pass

        return 3

    def _get_smoothing_mode(self):
        try:
            if self.settings.config.has_option('MOUSE', 'SMOOTHING-MODE'):
                smoothing_mode = self.settings.get('MOUSE', 'SMOOTHING-MODE').lower()
                if smoothing_mode in {'off', 'v1', 'v2'}:
                    return smoothing_mode
        except Exception:
            pass

        return 'v2'

    def reload_smoothing_settings(self):
        previous = (self.filter_length, self.smoothing_mode)
        self.settings.reload()
        self.filter_length = self._get_filter_length(None)
        self.smoothing_mode = self._get_smoothing_mode()
        if previous != (self.filter_length, self.smoothing_mode):
            self._reset_history()
            self.last_move_time = 0
        if self.state and self.device:
            self.state.update(smoothing=self._smoothing_status())

    def _smoothing_status(self):
        return 'off' if self.smoothing_mode == 'off' else self.smoothing_mode

    def connect(self):
        with self.device_lock:
            if self.device:
                if self.state:
                    self.state.update(hid='connected', smoothing=self._smoothing_status())
                return True

            # Locate the vendor RawHID interface exposed by the configured device.
            for device_info in hid.enumerate():
                # Match the RawHID usage page and usage expected by the companion sketch.
                if device_info.get('usage_page') != 65472 or device_info.get('usage') != 3072:
                    continue
                try:
                    device = hid.device()
                    if 'path' in device_info:
                        device.open_path(device_info['path'])
                    else:
                        device.open(device_info['vendor_id'], device_info['product_id'])

                    device.set_nonblocking(1)
                    data = [0x00, 0x01] + [0] * 62
                    if device.write(data) > 0:
                        time.sleep(0.1)
                        response = device.read(64)
                        if response and b"Optical_Mouse" in bytes(response):
                            self.device = device
                            if self.state:
                                self.state.update(hid='connected', smoothing=self._smoothing_status(), last_error=None)
                            if self.logger:
                                self.logger.info('HID device connected.')
                            return True
                    device.close()
                except Exception:
                    continue

            if self.state:
                self.state.update(hid='disconnected', smoothing='idle', last_error='HID device connection failed.')
            if self.logger:
                self.logger.warning('HID device connection attempt failed.')
            return False

    def find_arduino(self):
        return self.connect()

    def disconnect(self):
        with self.device_lock:
            if self.device:
                self.device.close()
                self.device = None
            if self.state:
                self.state.update(hid='disconnected', smoothing='idle')
            if self.logger:
                self.logger.info('HID device disconnected.')

    def _send_move(self, x, y):
        with self.device_lock:
            if not self.device:
                return

            # Pack x, y as signed 16-bit integers
            x = max(-32768, min(32767, int(round(x))))
            y = max(-32768, min(32767, int(round(y))))
            x_bytes = struct.pack('<h', x)
            y_bytes = struct.pack('<h', y)

            # Format: [ReportID, Command, X_L, X_H, Y_L, Y_H]
            data = [0x00, 0x02, x_bytes[0], x_bytes[1], y_bytes[0], y_bytes[1]] + [0] * 58
            self.device.write(data)
        if self.state:
            self.state.mark_command(f'move({x}, {y})')

    def move(self, x, y):
        if self.smoothing_mode == 'off':
            self._send_move(x, y)
            return

        if self.smoothing_mode == 'v1':
            self.x_history.append(float(x))
            self.y_history.append(float(y))
            self.x_history.pop(0)
            self.y_history.pop(0)
            self._send_move(
                int(sum(self.x_history) / self.filter_length),
                int(sum(self.y_history) / self.filter_length),
            )
            return

        now = time.time()
        if now - self.last_move_time > 0.08:
            self._reset_history()
        self.last_move_time = now

        self.x_history.append(float(x))
        self.y_history.append(float(y))
        self.x_history.pop(0)
        self.y_history.pop(0)

        smooth_x = sum(self.x_history) / self.filter_length
        smooth_y = sum(self.y_history) / self.filter_length
        self._send_move(smooth_x, smooth_y)

    def flick(self, x, y):
        self._send_move(x, y)
        
    def click_down(self):
        with self.device_lock:
            if self.device:
                data = [0x00, 0x03] + [0] * 62
                self.device.write(data)
                if self.state:
                    self.state.mark_command('press(left)')

    def click_up(self):
        with self.device_lock:
            if self.device:
                data = [0x00, 0x04] + [0] * 62
                self.device.write(data)
                if self.state:
                    self.state.mark_command('release(left)')

    def click(self):
        self.click_down()
        time.sleep(0.01)
        self.click_up()
        
    def close(self):
        self.disconnect()

    def __del__(self):
        self.close()
