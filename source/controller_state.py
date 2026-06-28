import logging
import sys
import threading
from collections import deque
from datetime import datetime, timezone


class MemoryLogHandler(logging.Handler):
    def __init__(self, state):
        super().__init__()
        self.state = state

    def emit(self, record):
        self.state.add_log(record.levelname, self.format(record))


class RuntimeState:
    def __init__(self):
        self.lock = threading.RLock()
        self.logs = deque(maxlen=400)
        self.started_at = iso_now()
        self.runtime = 'starting'
        self.auth = 'idle'
        self.auth_error = None
        self.capture = 'idle'
        self.hid = 'unknown'
        self.last_command = None
        self.last_reload = None
        self.last_save = None
        self.active_profile = 'Default'
        self.smoothing = 'unknown'
        self.last_error = None

    def update(self, **values):
        with self.lock:
            for key, value in values.items():
                if hasattr(self, key):
                    setattr(self, key, value)

    def mark_command(self, command):
        self.update(last_command={'value': command, 'at': iso_now()})

    def mark_reload(self):
        self.update(last_reload=iso_now())

    def mark_save(self):
        self.update(last_save=iso_now())

    def add_log(self, level, message):
        with self.lock:
            self.logs.append({'level': level, 'message': message, 'at': iso_now()})

    def status(self):
        with self.lock:
            return {
                'runtime': self.runtime,
                'auth': self.auth,
                'auth_error': self.auth_error,
                'capture': self.capture,
                'hid': self.hid,
                'last_command': self.last_command,
                'last_reload': self.last_reload,
                'last_save': self.last_save,
                'active_profile': self.active_profile,
                'smoothing': self.smoothing,
                'last_error': self.last_error,
                'started_at': self.started_at,
            }

    def recent_logs(self):
        with self.lock:
            return list(self.logs)


def configure_logging(state, log_dir='logs'):
    logger = logging.getLogger('scaredx')
    if logger.handlers:
        return logger
    logger.setLevel(logging.INFO)
    formatter = logging.Formatter('%(asctime)s [%(levelname)s] %(name)s: %(message)s')

    from pathlib import Path
    log_path = Path(log_dir)
    log_path.mkdir(parents=True, exist_ok=True)

    file_handler = logging.FileHandler(log_path / 'app.log', encoding='utf-8')
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    memory_handler = MemoryLogHandler(state)
    memory_handler.setFormatter(formatter)
    logger.addHandler(memory_handler)

    if sys.stdout and sys.stdout.isatty():
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(logging.Formatter('[%(levelname)s] %(message)s'))
        logger.addHandler(console_handler)

    return logger


def iso_now():
    return datetime.now(timezone.utc).isoformat()
