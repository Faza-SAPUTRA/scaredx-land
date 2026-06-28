import threading
import time

from auth_service import AuthService
from arduino_flasher import ArduinoFlasherService
from controller_state import RuntimeState, configure_logging
from function import AllFunction
from settings import ConfigManager, Settings
from system_metrics import get_primary_display_size
from web_controller import ControllerServer
from runtime_paths import ensure_runtime_data


class RuntimeApplication:
    def __init__(self):
        self.paths = ensure_runtime_data()
        self.state = RuntimeState()
        self.logger = configure_logging(self.state, log_dir=self.paths.logs_dir)
        self.config_manager = ConfigManager(self.paths.settings_path, self.paths.profiles_dir)
        self.controller = ControllerServer(self.config_manager, self.state, self.logger)
        self.auth_service = AuthService(self.state, self.logger)
        self.flasher = ArduinoFlasherService(self.paths, self.state, self.logger, self.auth_service)
        self.runtime = None
        self.auth_expires_at = None
        self.stop_event = threading.Event()
        self.stopped_event = threading.Event()
        self.auth_lock = threading.Lock()
        self.stop_lock = threading.Lock()
        self.worker = None
        self.controller.attach_application(self)
        self.controller.attach_flasher(self.flasher)

    def run(self):
        self.state.update(runtime='auth_required', auth='idle', active_profile=self.config_manager.active_profile_name())
        self.logger.info('ScaredX local controller starting.')
        self.logger.info('Source: local bundled runtime, dashboard served at http://127.0.0.1:8765')
        self.controller.start(open_browser=True, initial_path='/login')
        self.logger.info('Dashboard-first startup completed.')
        try:
            while not self.stop_event.is_set():
                time.sleep(0.5)
        except KeyboardInterrupt:
            self.logger.info('Keyboard interrupt received.')
        finally:
            self.stop()

    def stop(self):
        with self.stop_lock:
            if self.stopped_event.is_set():
                return
            self.stop_event.set()
            if self.flasher:
                self.flasher.cancel()
            if self.runtime:
                self.runtime.close()
            self.controller.stop()
            if self.state.status()['runtime'] != 'error':
                self.state.update(runtime='stopped')
            self.stopped_event.set()
            self.logger.info('Application stopped.')

    def request_stop(self):
        self.stop_event.set()

    def auth_status(self):
        status = self.state.status()
        status['authenticated'] = status['auth'] == 'ready'
        return status

    def login(self, mode, username='', password=''):
        if not self.auth_lock.acquire(blocking=False):
            return False, 'Authentication is already pending.', self.auth_status()
        try:
            status = self.state.status()
            if status['auth'] == 'pending':
                return False, 'Authentication is already pending.', self.auth_status()
            if status['auth'] == 'ready':
                self._start_runtime_once()
                return True, 'Already authenticated.', self.auth_status()

            if mode == 'device':
                expires_at = self.auth_service.login_device()
            elif mode == 'user':
                expires_at = self.auth_service.login_user(username, password)
            else:
                return False, 'Unsupported authentication mode.', self.auth_status()

            if expires_at is None or self.stop_event.is_set():
                return False, self.state.status().get('auth_error') or 'Authentication failed.', self.auth_status()

            self.auth_expires_at = expires_at
            self._start_runtime_once()
            return True, 'Authentication completed.', self.auth_status()
        finally:
            self.auth_lock.release()

    def _start_runtime_once(self):
        if self.worker and self.worker.is_alive():
            return
        if self.runtime:
            return
        self.worker = threading.Thread(target=self._start_runtime, name='scaredx-runtime', daemon=True)
        self.worker.start()

    def _start_runtime(self):
        expires_at = self.auth_expires_at
        if expires_at is None or self.stop_event.is_set():
            return
        try:
            self.state.update(runtime='starting')
            settings = Settings()
            display_width, display_height = get_primary_display_size()
            x_fov = settings.get_int('Settings', 'X-FOV')
            y_fov = settings.get_int('Settings', 'Y-FOV')
            self.runtime = AllFunction(
                display_width // 2 - x_fov // 2,
                display_height // 2 - y_fov // 2,
                x_fov,
                y_fov,
                config_manager=self.config_manager,
                state=self.state,
                logger=self.logger,
                shutdown_callback=self.request_stop,
            )
            self.controller.attach_runtime(self.runtime)
            if self.state.status()['hid'] == 'connected':
                self.state.update(runtime='running')
            self.logger.info('Runtime attached to local controller.')
            self.runtime.listen(expires_at)
        except SystemExit:
            self.state.update(runtime='error', last_error='Runtime initialization stopped.')
            self.logger.exception('Runtime initialization stopped.')
        except Exception as exc:
            self.state.update(runtime='error', last_error=str(exc))
            self.logger.exception('Runtime worker failed: %s', exc)
        finally:
            if self.runtime:
                self.runtime.close()


def main():
    RuntimeApplication().run()


if __name__ == '__main__':
    main()
