import ctypes


def get_primary_display_size():
    user32 = ctypes.windll.user32
    return user32.GetSystemMetrics(0), user32.GetSystemMetrics(1)


def key_is_down(virtual_key):
    return ctypes.windll.user32.GetAsyncKeyState(virtual_key) < 0


def key_is_pressed(virtual_key):
    return ctypes.windll.user32.GetAsyncKeyState(virtual_key) != 0


def key_was_pressed(virtual_key):
    return (ctypes.windll.user32.GetAsyncKeyState(virtual_key) & 0x0001) != 0


class KeyEdgeTracker:
    def __init__(self):
        self.previous = {}

    def pressed(self, virtual_key):
        is_down = key_is_down(virtual_key)
        was_down = self.previous.get(virtual_key, False)
        self.previous[virtual_key] = is_down
        return is_down and not was_down
