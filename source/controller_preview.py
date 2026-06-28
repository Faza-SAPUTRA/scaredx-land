import logging
import time

from controller_state import RuntimeState
from settings import ConfigManager
from web_controller import ControllerServer
from runtime_paths import ensure_runtime_data


def main():
    paths = ensure_runtime_data()
    state = RuntimeState()
    state.update(runtime='preview', auth='preview', capture='idle', hid='disconnected', smoothing='idle')
    logger = logging.getLogger('scaredx.preview')
    logger.setLevel(logging.INFO)
    logger.addHandler(logging.StreamHandler())
    server = ControllerServer(ConfigManager(paths.settings_path, paths.profiles_dir), state, logger)
    server.start(open_browser=False)
    try:
        while True:
            time.sleep(3600)
    except KeyboardInterrupt:
        server.stop()


if __name__ == '__main__':
    main()
