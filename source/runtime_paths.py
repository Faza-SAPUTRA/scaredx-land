import os
import shutil
import sys
import ctypes
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class RuntimePaths:
    bundle_root: Path
    data_root: Path
    settings_path: Path
    profiles_dir: Path
    logs_dir: Path
    tools_dir: Path
    firmware_dir: Path
    firmware_manifest_path: Path
    firmware_manifest_override_path: Path
    web_dist_dir: Path


def runtime_paths():
    bundle_root = Path(__file__).resolve().parent
    executable = _launched_executable()
    data_root = executable.parent if executable else bundle_root
    firmware_root = _firmware_storage_root(data_root, executable)
    return RuntimePaths(
        bundle_root=bundle_root,
        data_root=data_root,
        settings_path=data_root / 'settings.ini',
        profiles_dir=data_root / 'profiles',
        logs_dir=data_root / 'logs',
        tools_dir=data_root / 'tools',
        firmware_dir=firmware_root / 'firmware',
        firmware_manifest_path=bundle_root / 'firmware_manifest.json',
        firmware_manifest_override_path=data_root / 'firmware_manifest.json',
        web_dist_dir=bundle_root / 'webui' / 'dist',
    )


def ensure_runtime_data():
    paths = runtime_paths()
    paths.data_root.mkdir(parents=True, exist_ok=True)
    paths.profiles_dir.mkdir(parents=True, exist_ok=True)
    paths.logs_dir.mkdir(parents=True, exist_ok=True)
    paths.tools_dir.mkdir(parents=True, exist_ok=True)
    paths.firmware_dir.mkdir(parents=True, exist_ok=True)
    _mark_hidden_on_windows(paths.firmware_dir)

    default_settings = paths.bundle_root / 'settings.ini'
    if not paths.settings_path.exists() and default_settings.exists():
        if default_settings.resolve() != paths.settings_path.resolve():
            shutil.copy2(default_settings, paths.settings_path)

    return paths


def _firmware_storage_root(data_root, executable):
    if not executable:
        return data_root
    if os.name != 'nt':
        return data_root
    local_app_data = os.environ.get('LOCALAPPDATA')
    if not local_app_data:
        return data_root
    return Path(local_app_data) / 'ScaredX' / 'cache'


def _mark_hidden_on_windows(path):
    if os.name != 'nt':
        return
    try:
        target = str(path)
        attrs = ctypes.windll.kernel32.GetFileAttributesW(target)
        if attrs == -1:
            return
        hidden_flag = 0x2
        if attrs & hidden_flag:
            return
        ctypes.windll.kernel32.SetFileAttributesW(target, attrs | hidden_flag)
    except Exception:
        # Hidden attribute is best-effort and should never block runtime startup.
        return


def _launched_executable():
    compiled = globals().get('__compiled__')
    original_argv0 = getattr(compiled, 'original_argv0', None)
    if original_argv0:
        return Path(original_argv0).resolve()

    candidate = Path(sys.argv[0]).resolve() if sys.argv and sys.argv[0] else None
    if candidate and candidate.suffix.lower() == '.exe':
        return candidate
    return None
