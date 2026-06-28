import configparser
import os
import re
import shutil
import tempfile
import threading
from datetime import datetime, timezone
from pathlib import Path

from runtime_paths import ensure_runtime_data

VK_CODE = {
    "lmouse": 0x01,  # Left Mouse Button
    "mouse button 1": 0x01,  # Left Mouse Button
    "rmouse": 0x02,  # Right Mouse Button
    "mouse button 2": 0x02,  # Right Mouse Button
    "mmouse": 0x04,  # Middle Mouse Button
    "mouse button 4": 0x05,  # Side Button 1
    "mouse button 5": 0x06,  # Side Button 2
    "backspace": 0x08,  # Backspace key
    "tab": 0x09,  # Tab key
    "clear": 0x0C,  # Clear key
    "enter": 0x0D,  # Enter key
    "shift": 0x10,  # Shift key
    "ctrl": 0x11,  # Control key
    "alt": 0x12,  # Alt key
    "pause": 0x13,  # Pause key
    "capslock": 0x14,  # Caps Lock key
    "esc": 0x1B,  # Escape key
    "space": 0x20,  # Spacebar
    "page up": 0x21,  # Page Up key
    "page down": 0x22,  # Page Down key
    "end": 0x23,  # End key
    "home": 0x24,  # Home key
    "left arrow": 0x25,  # Left Arrow key
    "up arrow": 0x26,  # Up Arrow key
    "right arrow": 0x27,  # Right Arrow key
    "down arrow": 0x28,  # Down Arrow key
    "print screen": 0x2C,  # Print Screen key
    "insert": 0x2D,  # Insert key
    "delete": 0x2E,  # Delete key
    "numlock": 0x90,  # Num Lock key
    "scrolllock": 0x91,  # Scroll Lock key
    "left shift": 0xA0,  # Left Shift key
    "right shift": 0xA1,  # Right Shift key
    "left ctrl": 0xA2,  # Left Control key
    "right ctrl": 0xA3,  # Right Control key
    "left alt": 0xA4,  # Left Alt key
    "right alt": 0xA5,  # Right Alt key
    "browser back": 0xA6,  # Browser Back key
    "browser forward": 0xA7,  # Browser Forward key
    "browser refresh": 0xA8,  # Browser Refresh key
    "browser stop": 0xA9,  # Browser Stop key
    "browser search": 0xAA,  # Browser Search key
    "browser favorites": 0xAB,  # Browser Favorites key
    "browser home": 0xAC,  # Browser Home key
    "volume mute": 0xAD,  # Volume Mute key
    "volume down": 0xAE,  # Volume Down key
    "volume up": 0xAF,  # Volume Up key
    "media next": 0xB0,  # Next Track key
    "media prev": 0xB1,  # Previous Track key
    "media stop": 0xB2,  # Stop Media key
    "media play": 0xB3,  # Play/Pause Media key
    "f1": 0x70,  # F1 key
    "f2": 0x71,  # F2 key
    "f3": 0x72,  # F3 key
    "f4": 0x73,  # F4 key
    "f5": 0x74,  # F5 key
    "f6": 0x75,  # F6 key
    "f7": 0x76,  # F7 key
    "f8": 0x77,  # F8 key
    "f9": 0x78,  # F9 key
    "f10": 0x79,  # F10 key
    "f11": 0x7A,  # F11 key
    "f12": 0x7B,  # F12 key
}
VK_CODE.update({chr(code).lower(): code for code in range(ord('A'), ord('Z') + 1)})
VK_CODE.update({str(number): 0x30 + number for number in range(10)})


class Settings:
    def __init__(self, config_file=None):
        self.config_file = str(config_file or ensure_runtime_data().settings_path)
        self.config = configparser.ConfigParser()
        self.config.read(self.config_file, encoding='utf-8-sig')

    def get(self, section, key):
        return self.config.get(section, key)

    def get_int(self, section, key):
        return self.config.getint(section, key)

    def get_keybind(self, section, key):
        """ Mengambil keybind dalam bentuk string dan mengonversinya ke kode virtual key """
        key_name = self.config.get(section, key).lower()
        return VK_CODE.get(key_name, 0)  # Jika tidak ditemukan, return 0

    def get_float(self, section, key):
        return self.config.getfloat(section, key)

    def get_boolean(self, section, key):
        value = self.config.get(section, key).lower()
        if value == 'yes':
            return True
        elif value == 'no':
            return False
        else:
            raise ValueError(f"Invalid value for boolean: {value}. Expected 'yes' or 'no'.")

    def set(self, section, key, value):
        if not self.config.has_section(section):
            self.config.add_section(section)
        self.config.set(section, key, str(value))

    def get_float_list(self, section, key):
        string_value = self.config.get(section, key)
        values_as_strings = string_value.strip('[]').split(',')
        return [float(value) for value in values_as_strings]

    def save(self, config_file=None):
        with open(config_file or self.config_file, 'w') as f:
            self.config.write(f)

    def reload(self):
        self.config = configparser.ConfigParser()
        self.config.read(self.config_file, encoding='utf-8-sig')
        return self


BOOL_KEYS = {
    ('Settings', 'stream-proof'),
    ('AIMBOT', 'enabled'),
    ('AIMBOT', 'toggle-mode'),
    ('AIMBOT', 'x-only'),
    ('AIMBOT', 'x-only-random'),
    ('AIMBOT', 'random-speed'),
    ('TRIGGERBOT', 'enabled'),
    ('TRIGGERBOT', 'toggle-mode'),
    ('SILENTBOT', 'enabled'),
    ('SILENTBOT', 'only-flick'),
    ('RCS', 'enabled'),
}

INT_KEYS = {
    ('Settings', 'x-fov'): (1, 4096),
    ('Settings', 'y-fov'): (1, 4096),
    ('TRIGGERBOT', 'x_threshold'): (0, 2048),
    ('TRIGGERBOT', 'y_threshold'): (0, 2048),
    ('SILENTBOT', 'flick-fov'): (1, 4096),
    ('SILENTBOT', 'x-fov'): (1, 4096),
    ('SILENTBOT', 'y-fov'): (1, 4096),
    ('MOUSE', 'smoothing-filter-length'): (1, 64),
}

FLOAT_KEYS = {
    ('Settings', 'valorant-sensitivity'): (0.001, 100.0),
    ('Settings', 'target-location'): (0.0, 1.0),
    ('AIMBOT', 'x-speed'): (0.0, 10.0),
    ('AIMBOT', 'y-speed'): (0.0, 10.0),
    ('TRIGGERBOT', 'delay-before-shoot'): (0.0, 5.0),
    ('TRIGGERBOT', 'delay-after-shoot'): (0.0, 5.0),
}

FLOAT_LIST_KEYS = {
    ('AIMBOT', 'x-random'),
    ('AIMBOT', 'y-random'),
}

HSV_KEYS = {
    ('CC', 'lower'),
    ('CC', 'upper'),
}

KEYBIND_KEYS = {
    ('Settings', 'status-toggle'),
    ('Settings', 'show-console'),
    ('Settings', 'hide-console'),
    ('Settings', 'change-color-key'),
    ('Settings', 'destroy-key'),
    ('AIMBOT', 'key-bind'),
    ('AIMBOT', 'toggle-key'),
    ('AIMBOT', 'x-only-key'),
    ('TRIGGERBOT', 'key-bind'),
    ('TRIGGERBOT', 'trigger-toggle'),
    ('SILENTBOT', 'key-bind'),
    ('CC', 'change-color-key'),
}

PLAYER_COLORS = {
    'PURPLE',
    'YELLOW',
    'RED',
    'ANTIASTRA',
    'YELLOW1',
    'YELLOW2',
    'PURPLEV2',
    'CUSTOM',
}

ORIGIN_KEYS = {
    ('Controller', 'allowed-origin'),
}

SMOOTHING_MODES = {'off', 'v1', 'v2'}


class ConfigValidationError(ValueError):
    pass


class ConfigManager:
    def __init__(self, config_file=None, profiles_dir=None):
        paths = ensure_runtime_data()
        self.path = Path(config_file or paths.settings_path).resolve()
        self.profiles_dir = Path(profiles_dir or paths.profiles_dir).resolve()
        self.lock = threading.RLock()
        self.last_saved_at = None
        self.last_reloaded_at = None
        self._mtime_ns = 0
        self.revision = 0
        self.config = self._read_parser(self.path)
        self._remember_mtime()

    def _read_parser(self, path):
        parser = configparser.ConfigParser()
        parser.read(path, encoding='utf-8-sig')
        return parser

    def _remember_mtime(self):
        self._mtime_ns = self.path.stat().st_mtime_ns if self.path.exists() else 0

    def has_changed(self):
        current = self.path.stat().st_mtime_ns if self.path.exists() else 0
        return current != self._mtime_ns

    def reload(self):
        with self.lock:
            self.config = self._read_parser(self.path)
            self.validate_parser(self.config)
            self._remember_mtime()
            self.last_reloaded_at = iso_now()
            return self.to_dict()

    def to_dict(self):
        with self.lock:
            result = {
                section: {key: self._normalized_value(section, key, value) for key, value in self.config.items(section)}
                for section in self.config.sections()
            }
            result.setdefault('MOUSE', {}).setdefault('smoothing-mode', 'v2')
            silentbot = result.setdefault('SILENTBOT', {})
            legacy_fov = silentbot.get('flick-fov', 80)
            silentbot.setdefault('x-fov', legacy_fov)
            silentbot.setdefault('y-fov', legacy_fov)
            return result

    def snapshot(self):
        with self.lock:
            parser = configparser.ConfigParser()
            parser.read_dict({section: dict(self.config.items(section)) for section in self.config.sections()})
            return parser

    def patch(self, updates):
        if not isinstance(updates, dict):
            raise ConfigValidationError('Patch body must be an object keyed by section.')

        with self.lock:
            candidate = self.snapshot()
            for section, values in updates.items():
                if not isinstance(values, dict):
                    raise ConfigValidationError(f'{section} updates must be an object.')
                if not candidate.has_section(section):
                    candidate.add_section(section)
                for key, value in values.items():
                    normalized = self.validate_value(section, key, value)
                    candidate.set(section, key, normalized)

            self.validate_parser(candidate)
            self._save_parser(candidate)
            self.config = candidate
            self.revision += 1
            self.last_saved_at = iso_now()
            return self.to_dict()

    def replace_from_file(self, file_path):
        with self.lock:
            candidate = self._read_parser(file_path)
            self.validate_parser(candidate)
            self._save_parser(candidate)
            self.config = candidate
            self.revision += 1
            self.last_saved_at = iso_now()
            return self.to_dict()

    def save_profile(self, name):
        safe_name = sanitize_profile_name(name)
        if not safe_name:
            raise ConfigValidationError('Profile name is required.')
        with self.lock:
            self.profiles_dir.mkdir(parents=True, exist_ok=True)
            profile_path = self.profiles_dir / f'{safe_name}.ini'
            self._write_parser_atomic(self.config, profile_path, create_backup=False)
            return self.profile_record(profile_path, active=False)

    def list_profiles(self):
        self.profiles_dir.mkdir(parents=True, exist_ok=True)
        active_name = self.active_profile_name()
        return [
            self.profile_record(path, active=path.stem == active_name)
            for path in sorted(self.profiles_dir.glob('*.ini'))
        ]

    def load_profile(self, name):
        path = self._profile_path(name)
        if not path.exists():
            raise FileNotFoundError(f'Profile {name} was not found.')
        config = self.replace_from_file(path)
        self._write_active_profile_name(path.stem)
        return config

    def delete_profile(self, name):
        path = self._profile_path(name)
        if not path.exists():
            raise FileNotFoundError(f'Profile {name} was not found.')
        path.unlink()

    def import_profile_text(self, name, text):
        safe_name = sanitize_profile_name(name)
        if not safe_name:
            raise ConfigValidationError('Profile name is required.')
        parser = configparser.ConfigParser()
        try:
            parser.read_string(text)
        except configparser.Error as exc:
            raise ConfigValidationError('Imported profile must be a valid INI file.') from exc
        self.validate_parser(parser)
        self.profiles_dir.mkdir(parents=True, exist_ok=True)
        path = self.profiles_dir / f'{safe_name}.ini'
        self._write_parser_atomic(parser, path, create_backup=path.exists())
        return self.profile_record(path, active=False)

    def export_profile_text(self, name):
        path = self._profile_path(name)
        if not path.exists():
            raise FileNotFoundError(f'Profile {name} was not found.')
        return path.read_text(encoding='utf-8')

    def active_profile_name(self):
        marker = self.profiles_dir / '.active'
        if marker.exists():
            return marker.read_text(encoding='utf-8').strip() or 'Default'
        return 'Default'

    def allowed_browser_origin(self):
        with self.lock:
            if not self.config.has_option('Controller', 'allowed-origin'):
                return ''
            return self.config.get('Controller', 'allowed-origin').strip()

    def profile_record(self, path, active):
        modified = datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).isoformat()
        return {'name': path.stem, 'modified_at': modified, 'active': active}

    def validate_parser(self, parser):
        required = {'Settings', 'AIMBOT', 'TRIGGERBOT', 'SILENTBOT', 'MOUSE', 'RCS', 'CC'}
        missing = sorted(required - set(parser.sections()))
        if missing:
            raise ConfigValidationError(f'Missing settings sections: {", ".join(missing)}.')
        for section in parser.sections():
            for key, value in parser.items(section):
                self.validate_value(section, key, value)
    def validate_value(self, section, key, value):
        normalized_key = (section, key.lower())
        text = self._format_value(value)

        if normalized_key in BOOL_KEYS:
            if isinstance(value, bool):
                return 'yes' if value else 'no'
            lowered = text.lower()
            if lowered not in {'yes', 'no', 'true', 'false'}:
                raise ConfigValidationError(f'{section}.{key} must be yes or no.')
            return 'yes' if lowered in {'yes', 'true'} else 'no'

        if normalized_key in INT_KEYS:
            low, high = INT_KEYS[normalized_key]
            number = int(text)
            if not low <= number <= high:
                raise ConfigValidationError(f'{section}.{key} must be between {low} and {high}.')
            return str(number)

        if normalized_key in FLOAT_KEYS:
            low, high = FLOAT_KEYS[normalized_key]
            number = float(text)
            if not low <= number <= high:
                raise ConfigValidationError(f'{section}.{key} must be between {low} and {high}.')
            return clean_number(number)

        if normalized_key in FLOAT_LIST_KEYS:
            values = parse_float_list(text)
            if len(values) != 2 or values[0] > values[1]:
                raise ConfigValidationError(f'{section}.{key} must be a two-value min,max range.')
            return ', '.join(clean_number(item) for item in values)

        if normalized_key in HSV_KEYS:
            values = parse_int_list(text)
            if len(values) != 3:
                raise ConfigValidationError(f'{section}.{key} must contain three HSV values.')
            maxima = (179, 255, 255)
            if any(item < 0 or item > maxima[index] for index, item in enumerate(values)):
                raise ConfigValidationError(f'{section}.{key} contains an out-of-range HSV value.')
            return ', '.join(str(item) for item in values)

        if normalized_key in KEYBIND_KEYS:
            lowered = text.lower()
            if lowered not in VK_CODE:
                raise ConfigValidationError(f'{section}.{key} uses an unknown keybind.')
            return lowered

        if normalized_key == ('MOUSE', 'smoothing-mode'):
            lowered = text.lower()
            if lowered not in SMOOTHING_MODES:
                raise ConfigValidationError('MOUSE.smoothing-mode must be off, v1, or v2.')
            return lowered

        if normalized_key == ('Settings', 'player-color'):
            upper = text.upper()
            if upper not in PLAYER_COLORS:
                raise ConfigValidationError('Settings.player-color is not a supported preset.')
            return upper

        if normalized_key == ('AIMBOT', 'x-only-random-interval'):
            if not re.fullmatch(r'\d+\s*-\s*\d+', text):
                raise ConfigValidationError('AIMBOT.x-only-random-interval must be min-max.')
            low, high = [int(part.strip()) for part in text.split('-', 1)]
            if low > high:
                raise ConfigValidationError('AIMBOT.x-only-random-interval min must not exceed max.')
            return f'{low}-{high}'

        if normalized_key in ORIGIN_KEYS:
            if not text:
                return ''
            if not re.fullmatch(r'https://[A-Za-z0-9.-]+(?::\d+)?', text):
                raise ConfigValidationError(
                    f'{section}.{key} must be an exact HTTPS origin such as https://example.vercel.app.'
                )
            return text.rstrip('/')

        return text

    def _normalized_value(self, section, key, value):
        normalized_key = (section, key.lower())
        if normalized_key in BOOL_KEYS:
            return str(value).lower() == 'yes'
        if normalized_key in INT_KEYS:
            return int(value)
        if normalized_key in FLOAT_KEYS:
            return float(value)
        if normalized_key in FLOAT_LIST_KEYS:
            return parse_float_list(value)
        if normalized_key in HSV_KEYS:
            return parse_int_list(value)
        return value

    def _format_value(self, value):
        if isinstance(value, (list, tuple)):
            return ', '.join(str(item) for item in value)
        return str(value).strip()

    def _save_parser(self, parser):
        self._write_parser_atomic(parser, self.path, create_backup=True)
        self._remember_mtime()

    def _write_parser_atomic(self, parser, target, create_backup):
        target = Path(target)
        target.parent.mkdir(parents=True, exist_ok=True)
        if create_backup and target.exists():
            backup = target.with_suffix(target.suffix + '.bak')
            shutil.copy2(target, backup)
        fd, temp_name = tempfile.mkstemp(prefix=f'{target.stem}.', suffix='.tmp', dir=str(target.parent))
        os.close(fd)
        temp_path = Path(temp_name)
        try:
            with temp_path.open('w', encoding='utf-8') as handle:
                parser.write(handle)
            os.replace(temp_path, target)
        finally:
            if temp_path.exists():
                temp_path.unlink()

    def _profile_path(self, name):
        safe_name = sanitize_profile_name(name)
        if not safe_name:
            raise ConfigValidationError('Profile name is required.')
        return self.profiles_dir / f'{safe_name}.ini'

    def _write_active_profile_name(self, name):
        self.profiles_dir.mkdir(parents=True, exist_ok=True)
        (self.profiles_dir / '.active').write_text(name, encoding='utf-8')


def iso_now():
    return datetime.now(timezone.utc).isoformat()


def sanitize_profile_name(name):
    return re.sub(r'[^A-Za-z0-9_-]+', '-', str(name).strip()).strip('-')[:64]


def parse_float_list(value):
    return [float(item.strip()) for item in str(value).strip('[]').split(',') if item.strip()]


def parse_int_list(value):
    return [int(item.strip()) for item in str(value).strip('[]').split(',') if item.strip()]


def clean_number(value):
    return f'{value:.6f}'.rstrip('0').rstrip('.') or '0'
