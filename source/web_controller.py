import json
import configparser
import getpass
import mimetypes
import socket
import threading
import webbrowser
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

from settings import ConfigValidationError
from runtime_paths import runtime_paths


HOST = '127.0.0.1'
PORT = 8765


class ControllerServer:
    def __init__(self, config_manager, state, logger, host=HOST, port=PORT):
        self.config_manager = config_manager
        self.state = state
        self.logger = logger
        self.host = host
        self.port = port
        self.runtime = None
        self.application = None
        self.flasher = None
        self.static_dir = find_static_dir()
        self.state.update(active_profile=self.config_manager.active_profile_name())
        handler = self._make_handler()
        self.httpd = ThreadingHTTPServer((host, port), handler)
        self.thread = threading.Thread(target=self.httpd.serve_forever, name='scaredx-web', daemon=True)

    def start(self, open_browser=True, initial_path=''):
        self.thread.start()
        self.logger.info('Controller available at http://%s:%s', self.host, self.port)
        if open_browser:
            threading.Timer(0.5, lambda: webbrowser.open(f'http://{self.host}:{self.port}{initial_path}')).start()

    def stop(self):
        self.httpd.shutdown()
        self.httpd.server_close()

    def attach_runtime(self, runtime):
        self.runtime = runtime

    def attach_application(self, application):
        self.application = application

    def attach_flasher(self, flasher):
        self.flasher = flasher

    def _make_handler(self):
        controller = self

        class Handler(SimpleHTTPRequestHandler):
            def log_message(self, fmt, *args):
                controller.logger.debug(fmt, *args)

            def do_OPTIONS(self):
                parsed = urlparse(self.path)
                if not parsed.path.startswith('/api/'):
                    return self.send_json({'error': 'Not found.'}, HTTPStatus.NOT_FOUND)
                if not self.origin_is_allowed():
                    return self.send_json({'error': 'Browser origin is not allowlisted.'}, HTTPStatus.FORBIDDEN)
                self.send_response(HTTPStatus.NO_CONTENT)
                self.write_cors_headers()
                self.send_header('Access-Control-Allow-Methods', 'GET, PATCH, POST, DELETE, OPTIONS')
                self.send_header('Access-Control-Allow-Headers', 'Content-Type')
                self.send_header('Access-Control-Max-Age', '600')
                self.end_headers()

            def do_GET(self):
                parsed = urlparse(self.path)
                if parsed.path == '/api/auth/status':
                    return self.send_json(controller.auth_status())
                if parsed.path == '/api/config':
                    return self.send_json(controller.config_manager.to_dict())
                if parsed.path == '/api/status':
                    status = controller.state.status()
                    status['hardware_controls'] = controller.runtime is not None
                    return self.send_json(status)
                if parsed.path == '/api/mobile/access':
                    return self.send_json(controller.mobile_access())
                if parsed.path == '/api/logs':
                    return self.send_json({'entries': controller.state.recent_logs()})
                if parsed.path == '/api/flasher/status':
                    return self.send_json(controller.flasher_status())
                if parsed.path == '/api/flasher/ports':
                    ports, error = controller.flasher_ports()
                    status = HTTPStatus.BAD_REQUEST if error else HTTPStatus.OK
                    return self.send_json({'ports': ports, 'error': error}, status)
                if parsed.path == '/api/profiles':
                    return self.send_json({'profiles': controller.config_manager.list_profiles()})
                if parsed.path.startswith('/api/profiles/') and parsed.path.endswith('/export'):
                    name = unquote(parsed.path.split('/')[3])
                    try:
                        text = controller.config_manager.export_profile_text(name)
                    except FileNotFoundError as exc:
                        return self.send_json({'error': str(exc)}, HTTPStatus.NOT_FOUND)
                    self.send_response(HTTPStatus.OK)
                    self.send_header('Content-Type', 'text/plain; charset=utf-8')
                    self.send_header('Content-Disposition', f'attachment; filename="{name}.ini"')
                    self.write_cors_headers()
                    self.end_headers()
                    self.wfile.write(text.encode('utf-8'))
                    return
                return self.send_static(parsed.path)

            def do_PATCH(self):
                if urlparse(self.path).path != '/api/config':
                    return self.send_json({'error': 'Not found.'}, HTTPStatus.NOT_FOUND)
                try:
                    payload = self.read_json()
                    config = controller.config_manager.patch(payload)
                    controller.state.mark_save()
                    controller.logger.info('Settings updated from dashboard.')
                    return self.send_json({'config': config})
                except (ConfigValidationError, json.JSONDecodeError) as exc:
                    controller.logger.warning('Rejected config update: %s', exc)
                    return self.send_json({'error': str(exc)}, HTTPStatus.BAD_REQUEST)

            def do_POST(self):
                parsed = urlparse(self.path)
                try:
                    if parsed.path == '/api/auth/login':
                        payload = self.read_json()
                        return self.auth_result(controller.login(
                            payload.get('mode', ''),
                            payload.get('username', ''),
                            payload.get('password', ''),
                        ))
                    if parsed.path == '/api/hardware/connect':
                        return self.hardware_result(controller.connect_hardware())
                    if parsed.path == '/api/hardware/disconnect':
                        return self.hardware_result(controller.disconnect_hardware())
                    if parsed.path == '/api/flasher/prepare':
                        return self.flasher_result(controller.prepare_flasher())
                    if parsed.path == '/api/flasher/download':
                        return self.flasher_result(controller.download_firmware())
                    if parsed.path == '/api/flasher/firmware':
                        payload = self.read_json()
                        return self.flasher_result(controller.select_firmware(payload.get('id', '')))
                    if parsed.path == '/api/flasher/flash':
                        return self.flasher_result(controller.flash_firmware())
                    if parsed.path == '/api/flasher/cancel':
                        return self.flasher_result(controller.cancel_flasher())
                    if parsed.path == '/api/profiles':
                        payload = self.read_json()
                        record = controller.config_manager.save_profile(payload.get('name', ''))
                        controller.logger.info('Profile saved: %s', record['name'])
                        return self.send_json({'profile': record}, HTTPStatus.CREATED)
                    if parsed.path == '/api/profiles/import':
                        payload = self.read_json()
                        record = controller.config_manager.import_profile_text(
                            payload.get('name', ''),
                            payload.get('content', ''),
                        )
                        controller.logger.info('Profile imported: %s', record['name'])
                        return self.send_json({'profile': record}, HTTPStatus.CREATED)
                    if parsed.path.startswith('/api/profiles/') and parsed.path.endswith('/load'):
                        name = unquote(parsed.path.split('/')[3])
                        config = controller.config_manager.load_profile(name)
                        controller.state.update(active_profile=controller.config_manager.active_profile_name())
                        controller.state.mark_reload()
                        controller.logger.info('Profile loaded: %s', name)
                        return self.send_json({'config': config})
                except (ConfigValidationError, ValueError, configparser.Error, json.JSONDecodeError) as exc:
                    return self.send_json({'error': str(exc)}, HTTPStatus.BAD_REQUEST)
                except FileNotFoundError as exc:
                    return self.send_json({'error': str(exc)}, HTTPStatus.NOT_FOUND)
                return self.send_json({'error': 'Not found.'}, HTTPStatus.NOT_FOUND)

            def hardware_result(self, result):
                status, code = result
                payload = {'status': status} if code < HTTPStatus.BAD_REQUEST else {'error': status}
                return self.send_json(payload, code)

            def auth_result(self, result):
                ok, message, status = result
                payload = {'status': status, 'message': message}
                if ok:
                    return self.send_json(payload)
                payload['error'] = message
                return self.send_json(payload, HTTPStatus.BAD_REQUEST)

            def flasher_result(self, result):
                payload, status = result
                return self.send_json(payload, status)

            def do_DELETE(self):
                parsed = urlparse(self.path)
                if parsed.path.startswith('/api/profiles/'):
                    name = unquote(parsed.path.split('/')[3])
                    try:
                        controller.config_manager.delete_profile(name)
                        controller.logger.info('Profile deleted: %s', name)
                        return self.send_json({'deleted': name})
                    except FileNotFoundError as exc:
                        return self.send_json({'error': str(exc)}, HTTPStatus.NOT_FOUND)
                return self.send_json({'error': 'Not found.'}, HTTPStatus.NOT_FOUND)

            def read_json(self):
                length = int(self.headers.get('Content-Length') or 0)
                if not length:
                    return {}
                try:
                    return json.loads(self.rfile.read(length).decode('utf-8'))
                except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                    raise ConfigValidationError('Request body must be valid JSON.') from exc

            def send_json(self, payload, status=HTTPStatus.OK):
                body = json.dumps(payload).encode('utf-8')
                self.send_response(status)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.send_header('Content-Length', str(len(body)))
                self.write_cors_headers()
                self.end_headers()
                self.wfile.write(body)

            def origin_is_allowed(self):
                origin = self.headers.get('Origin')
                return not origin or origin == controller.config_manager.allowed_browser_origin()

            def write_cors_headers(self):
                origin = self.headers.get('Origin')
                if origin and origin == controller.config_manager.allowed_browser_origin():
                    self.send_header('Access-Control-Allow-Origin', origin)
                    self.send_header('Vary', 'Origin')

            def send_static(self, path):
                path = '/' if path == '/' else path
                candidate = (controller.static_dir / path.lstrip('/')).resolve()
                if candidate.is_file() and controller.static_dir in candidate.parents:
                    return self.write_file(candidate)
                index = controller.static_dir / 'index.html'
                if index.exists():
                    return self.write_file(index)
                return self.send_json(
                    {
                        'error': 'Dashboard assets are not built yet.',
                        'hint': 'Run npm install && npm run build in webui.',
                    },
                    HTTPStatus.NOT_FOUND,
                )

            def write_file(self, path):
                content = path.read_bytes()
                self.send_response(HTTPStatus.OK)
                self.send_header('Content-Type', mimetypes.guess_type(path.name)[0] or 'application/octet-stream')
                self.send_header('Content-Length', str(len(content)))
                self.end_headers()
                self.wfile.write(content)

        return Handler

    def connect_hardware(self):
        if not self.runtime:
            return 'Runtime hardware controls are unavailable in preview mode.', HTTPStatus.CONFLICT
        if self.runtime.connect_hardware():
            self.logger.info('Hardware connect requested from dashboard.')
            return 'connected', HTTPStatus.OK
        return 'No matching HID device responded.', HTTPStatus.NOT_FOUND

    def disconnect_hardware(self):
        if not self.runtime:
            return 'Runtime hardware controls are unavailable in preview mode.', HTTPStatus.CONFLICT
        self.runtime.disconnect_hardware()
        self.logger.info('Hardware disconnect requested from dashboard.')
        return 'disconnected', HTTPStatus.OK

    def auth_status(self):
        if self.application:
            return self.application.auth_status()
        status = self.state.status()
        status['authenticated'] = status['auth'] == 'ready'
        return status

    def login(self, mode, username='', password=''):
        if not self.application:
            return False, 'Authentication controls are unavailable in preview mode.', self.auth_status()
        return self.application.login(mode, username, password)

    def mobile_access(self):
        ips = local_ipv4_addresses()
        pc_address = ips[0] if ips else '<PC_IP>'
        username = getpass.getuser() or '<USERNAME_PC>'
        return {
            'dashboard_port': self.port,
            'dashboard_bind': self.host,
            'dashboard_url': f'http://127.0.0.1:{self.port}',
            'ssh_port': 22,
            'username': username,
            'hostname': socket.gethostname(),
            'lan_ips': ips,
            'ssh_command': f'ssh -L {self.port}:127.0.0.1:{self.port} {username}@{pc_address}',
        }

    def flasher_status(self):
        if not self.flasher:
            return {'available': False, 'job': 'unavailable', 'logs': []}
        status = self.flasher.status()
        status['available'] = True
        return status

    def flasher_ports(self):
        if not self.flasher:
            return [], 'Flasher is unavailable in preview mode.'
        return self.flasher.ports()

    def prepare_flasher(self):
        return self._flasher_action(lambda: self.flasher.prepare())

    def download_firmware(self):
        return self._flasher_action(lambda: self.flasher.download())

    def select_firmware(self, firmware_id):
        return self._flasher_action(lambda: self.flasher.select_firmware(firmware_id))

    def flash_firmware(self):
        return self._flasher_action(lambda: self.flasher.flash())

    def cancel_flasher(self):
        return self._flasher_action(lambda: self.flasher.cancel())

    def _flasher_action(self, action):
        if not self.flasher:
            return {'error': 'Flasher is unavailable in preview mode.'}, HTTPStatus.CONFLICT
        try:
            return {'status': action()}, HTTPStatus.OK
        except ValueError as exc:
            return {'error': str(exc)}, HTTPStatus.BAD_REQUEST
        except RuntimeError as exc:
            return {'error': str(exc)}, HTTPStatus.CONFLICT


def find_static_dir():
    return runtime_paths().web_dist_dir.resolve()


def local_ipv4_addresses():
    addresses = []
    try:
        candidates = socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET, socket.SOCK_STREAM)
    except socket.gaierror:
        candidates = []
    for candidate in candidates:
        address = candidate[4][0]
        if address.startswith('127.') or address in addresses:
            continue
        addresses.append(address)
    return addresses
