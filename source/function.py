import sys
from datetime import datetime, timezone

import cv2
import numpy as np
import random
import threading
import time
import ctypes
from pathlib import Path

from capture import Capture
from mouse import Mouse
from runtime_paths import runtime_paths
from settings import Settings
from system_metrics import KeyEdgeTracker, get_primary_display_size, key_is_down, key_is_pressed


class AllFunction:
    settings = Settings()

    def __init__(
        self,
        x,
        y,
        xfov,
        yfov,
        config_manager=None,
        state=None,
        logger=None,
        shutdown_callback=None,
    ):
        # # Inisialisasi variabel
        # self.last_x_only_toggle_time = time.time()
        # self.x_only_random_interval = self.get_x_only_random_interval()
        # self.x_only_active = False
        # self.x_only_duration = 0  # Durasi x_only aktif
        # self.default_duration = 2  # Durasi kembali ke mode default
        # Inisialisasi waktu terakhir perubahan stat
        self.last_status_change_time = time.time()
        self.settings = Settings()
        self.config_manager = config_manager
        self.state = state
        self.logger = logger
        self.shutdown_callback = shutdown_callback
        self.mouse = Mouse(state=state, logger=logger)
        self.LOWER_COLOR, self.UPPER_COLOR = self.get_colors()
        self.toggled = False
        self.colorChanged = False
        self.aimToggled = False
        self.Triggertoggled = False
        self.key_edges = KeyEdgeTracker()
        self.last_config_check = 0.0
        self.last_config_revision = getattr(config_manager, 'revision', 0)
        self.stop_event = threading.Event()
        # self.target_location = 0.2

        self.configure()
        center_x = x + xfov // 2
        center_y = y + yfov // 2
        capture_width, capture_height = self.capture_size()
        self.grabber = Capture(center_x - capture_width // 2, center_y - capture_height // 2, capture_width, capture_height, logger=self.logger)
        if self.state:
            runtime_status = 'ready' if self.mouse.device else 'degraded'
            self.state.update(capture='active', runtime=runtime_status)

    def play_sound(self, sound_type):
        active = sound_type == 0x30 or sound_type is True
        sound_path = self.notification_sound_path(active)
        if sound_path:
            try:
                alias = f"scaredx_{'active' if active else 'inactive'}_{int(time.time() * 1000)}"
                winmm = ctypes.windll.winmm
                result = winmm.mciSendStringW(f'open "{sound_path}" alias {alias}', None, 0, None)
                if result != 0:
                    raise OSError(f'MCI open failed with code {result}')
                result = winmm.mciSendStringW(f'play {alias}', None, 0, None)
                if result != 0:
                    winmm.mciSendStringW(f'close {alias}', None, 0, None)
                    raise OSError(f'MCI play failed with code {result}')
                timer = threading.Timer(3.0, lambda: winmm.mciSendStringW(f'close {alias}', None, 0, None))
                timer.daemon = True
                timer.start()
                if self.logger:
                    self.logger.info('Notification sound played: %s.', sound_path)
                return
            except Exception as exc:
                if self.logger:
                    self.logger.warning('Custom notification sound failed: %s', exc)
        try:
            ctypes.windll.user32.MessageBeep(sound_type)
            if self.logger:
                self.logger.info('Notification fallback beep requested.')
        except Exception as exc:
            if self.logger:
                self.logger.warning('Notification fallback beep failed: %s', exc)

    def notification_sound_path(self, active):
        key = 'notification-active-sound' if active else 'notification-deactive-sound'
        configured = ''
        if self.settings.config.has_option('Settings', key):
            configured = self.settings.get('Settings', key).strip().strip('"')

        candidates = []
        if configured:
            configured_path = Path(configured)
            if configured_path.is_absolute():
                candidates.append(configured_path)
            else:
                paths = runtime_paths()
                candidates.extend([
                    paths.data_root / configured_path,
                    paths.bundle_root / configured_path,
                ])
        else:
            filename = 'Active.MP3' if active else 'Deactive.MP3'
            paths = runtime_paths()
            candidates.extend([
                paths.data_root / filename,
                paths.bundle_root / filename,
            ])

        for candidate in candidates:
            if candidate.exists():
                return str(candidate.resolve())
        return ''

    def configure(self):
        try:
            self.SENSITIVITY = self.settings.get_float(
                'Settings', 'VALORANT-SENSITIVITY')
            self.FLICKSPEED = 1.07437623 * (self.SENSITIVITY ** -0.9936827126)
            self.XFOV = self.settings.get_int('Settings', 'X-FOV')
            self.YFOV = self.settings.get_int('Settings', 'Y-FOV')
            self.FLICK_XFOV, self.FLICK_YFOV = self.get_silentbot_fov()

            if self.settings.get_boolean('AIMBOT', 'RANDOM-SPEED'):
                x_random_range = self.settings.get_float_list(
                    'AIMBOT', 'X-RANDOM')
                y_random_range = self.settings.get_float_list(
                    'AIMBOT', 'Y-RANDOM')
                self.xspeed = lambda: random.uniform(
                    x_random_range[0], x_random_range[1])
                self.yspeed = lambda: random.uniform(
                    y_random_range[0], y_random_range[1])

            else:
                self.xspeed = lambda: self.settings.get_float(
                    'AIMBOT', 'X-SPEED')
                self.yspeed = lambda: self.settings.get_float(
                    'AIMBOT', 'Y-SPEED')

            self.AIMBOT_KEY = self.settings.get_keybind('AIMBOT', 'KEY-BIND')
            self.x_only_random_keybind = self.settings.get_keybind('AIMBOT', 'x-only-key')
            self.TRIGGERBOT_KEY = self.settings.get_keybind('TRIGGERBOT', 'KEY-BIND')
            self.TOGGLE_AIM_KEY = self.settings.get_keybind('AIMBOT', 'TOGGLE-KEY')
            self.TOGGLE_TRIGGER_KEY = self.settings.get_keybind('TRIGGERBOT', 'TRIGGER-TOGGLE')
            self.SILENTBOT_KEY = self.settings.get_keybind('SILENTBOT', 'KEY-BIND')
            self.TOGGLE_KEY = self.settings.get_keybind('Settings', 'STATUS-TOGGLE')
            # self.x_only_random_enabled = self.settings.get_boolean('AIMBOT', 'x-only-random')
            self.show_console_keybind = self.settings.get_keybind('Settings', 'show-console')
            self.hide_console_keybind = self.settings.get_keybind('Settings', 'hide-console')
            self.CHANGE_COLOR_KEY = self.settings.get_keybind('Settings', 'CHANGE-COLOR-KEY')
            self.DESTROY_KEY = self.settings.get_keybind('Settings', 'DESTROY-KEY')
            if self.logger:
                self.logger.info(
                    'Runtime keybinds loaded: master=0x%02X aim=0x%02X aim-toggle=0x%02X trigger=0x%02X trigger-toggle=0x%02X.',
                    self.TOGGLE_KEY,
                    self.AIMBOT_KEY,
                    self.TOGGLE_AIM_KEY,
                    self.TRIGGERBOT_KEY,
                    self.TOGGLE_TRIGGER_KEY,
                )
            # self.TOGGLE_TRIGGER_KEY = int(self.settings.get(
            #     'TRIGGERBOT', 'TRIGGER-TOGGLE'), 16)
            # self.TOGGLE_XONLY_KEY = int(self.settings.get(
            #     'AIMBOT', 'X-ONLY-KEY'), 16)
            # self.TOGGLE_AIM_KEY = int(self.settings.get(
            #     'AIMBOT', 'TOGGLE-KEY'), 16)
            # self.CHANGE_COLOR_KEY = int(self.settings.get(
            #     'Settings', 'CHANGE-COLOR-KEY'), 16)
            # self.CHANGE_TARGET_KEY = int(self.settings.get(
            #     'Settings', 'CHANGE-TARGET-KEY'), 16)
            # self.show_console_keybind = int(
            #     self.settings.get('Settings', 'show-console'), 16)
            # self.hide_console_keybind = int(
            #     self.settings.get('Settings', 'hide-console'), 16)

            self.LOWER_COLOR, self.UPPER_COLOR = self.get_colors()
        except Exception as exc:
            if self.logger:
                self.logger.exception('Runtime configuration failed: %s', exc)
            if self.state:
                self.state.update(last_error='Runtime configuration failed.')
            sys.exit()

    def get_silentbot_fov(self):
        if (
            self.settings.config.has_option('SILENTBOT', 'X-FOV') and
            self.settings.config.has_option('SILENTBOT', 'Y-FOV')
        ):
            return (
                self.settings.get_int('SILENTBOT', 'X-FOV'),
                self.settings.get_int('SILENTBOT', 'Y-FOV'),
            )

        fallback = self.settings.get_int('SILENTBOT', 'FLICK-FOV')
        return fallback, fallback

    def capture_size(self):
        return max(self.XFOV, self.FLICK_XFOV), max(self.YFOV, self.FLICK_YFOV)

    def reload_runtime_settings(self):
        previous_size = (self.grabber.xfov, self.grabber.yfov)
        self.settings.reload()
        self.configure()
        self.mouse.reload_smoothing_settings()
        next_size = self.capture_size()
        if next_size != previous_size:
            monitor_width, monitor_height = get_primary_display_size()
            center_x, center_y = monitor_width // 2, monitor_height // 2
            self.grabber.close()
            self.grabber = Capture(center_x - next_size[0] // 2, center_y - next_size[1] // 2, next_size[0], next_size[1], logger=self.logger)
            if self.logger:
                self.logger.info('Capture region rebuilt for FOV %sx%s.', next_size[0], next_size[1])
        if self.state:
            self.state.mark_reload()
        if self.logger:
            self.logger.info('Runtime settings reloaded.')

    def reload_if_changed(self):
        if not self.config_manager:
            return
        now = time.time()
        if now - self.last_config_check < 0.25:
            return
        self.last_config_check = now
        if self.config_manager.has_changed() or self.config_manager.revision != self.last_config_revision:
            try:
                self.config_manager.reload()
                self.reload_runtime_settings()
                self.last_config_revision = self.config_manager.revision
            except Exception as exc:
                if self.state:
                    self.state.update(last_error=str(exc))
                if self.logger:
                    self.logger.exception('Config reload rejected: %s', exc)

    def find_hsv_target(self, action):
        hsv = cv2.cvtColor(self.grabber.get_screen(), cv2.COLOR_BGR2HSV)
        mask = cv2.inRange(hsv, self.LOWER_COLOR, self.UPPER_COLOR)
        kernel = np.ones((3, 3), np.uint8)
        dilated = cv2.dilate(mask, kernel, iterations=5)
        thresh = cv2.threshold(dilated, 60, 255, cv2.THRESH_BINARY)[1]
        contours, _ = cv2.findContours(
            thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)

        if not contours:
            return None

        screen_center = (self.grabber.xfov // 2, self.grabber.yfov // 2)
        min_distance = float('inf')
        closest_contour = None

        for contour in contours:
            x, y, w, h = cv2.boundingRect(contour)
            candidate_score = self.target_candidate_score(contour, screen_center)
            if candidate_score is None:
                continue
            target_x, target_y = self.contour_target_point(x, y, w, h)
            x_offset = target_x - screen_center[0]
            y_offset = target_y - screen_center[1]
            if action == "flick":
                if abs(x_offset) > self.FLICK_XFOV // 2 or abs(y_offset) > self.FLICK_YFOV // 2:
                    continue
            elif abs(x_offset) > self.XFOV // 2 or abs(y_offset) > self.YFOV // 2:
                continue

            if candidate_score < min_distance:
                min_distance = candidate_score
                closest_contour = contour

        if closest_contour is None:
            return None

        x, y, w, h = cv2.boundingRect(closest_contour)
        cX, cY = self.contour_target_point(x, y, w, h)
        cYcenter = cY - self.grabber.yfov // 2
        x_diff = cX - self.grabber.xfov // 2
        y_diff = cY - self.grabber.yfov // 2
        if self.settings.get_boolean('AIMBOT', 'X-ONLY'):
            y_diff = 0

        return {
            'x_diff': x_diff,
            'y_diff': y_diff,
            'cYcenter': cYcenter,
        }

    def target_is_locked(self, target):
        x_threshold = self.settings.get_int('TRIGGERBOT', 'X_THRESHOLD')
        y_threshold = self.settings.get_int('TRIGGERBOT', 'Y_THRESHOLD')
        return (
            abs(target['x_diff']) <= x_threshold and
            abs(target['cYcenter']) <= y_threshold
        )

    def flick_click_restore(self, target):
        sent_x = target['x_diff'] * self.FLICKSPEED
        sent_y = target['y_diff'] * self.FLICKSPEED
        self.mouse.flick(sent_x, sent_y)
        self.mouse.click()
        if not self.settings.get_boolean('SILENTBOT', 'ONLY-FLICK'):
            self.mouse.flick(-(sent_x), -(sent_y))
        return True

    def connect_hardware(self):
        connected = self.mouse.connect()
        if self.state:
            self.state.update(runtime='ready' if connected else 'degraded')
        return connected

    def disconnect_hardware(self):
        self.mouse.disconnect()
        if self.state:
            self.state.update(runtime='degraded')
        return True

    def stop(self):
        self.stop_event.set()

    def close(self):
        self.stop()
        self.mouse.close()
        self.grabber.close()
        if self.state:
            self.state.update(capture='stopped', runtime='stopped')

    def get_colors(self):
        color_profile = self.settings.get('Settings', 'PLAYER-COLOR')
        if color_profile == "PURPLE":
            lower_color = np.array([140, 120, 180])
            upper_color = np.array([160, 200, 255])
        elif color_profile == "YELLOW":
            lower_color = np.array([30, 125, 150])
            upper_color = np.array([30, 255, 255])
        elif color_profile == "RED":
            lower_color = np.array([30, 150, 220])
            upper_color = np.array([190, 190, 250])
        elif color_profile == "ANTIASTRA":
            lower_color = np.array([150, 70, 254])
            upper_color = np.array([162, 154, 255])
            # lower_color = np.array([140,111,160])
            # upper_color = np.array([148,154,194])
        elif color_profile == "YELLOW1":
            lower_color = np.array([30, 130, 254])
            upper_color = np.array([30, 230, 255])
        elif color_profile == "YELLOW2":
            lower_color = np.array([30, 131, 63])
            upper_color = np.array([78, 255, 255])
        elif color_profile == "PURPLEV2":
            lower_color = np.array([140, 49, 0])
            upper_color = np.array([179, 255, 255])
        elif color_profile == "CUSTOM":
            color_string_lower = self.settings.get('CC', 'lower')
            color_string_upper = self.settings.get('CC', 'upper')

            # Check if the format is incorrect
            if ',' not in color_string_lower or ',' not in color_string_upper:
                sys.exit()

            lower_color = np.array(
                [int(component) for component in color_string_lower.split(', ')])
            upper_color = np.array(
                [int(component) for component in color_string_upper.split(', ')])
        else:
            sys.exit()
        return lower_color, upper_color

    def contour_target_point(self, x, y, w, h):
        target_x = x + w // 2
        target_y = y + int(h * float(self.settings.get('Settings', 'TARGET-LOCATION')))
        return target_x, target_y

    def target_candidate_score(self, contour, screen_center):
        x, y, w, h = cv2.boundingRect(contour)
        if w == 0 or h == 0:
            return None

        area = cv2.contourArea(contour)
        aspect_ratio = w / float(h)
        if area < 8 or aspect_ratio < 0.12 or aspect_ratio > 2.40:
            return None

        center = (x + w // 2, y + h // 2)
        x_distance = abs(center[0] - screen_center[0])
        y_distance = abs(center[1] - screen_center[1])
        front_anchor = max(0, center[1] - screen_center[1])

        return (
            x_distance * 1.25
            + y_distance * 0.75
            - min(area, 1800) * 0.015
            - front_anchor * 0.20
        )

    def toggle_x_only_random(self):
        # Mengubah status x-only-random
        self.x_only_random_enabled = not self.x_only_random_enabled
        if self.settings.get_boolean('Settings', 'stream-proof'):
            # Mainkan suara notifikasi (opsional)
            self.play_sound(0x30 if self.x_only_random_enabled else 0x10)
        if self.logger:
            self.logger.info('X-only random mode %s.', 'enabled' if self.x_only_random_enabled else 'disabled')

    def get_x_only_random_interval(self):
        # Ambil nilai interval dari settings.ini
        interval_str = self.settings.get('AIMBOT', 'x-only-random-interval')
        min_interval, max_interval = map(int, interval_str.split('-'))
        return random.randint(min_interval, max_interval)

    def update_x_only_status(self):
        current_time = time.time()
        elapsed_time = current_time - self.last_status_change_time

        if self.x_only_active:
            # Jika x_only aktif, cek apakah sudah mencapai durasi aktif
            if elapsed_time >= self.x_only_duration:
                self.x_only_active = False
                self.last_status_change_time = current_time
                self.x_only_duration = self.default_duration  # Kembali ke durasi default
        else:
            # Jika x_only tidak aktif, cek apakah sudah mencapai durasi default
            if elapsed_time >= self.default_duration:
                self.x_only_active = True
                self.last_status_change_time = current_time
                # Atur durasi aktif berdasarkan interval dari settings.ini
                self.x_only_duration = self.get_x_only_random_interval()

    def aimToggle(self):
        self.aimToggled = not self.aimToggled
        if self.logger:
            self.logger.info('Aimbot toggle %s.', 'enabled' if self.aimToggled else 'disabled')
        if self.settings.get_boolean('Settings', 'STREAM-PROOF') and self.aimToggled:
            self.play_sound(0x30)  # Suara OK
        elif self.settings.get_boolean('Settings', 'STREAM-PROOF'):
            self.play_sound(0x10)  # Suara notif
        time.sleep(0.2)

    def toggle(self):
        self.toggled = not self.toggled
        if self.logger:
            self.logger.info('Master toggle %s.', 'enabled' if self.toggled else 'disabled')
        if self.settings.get_boolean('Settings', 'STREAM-PROOF') and self.toggled:
            self.play_sound(0x30)  # Suara OK
        elif self.settings.get_boolean('Settings', 'STREAM-PROOF'):
            self.play_sound(0x10)  # Suara notif
        time.sleep(0.2)

    def colorChanger(self):
        self.colorChanged = not self.colorChanged
        if self.colorChanged:
            self.LOWER_COLOR = np.array([30, 125, 150])
            self.UPPER_COLOR = np.array([30, 255, 255])
        else:
            self.LOWER_COLOR = np.array([140, 120, 180])
            self.UPPER_COLOR = np.array([160, 200, 255])
        self.play_sound(0x30) if self.colorChanged else self.play_sound(0x10)
        time.sleep(0.2)

    def triggerToggle(self):
        self.Triggertoggled = not self.Triggertoggled
        if self.logger:
            self.logger.info('Trigger toggle %s.', 'enabled' if self.Triggertoggled else 'disabled')
        if self.settings.get_boolean('Settings', 'STREAM-PROOF') and self.Triggertoggled:
            self.play_sound(0x30)  # Suara OK
        elif self.settings.get_boolean('Settings', 'STREAM-PROOF'):
            self.play_sound(0x10)  # Suara notif
        time.sleep(0.2)

    def hide_console(self):
        console_window = ctypes.windll.kernel32.GetConsoleWindow()
        ctypes.windll.user32.ShowWindow(console_window, 0)

    def show_console(self):
        console_window = ctypes.windll.kernel32.GetConsoleWindow()
        ctypes.windll.user32.ShowWindow(console_window, 1)

    def listen(self, expired_timestamp):
        key_pressed = False
        status = 'Disabled'
        
        last_expiry_check = time.time()
        try:
            if expired_timestamp > 253402300000:
                expired_timestamp /= 1000
            expired_datetime = datetime.fromtimestamp(expired_timestamp, timezone.utc)
        except Exception:
            # Jika timestamp dari server rusak/terlalu besar, beri fallback tahun 2099
            expired_datetime = datetime(2099, 1, 1, tzinfo=timezone.utc)

        
        while not self.stop_event.is_set():
            self.reload_if_changed()
            current_time_epoch = time.time()
            if current_time_epoch - last_expiry_check > 60:
                current_time = datetime.now(timezone.utc)
                if current_time > expired_datetime:
                    if self.logger:
                        self.logger.error('Runtime authorization expired.')
                    if self.state:
                        self.state.update(runtime='expired', last_error='Runtime authorization expired.')
                    break
                last_expiry_check = current_time_epoch

            if key_is_down(self.DESTROY_KEY):
                if self.logger:
                    self.logger.info('Application shutdown key received.')
                if self.shutdown_callback:
                    self.shutdown_callback()
                break

            if key_is_down(self.AIMBOT_KEY) and self.toggled and self.settings.get_boolean('AIMBOT', 'ENABLED'):
                self.process("move")

            if self.toggled and self.settings.get_boolean('AIMBOT', 'TOGGLE-MODE') and self.aimToggled and self.settings.get_boolean('AIMBOT', 'ENABLED'):
                self.process("move")
                if self.Triggertoggled and self.settings.get_boolean('TRIGGERBOT', 'TOGGLE-MODE') and self.toggled and self.settings.get_boolean('TRIGGERBOT', 'ENABLED'):
                    self.process("click")

            if self.Triggertoggled and self.settings.get_boolean('TRIGGERBOT', 'TOGGLE-MODE') and self.toggled and self.settings.get_boolean('TRIGGERBOT', 'ENABLED'):
                    self.process("click")

            # elif self.Aimtoggled and self.settings.get_boolean('AIMBOT', 'TOGGLE-MODE') and self.toggled and self.settings.get_boolean('AIMBOT', 'ENABLED'):
            #     self.process("move")
            #     if self.Triggertoggled and self.settings.get_boolean('TRIGGERBOT', 'TOGGLE-MODE') and self.toggled and self.settings.get_boolean('TRIGGERBOT', 'ENABLED'):
            #         self.process("click")

            if key_is_pressed(self.CHANGE_COLOR_KEY) and not key_pressed:
                key_pressed = True
                self.colorChanger()
            elif not key_is_pressed(self.CHANGE_COLOR_KEY):
                key_pressed = False

            # CHANGE IT BACK !!!!!

            if key_is_down(self.TRIGGERBOT_KEY) and self.toggled and self.settings.get_boolean('TRIGGERBOT', 'ENABLED'):
                self.process("click")

            if key_is_down(self.SILENTBOT_KEY) and self.toggled and self.settings.get_boolean('SILENTBOT', 'ENABLED'):
                if not key_pressed:
                    self.process("flick")
                key_pressed = True
            else:
                key_pressed = False

            if self.key_edges.pressed(self.TOGGLE_KEY) or self.key_edges.pressed(0xC0):
                self.toggle()
                status = 'Enabled \b' if self.toggled else 'Disabled'
            if self.key_edges.pressed(self.TOGGLE_TRIGGER_KEY) and self.settings.get_boolean('TRIGGERBOT', 'TOGGLE-MODE'):
                self.triggerToggle()
            if self.key_edges.pressed(self.TOGGLE_AIM_KEY) and self.settings.get_boolean('AIMBOT', 'TOGGLE-MODE'):
                self.aimToggle()
            # Tambahkan kondisi untuk keybind hide console
            if key_is_down(self.hide_console_keybind):
                self.hide_console()

            # Tambahkan kondisi untuk keybind show console
            if key_is_down(self.show_console_keybind):
                self.show_console()
            time.sleep(0.001)
        self.close()

    
    def process(self, action):
        target = self.find_hsv_target(action)
        if target:
            x_diff = target['x_diff']
            y_diff = target['y_diff']
            cYcenter = target['cYcenter']
            # if self.settings.get_boolean('AIMBOT', 'X-ONLY-RANDOM') and self.x_only_active:
            #         y_diff = 0
            # if action == "move":
            #     self.mouse.move(self.xspeed() * x_diff, self.yspeed() * y_diff)
            if action == "move":
                    target_x = self.xspeed() * x_diff
                    target_y = self.yspeed() * y_diff
                    # Terapkan RCS hanya untuk aksi "move"
                    if self.settings.get_boolean('RCS', 'ENABLED') and key_is_down(0x01):
                        time.sleep(0.001)  # Penundaan kecil seperti pada kode referensi
                        target_y += 2      # Offset untuk mengimbangi recoil
                    self.mouse.move(target_x, target_y)


            #CHANGE IT BACK

            elif action == "click":
                x_threshold = self.settings.get_int(
                    'TRIGGERBOT', 'X_THRESHOLD')
                y_threshold = self.settings.get_int(
                    'TRIGGERBOT', 'Y_THRESHOLD')
                if abs(x_diff) <= x_threshold and abs(cYcenter) <= y_threshold:
                    time.sleep(self.settings.get_float(
                        'TRIGGERBOT', 'DELAY-BEFORE-SHOOT'))
                    self.mouse.click()
                    time.sleep(self.settings.get_float(
                        'TRIGGERBOT', 'DELAY-AFTER-SHOOT'))

            elif action == "flick":
                self.flick_click_restore(target)


           

        
