import hashlib
import os
import subprocess
import sys
from pathlib import Path

from keyauth import KeyAuthError, api


class AuthService:
    def __init__(self, state, logger):
        self.state = state
        self.logger = logger
        self.client = None

    def login_device(self):
        self.state.update(auth='pending', auth_error=None)
        self.logger.info('Authentication started with device mode.')
        try:
            device_id = get_device_uuid()
            return self._authenticate(device_id, device_id, 'device')
        except (OSError, ValueError, subprocess.SubprocessError) as exc:
            return self._report_failure(exc)

    def login_user(self, username, password, mode='user'):
        self.state.update(auth='pending', auth_error=None)
        self.logger.info('Authentication started with %s mode.', mode)
        return self._authenticate(username, password, mode)

    def _authenticate(self, username, password, mode):
        try:
            secret = os.environ.get('SCAREDX_KEYAUTH_SECRET')
            if not secret:
                raise ValueError('SCAREDX_KEYAUTH_SECRET environment variable is required.')

            client = api(
                name=os.environ.get('SCAREDX_KEYAUTH_NAME', 'customer'),
                ownerid=os.environ.get('SCAREDX_KEYAUTH_OWNER_ID', '45FnzPAiX2'),
                secret=secret,
                version=os.environ.get('SCAREDX_KEYAUTH_VERSION', '1.0'),
                hash_to_check=checksum_for_entrypoint(),
                exit_on_error=False,
            )
            if not username or not password:
                raise ValueError('Username and password are required.')
            client.login(username, password)
            self.client = client
            self.state.update(auth='ready', auth_error=None)
            self.logger.info('Authentication completed.')
            return int(client.user_data.expires)
        except (KeyAuthError, ValueError) as exc:
            return self._report_failure(exc)
        except Exception as exc:
            return self._report_failure(exc)

    def _report_failure(self, exc):
        message = str(exc) or exc.__class__.__name__
        self.state.update(auth='error', auth_error=message, runtime='error', last_error=message)
        self.logger.exception('Authentication failed: %s', message)
        return None

    def firmware_claim(self):
        if self.state.status().get('auth') != 'ready' or not self.client:
            raise ValueError('Authentication is required before downloading firmware.')
        return {
            'sessionid': self.client.sessionid,
            'username': self.client.user_data.username,
            'expires': self.client.user_data.expires,
            'hwid': self.client.user_data.hwid,
        }


def checksum_for_entrypoint():
    candidate = Path(sys.argv[0])
    if not candidate.exists() or not candidate.is_file():
        return ''
    digest = hashlib.md5()
    with candidate.open('rb') as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def get_device_uuid():
    output = subprocess.check_output(['wmic', 'csproduct', 'get', 'uuid'], text=True)
    values = [line.strip() for line in output.splitlines() if line.strip() and line.strip().lower() != 'uuid']
    if not values:
        raise OSError('Device UUID is unavailable.')
    return values[0]
