import hashlib
import json
import os
import shutil
import subprocess
import threading
import time
import urllib.parse
import urllib.request
import zipfile
from collections import deque
from datetime import datetime, timezone
from http import HTTPStatus
from pathlib import Path


CLI_URL = 'https://downloads.arduino.cc/arduino-cli/arduino-cli_latest_Windows_64bit.zip'
DEFAULT_FQBN = 'arduino:avr:leonardo'
FIRMWARE_OPTIONS = [
    {
        'id': 'first-sketch',
        'label': 'First Sketch',
        'source': 'local_sketch',
        'path': '1Arduino',
        'version': 'local',
        'fqbn': DEFAULT_FQBN,
    },
    {
        'id': 'second-sketch',
        'label': 'Second Sketch',
        'source': 'local_sketch',
        'path': 'UniversalRawHIDMouse',
        'version': 'local',
        'fqbn': DEFAULT_FQBN,
    },
    {
        'id': 'g502x-sketch',
        'label': 'G502 X RawHID Mouse',
        'source': 'local_sketch',
        'path': 'G502XRawHIDMouse',
        'version': 'local',
        'fqbn': DEFAULT_FQBN,
    },
]


class ArduinoFlasherService:
    def __init__(self, paths, state, logger, auth_service):
        self.paths = paths
        self.state = state
        self.logger = logger
        self.auth_service = auth_service
        self.lock = threading.RLock()
        self.logs = deque(maxlen=200)
        self.cancel_event = threading.Event()
        self.worker = None
        self.job = 'idle'
        self.error = None
        self.firmware = None
        self.selected_firmware_id = FIRMWARE_OPTIONS[0]['id']
        self.last_port = None
        self.last_updated = iso_now()

    def status(self):
        selected = self._selected_firmware()
        with self.lock:
            return {
                'job': self.job,
                'error': self.error,
                'cli_ready': bool(self._cli_path()),
                'firmware_ready': bool(self._firmware_path()),
                'firmware': self.firmware,
                'firmware_options': FIRMWARE_OPTIONS,
                'selected_firmware': selected,
                'fqbn': selected.get('fqbn') or self._manifest().get('fqbn') or DEFAULT_FQBN,
                'last_port': self.last_port,
                'logs': list(self.logs),
                'last_updated': self.last_updated,
                'authenticated': self.state.status().get('auth') == 'ready',
            }

    def ports(self):
        cli = self._cli_path()
        if not cli:
            return [], 'arduino-cli is not installed yet.'
        try:
            return sorted(self._list_ports(cli)), None
        except FlasherError as exc:
            return [], str(exc)

    def prepare(self):
        return self._start_job('preparing', self._prepare_job)

    def download(self):
        return self._start_job('downloading', self._download_job)

    def flash(self):
        return self._start_job('flashing', self._flash_job)

    def select_firmware(self, firmware_id):
        firmware_id = str(firmware_id or '').strip()
        selected = self._firmware_by_id(firmware_id)
        if not selected:
            raise ValueError('Unknown firmware selection.')
        with self.lock:
            if self.worker and self.worker.is_alive():
                raise FlasherBusyError('A flasher job is already running.')
            if self.selected_firmware_id != selected['id']:
                self.selected_firmware_id = selected['id']
                self.firmware = None
                self.error = None
                self.last_updated = iso_now()
                self._log(f'Firmware target selected: {selected["label"]}.')
            return self.status()

    def cancel(self):
        self.cancel_event.set()
        self._log('Cancel requested.')
        return self.status()

    def _start_job(self, job, target):
        with self.lock:
            if self.worker and self.worker.is_alive():
                raise FlasherBusyError('A flasher job is already running.')
            self.cancel_event.clear()
            self.job = job
            self.error = None
            self.last_updated = iso_now()
            self.worker = threading.Thread(target=self._run_job, args=(target,), name=f'arduino-{job}', daemon=True)
            self.worker.start()
            return self.status()

    def _run_job(self, target):
        try:
            target()
            if self.cancel_event.is_set():
                self._set_job('cancelled')
            else:
                self._set_job('ready')
        except FlasherError as exc:
            self._fail(str(exc))
        except Exception as exc:
            self.logger.exception('Arduino flasher job failed: %s', exc)
            self._fail(str(exc) or exc.__class__.__name__)

    def _prepare_job(self):
        cli = self._ensure_cli()
        self._log('arduino-cli is ready.')
        if self._avr_core_installed(cli):
            self._log('Arduino AVR core is already installed; skipping core install to preserve local core files.')
            return
        raise FlasherError(
            'Arduino AVR core is not installed. Automatic core install is disabled so local boards.txt and '
            'USBCore.cpp are never overwritten by the flasher.'
        )

    def _avr_core_installed(self, cli):
        try:
            result = self._run([str(cli), 'core', 'list', '--format', 'json'], 'Checking Arduino cores', quiet=True)
            data = json.loads(result)
        except (FlasherError, json.JSONDecodeError):
            return False
        cores = data if isinstance(data, list) else data.get('platforms', [])
        for core in cores if isinstance(cores, list) else []:
            if core.get('id') == 'arduino:avr' or core.get('ID') == 'arduino:avr':
                return True
        return False

    def _download_job(self):
        selected = self._selected_firmware()
        if selected.get('source') == 'local_sketch':
            self._build_local_sketch(selected)
            return

        if self.state.status().get('auth') != 'ready':
            raise FlasherError('Authentication is required before downloading firmware.')
        manifest = self._manifest()
        if str(manifest.get('source') or '').lower() != 'google_drive':
            raise FlasherError('Firmware manifest source must be "google_drive".')
        drive_file_id = str(manifest.get('drive_file_id') or '').strip()
        if not drive_file_id:
            raise FlasherError('Google Drive file ID is not configured in firmware_manifest.json.')
        expected_sha = normalize_sha256(manifest.get('sha256'))
        if not expected_sha:
            raise FlasherError('Firmware SHA-256 is required in firmware_manifest.json.')

        self.auth_service.firmware_claim()
        filename = safe_filename(manifest.get('filename') or 'scaredx-firmware.hex')
        self._log('Downloading firmware from Google Drive.')
        firmware_bytes = self._download_google_drive_file(drive_file_id)
        actual_sha = hashlib.sha256(firmware_bytes).hexdigest()
        if actual_sha.lower() != expected_sha:
            self._delete_firmware(filename)
            raise FlasherError('Firmware checksum verification failed.')

        self.paths.firmware_dir.mkdir(parents=True, exist_ok=True)
        firmware_path = self.paths.firmware_dir / filename
        firmware_path.write_bytes(firmware_bytes)
        self.firmware = {
            'filename': filename,
            'version': manifest.get('version') or 'unknown',
            'sha256': actual_sha,
            'downloaded_at': iso_now(),
        }
        self._log(f'Firmware ready: {filename} ({self.firmware["version"]}).')

    def _flash_job(self):
        core_snapshot = arduino_core_file_snapshot()
        firmware_path = self._firmware_path()
        if not firmware_path:
            raise FlasherError('Prepare firmware before flashing.')
        cli = self._cli_path()
        if not cli:
            raise FlasherError('Prepare arduino-cli before flashing.')

        selected = self._selected_firmware()
        manifest = self._manifest()
        fqbn = selected.get('fqbn') or manifest.get('fqbn') or DEFAULT_FQBN
        timeout = int(manifest.get('timeout_seconds') or 45)
        settle_ms = max(0, int(manifest.get('bootloader_settle_ms') or 900))
        retry_delay_ms = max(0, int(manifest.get('upload_retry_delay_ms') or 350))
        max_attempts_per_port = max(1, int(manifest.get('upload_attempts_per_port') or 3))
        before = self._list_ports(cli)
        candidates = preferred_ports(before)
        if candidates:
            self._log(f'Existing upload port found: {", ".join(candidates)}.')
            if self._try_upload_candidates(cli, fqbn, firmware_path, candidates):
                self._verify_core_files_unchanged(core_snapshot)
                return

        self._log('No working normal COM upload port found.')
        self._log('Press the board reset button twice quickly now.')
        self._log(
            f'Waiting up to {timeout}s for a bootloader COM port '
            f'(settle {settle_ms}ms, up to {max_attempts_per_port} attempts/port).'
        )
        failures = []
        if self._wait_and_upload(
            cli,
            fqbn,
            firmware_path,
            before,
            timeout,
            failures,
            settle_ms=settle_ms,
            retry_delay_ms=retry_delay_ms,
            max_attempts_per_port=max_attempts_per_port,
        ):
            self._verify_core_files_unchanged(core_snapshot)
            return
        detail = f' Last upload error: {failures[-1]}' if failures else ''
        raise FlasherError(f'Bootloader COM upload did not complete. Retry and double-press reset when prompted.{detail}')

    def _verify_core_files_unchanged(self, before):
        after = arduino_core_file_snapshot()
        if before and after and before != after:
            raise FlasherError('Firmware upload completed, but Arduino core files changed during flashing.')
        if before:
            self._log('Arduino core files were not changed during flashing.')

    def _ensure_cli(self):
        cli = self._cli_path()
        if cli:
            return cli
        self.paths.tools_dir.mkdir(parents=True, exist_ok=True)
        zip_path = self.paths.tools_dir / 'arduino-cli.zip'
        self._log('Downloading arduino-cli.')
        urllib.request.urlretrieve(CLI_URL, zip_path)
        self._log('Extracting arduino-cli.')
        with zipfile.ZipFile(zip_path, 'r') as archive:
            archive.extractall(self.paths.tools_dir)
        zip_path.unlink(missing_ok=True)
        cli = self._cli_path()
        if not cli:
            raise FlasherError('arduino-cli was downloaded but not found after extraction.')
        return cli

    def _cli_path(self):
        candidates = [
            self.paths.tools_dir / 'arduino-cli.exe',
            self.paths.tools_dir / 'arduino-cli',
            shutil.which('arduino-cli'),
        ]
        for candidate in candidates:
            if candidate and Path(candidate).exists():
                return Path(candidate)
        return None

    def _firmware_path(self):
        if self.firmware:
            candidate = self.paths.firmware_dir / self.firmware['filename']
            if candidate.exists():
                return candidate
        selected = self._selected_firmware()
        if selected.get('source') == 'local_sketch':
            output_dir = self.paths.firmware_dir / selected['id']
            files = sorted(
                output_dir.glob('*.hex'),
                key=lambda item: ('.with_bootloader.' in item.name, item.name.lower()),
            )
            if files:
                return files[0]
            return None
        files = sorted(self.paths.firmware_dir.glob('*.hex'), key=lambda item: item.stat().st_mtime, reverse=True)
        if files:
            return files[0]
        return None

    def _selected_firmware(self):
        return self._firmware_by_id(self.selected_firmware_id) or FIRMWARE_OPTIONS[0]

    def _firmware_by_id(self, firmware_id):
        for option in FIRMWARE_OPTIONS:
            if option['id'] == firmware_id:
                return dict(option)
        return None

    def _build_local_sketch(self, selected):
        cli = self._cli_path()
        if not cli:
            raise FlasherError('Prepare arduino-cli before building firmware.')
        sketch_dir = (self.paths.bundle_root / selected['path']).resolve()
        if not sketch_dir.is_dir() or not any(sketch_dir.glob('*.ino')):
            raise FlasherError(f'Firmware sketch folder is missing or invalid: {selected["path"]}')

        output_dir = self.paths.firmware_dir / selected['id']
        if output_dir.exists():
            shutil.rmtree(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        fqbn = selected.get('fqbn') or DEFAULT_FQBN
        self._log(f'Building {selected["label"]} from {selected["path"]}.')
        self._run(
            [str(cli), 'compile', '--fqbn', fqbn, '--output-dir', str(output_dir), str(sketch_dir)],
            f'Compiling {selected["label"]}',
        )

        hex_files = sorted(
            output_dir.glob('*.hex'),
            key=lambda item: ('.with_bootloader.' in item.name, item.name.lower()),
        )
        if not hex_files:
            raise FlasherError('Build completed but no HEX firmware was produced.')

        firmware_path = hex_files[0]
        self.firmware = {
            'id': selected['id'],
            'label': selected['label'],
            'source': selected['source'],
            'filename': str(firmware_path.relative_to(self.paths.firmware_dir)),
            'version': selected.get('version') or 'local',
            'built_at': iso_now(),
        }
        self._log(f'Firmware ready: {selected["label"]} ({firmware_path.name}).')

    def _download_google_drive_file(self, file_id):
        url = google_drive_download_url(file_id)
        opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor())
        first = self._open_download(opener, url)
        content_type = first.headers.get('Content-Type', '')
        data = first.read()
        if self.cancel_event.is_set():
            raise FlasherError('Flasher job was cancelled.')
        token = google_drive_confirm_token(first.headers, data)
        if token:
            self._log('Google Drive requires download confirmation.')
            confirm_url = google_drive_download_url(file_id, token)
            confirmed = self._open_download(opener, confirm_url)
            content_type = confirmed.headers.get('Content-Type', '')
            data = confirmed.read()
        self._validate_download_response(data, content_type)
        return data

    def _open_download(self, opener, url):
        try:
            request = urllib.request.Request(url, headers={'User-Agent': 'ScaredX-Flasher/1.0'})
            return opener.open(request, timeout=60)
        except Exception as exc:
            raise FlasherError(f'Google Drive download failed: {exc}') from exc

    def _validate_download_response(self, data, content_type):
        if not data:
            raise FlasherError('Google Drive returned an empty firmware file.')
        prefix = data[:512].lstrip().lower()
        if b'<html' in prefix or b'<!doctype html' in prefix or 'text/html' in content_type.lower():
            text = data[:2048].decode('utf-8', errors='ignore').lower()
            if 'quota' in text:
                raise FlasherError('Google Drive download quota was exceeded for this firmware file.')
            if 'sign in' in text or 'permission' in text or 'access' in text:
                raise FlasherError('Google Drive file is not shared publicly. Set it to Anyone with the link.')
            raise FlasherError('Google Drive returned an HTML page instead of firmware. Check the file ID and sharing setting.')
        if b':' not in data[:64]:
            raise FlasherError('Downloaded firmware does not look like an Intel HEX file.')

    def _delete_firmware(self, filename):
        try:
            (self.paths.firmware_dir / filename).unlink(missing_ok=True)
        except OSError:
            pass

    def _manifest(self):
        defaults = {
            'source': 'google_drive',
            'drive_file_id': '',
            'filename': 'scaredx-firmware.hex',
            'version': 'unknown',
            'sha256': '',
            'fqbn': DEFAULT_FQBN,
            'timeout_seconds': 45,
            'bootloader_settle_ms': 900,
            'upload_retry_delay_ms': 350,
            'upload_attempts_per_port': 3,
        }
        # Prefer optional portable override (if intentionally provided beside
        # the EXE), then fall back to bundled manifest inside the app.
        candidates = []
        override_path = getattr(self.paths, 'firmware_manifest_override_path', None)
        if override_path:
            candidates.append(override_path)
        candidates.append(self.paths.firmware_manifest_path)

        seen = set()
        unique_candidates = []
        for path in candidates:
            key = str(path.resolve()) if path else ''
            if key and key not in seen:
                unique_candidates.append(path)
                seen.add(key)

        for path in unique_candidates:
            if not path or not path.exists():
                continue
            try:
                with path.open('r', encoding='utf-8') as handle:
                    data = json.load(handle)
                return {**defaults, **data}
            except (OSError, json.JSONDecodeError):
                continue
        return defaults

    def _list_ports(self, cli):
        result = self._run([str(cli), 'board', 'list', '--format', 'json'], 'Listing serial ports', quiet=True)
        try:
            data = json.loads(result)
        except json.JSONDecodeError as exc:
            raise FlasherError('arduino-cli returned invalid port JSON.') from exc
        cli_ports = set()
        for item in data if isinstance(data, list) else []:
            address = item.get('address') or item.get('port', {}).get('address')
            if address:
                cli_ports.add(address.upper())
        if cli_ports:
            return cli_ports
        # Fallback only when arduino-cli reports no serial ports at all.
        return list_windows_serial_ports()

    def _wait_and_upload(
        self,
        cli,
        fqbn,
        firmware_path,
        before,
        timeout,
        failures,
        settle_ms=900,
        retry_delay_ms=350,
        max_attempts_per_port=3,
    ):
        deadline = time.time() + timeout
        attempts = {}
        while time.time() < deadline and not self.cancel_event.is_set():
            current = self._list_ports(cli)
            candidates = preferred_ports(current - before)
            if not candidates:
                candidates = preferred_ports(current)
            candidates = [port for port in candidates if attempts.get(port, 0) < max_attempts_per_port]
            if candidates:
                self._log(f'Candidate upload port detected: {", ".join(candidates)}.')
                if settle_ms:
                    wait_seconds = min(settle_ms / 1000.0, max(0.0, deadline - time.time()))
                    if wait_seconds > 0:
                        time.sleep(wait_seconds)
                    stable_ports = self._list_ports(cli)
                    candidates = [port for port in candidates if port in stable_ports]
                    if not candidates:
                        self._log('Bootloader port was transient; waiting for it to reappear.', level='warning')
                        time.sleep(0.15)
                        continue
                if self._try_upload_candidates(
                    cli,
                    fqbn,
                    firmware_path,
                    candidates,
                    failures,
                    attempts=attempts,
                    retry_delay_ms=retry_delay_ms,
                ):
                    return True
            time.sleep(0.25)
        return False

    def _try_upload_candidates(
        self,
        cli,
        fqbn,
        firmware_path,
        candidates,
        failures=None,
        attempts=None,
        retry_delay_ms=350,
    ):
        failures = failures if failures is not None else []
        attempts = attempts if attempts is not None else {}
        for port in candidates:
            attempt_no = attempts.get(port, 0) + 1
            attempts[port] = attempt_no
            try:
                self.last_port = port
                self._log(f'Upload attempt {attempt_no} on {port}.')
                self._run(
                    [str(cli), 'upload', '--fqbn', fqbn, '--input-file', str(firmware_path), '-p', port],
                    f'Uploading firmware to {port}',
                )
                self._log(f'Firmware upload completed on {port}.')
                return True
            except FlasherError as exc:
                message = str(exc)
                if upload_output_indicates_success(message):
                    self._log(
                        f'Upload on {port} returned non-zero exit code, but success markers were detected. '
                        f'Treating upload as successful.',
                        level='warning',
                    )
                    return True
                failures.append(message)
                if upload_error_is_transient_port_loss(message):
                    self._log(
                        f'Upload attempt on {port} hit transient port loss; retrying if attempts remain.',
                        level='warning',
                    )
                else:
                    self._log(f'Upload attempt on {port} failed: {message}', level='warning')
                if retry_delay_ms and not self.cancel_event.is_set():
                    time.sleep(retry_delay_ms / 1000.0)
        return False

    def _run(self, command, label, quiet=False):
        if self.cancel_event.is_set():
            raise FlasherError('Flasher job was cancelled.')
        if not quiet:
            self._log(label + '.')
        process = subprocess.Popen(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding='utf-8',
            errors='replace',
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0,
        )
        output = []
        while True:
            if self.cancel_event.is_set():
                process.terminate()
                raise FlasherError('Flasher job was cancelled.')
            line = process.stdout.readline() if process.stdout else ''
            if line:
                output.append(line)
                if not quiet:
                    self._log(line.strip())
            if process.poll() is not None:
                rest = process.stdout.read() if process.stdout else ''
                if rest:
                    output.append(rest)
                    if not quiet:
                        for rest_line in rest.splitlines():
                            self._log(rest_line.strip())
                break
        text = ''.join(output)
        if process.returncode != 0:
            raise FlasherError(f'{label} failed with exit code {process.returncode}: {text.strip()}')
        return text

    def _set_job(self, job):
        with self.lock:
            self.job = job
            self.last_updated = iso_now()

    def _fail(self, message):
        with self.lock:
            self.job = 'error'
            self.error = message
            self.last_updated = iso_now()
        self._log(message, level='error')
        self.logger.warning('Arduino flasher failed: %s', message)

    def _log(self, message, level='info'):
        if not message:
            return
        entry = {'level': level, 'message': message, 'at': iso_now()}
        with self.lock:
            self.logs.append(entry)
            self.last_updated = entry['at']
        self.logger.info('Flasher: %s', message)


class FlasherError(RuntimeError):
    pass


class FlasherBusyError(FlasherError):
    pass


def safe_filename(value):
    name = ''.join(ch for ch in str(value) if ch.isalnum() or ch in ('-', '_', '.')).strip('.')
    return name or 'scaredx-firmware.hex'


def preferred_ports(ports):
    normalized = sorted({str(port).upper() for port in ports if str(port).upper().startswith('COM')})
    # COM1 is commonly a system-reserved legacy port and should never be used
    # as an automatic upload target.
    return [port for port in normalized if port != 'COM1']


def list_windows_serial_ports():
    if os.name != 'nt':
        return set()
    commands = [
        [
            'powershell',
            '-NoProfile',
            '-Command',
            "Get-CimInstance Win32_SerialPort | ForEach-Object { $_.DeviceID }",
        ],
        ['cmd', '/c', 'mode'],
    ]
    ports = set()
    for command in commands:
        try:
            result = subprocess.run(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.DEVNULL,
                text=True,
                encoding='utf-8',
                errors='replace',
                timeout=2,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
        except (OSError, subprocess.SubprocessError):
            continue
        ports.update(extract_com_ports(result.stdout))
    return ports


def extract_com_ports(text):
    ports = set()
    for token in str(text).replace(':', ' ').replace('\r', ' ').replace('\n', ' ').split():
        value = token.strip().upper()
        if value.startswith('COM') and value[3:].isdigit():
            ports.add(value)
    return ports


def normalize_sha256(value):
    text = ''.join(ch for ch in str(value or '').lower() if ch in '0123456789abcdef')
    return text if len(text) == 64 else ''


def upload_output_indicates_success(text):
    payload = str(text or '').lower()
    success_markers = (
        'bytes of flash written',
        'bytes of flash verified',
        'avrdude done.  thank you.',
        'avrdude done. thank you.',
        'verified',
        'leaving... hard resetting',
        'new upload port:',
    )
    return any(marker in payload for marker in success_markers)


def upload_error_is_transient_port_loss(text):
    payload = str(text or '').lower()
    port_loss_markers = (
        "can't open device",
        'cannot open port',
        'unable to open port',
        'no such file or directory',
        'the system cannot find the file specified',
    )
    return any(marker in payload for marker in port_loss_markers)


def arduino_core_file_snapshot():
    if os.name != 'nt':
        return {}
    base = Path(os.environ.get('LOCALAPPDATA') or Path.home() / 'AppData' / 'Local')
    core = base / 'Arduino15' / 'packages' / 'arduino' / 'hardware' / 'avr' / '1.8.8'
    paths = [
        core / 'boards.txt',
        core / 'cores' / 'arduino' / 'USBCore.cpp',
    ]
    snapshot = {}
    for path in paths:
        if not path.exists():
            continue
        try:
            snapshot[str(path)] = hashlib.sha256(path.read_bytes()).hexdigest()
        except OSError:
            continue
    return snapshot


def google_drive_download_url(file_id, confirm_token=None):
    query = {'export': 'download', 'id': file_id}
    if confirm_token:
        query['confirm'] = confirm_token
    return 'https://drive.google.com/uc?' + urllib.parse.urlencode(query)


def google_drive_confirm_token(headers, data):
    for cookie in headers.get_all('Set-Cookie') or []:
        for part in cookie.split(';'):
            part = part.strip()
            if part.startswith('download_warning') and '=' in part:
                return part.split('=', 1)[1]
    text = data[:4096].decode('utf-8', errors='ignore')
    for marker in ('confirm=', 'confirm%3D'):
        index = text.find(marker)
        if index == -1:
            continue
        start = index + len(marker)
        token = []
        for char in text[start:start + 80]:
            if char.isalnum() or char in ('_', '-'):
                token.append(char)
            else:
                break
        if token:
            return ''.join(token)
    return None


def iso_now():
    return datetime.now(timezone.utc).isoformat()
