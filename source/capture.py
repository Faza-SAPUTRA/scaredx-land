import time

import numpy as np
from mss import mss


class Capture:
    def __init__(self, x, y, xfov, yfov, logger=None):
        self.mss = None
        self.monitor = {'top': y, 'left': x, 'width': xfov, 'height': yfov}
        self.xfov = xfov
        self.yfov = yfov
        self.logger = logger
        self.last_frame = None
        self.last_error_log = 0.0
        try:
            self._open()
        except Exception as exc:
            self._log_capture_error(exc, None, failed=True)

    def _open(self):
        self.close()
        self.mss = mss()

    def get_screen(self):
        time.sleep(0.001)
        last_error = None
        for attempt in range(3):
            try:
                if self.mss is None:
                    self._open()
                screenshot = self.mss.grab(self.monitor)
                frame = np.array(screenshot)
                self.last_frame = frame
                return frame
            except Exception as exc:
                last_error = exc
                self._log_capture_error(exc, attempt)
                time.sleep(0.02 * (attempt + 1))
                try:
                    self._open()
                except Exception as reopen_exc:
                    last_error = reopen_exc

        self._log_capture_error(last_error, None, failed=True)
        if self.last_frame is not None:
            return self.last_frame.copy()
        return np.zeros((self.yfov, self.xfov, 4), dtype=np.uint8)

    def _log_capture_error(self, exc, attempt, failed=False):
        if not self.logger:
            return
        now = time.time()
        if not failed and now - self.last_error_log < 5:
            return
        self.last_error_log = now
        if failed:
            self.logger.error('Screen capture failed after retries; keeping runtime alive with a placeholder frame: %s', exc)
        else:
            self.logger.warning('Screen capture failed; rebuilding capture handle and retrying (%s/3): %s', attempt + 1, exc)

    def close(self):
        if getattr(self, 'mss', None):
            try:
                self.mss.close()
            except Exception:
                pass
            self.mss = None

    def __del__(self):
        self.close()
