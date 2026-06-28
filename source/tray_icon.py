import os
import sys
import threading
import webbrowser
from pathlib import Path


class SystemTrayIcon:
    def __init__(self, icon_path, dashboard_url, exit_callback, logger=None, app_name='Microsoft'):
        self.icon_path = Path(icon_path) if icon_path else None
        self.dashboard_url = dashboard_url
        self.exit_callback = exit_callback
        self.logger = logger
        self.app_name = app_name
        self.thread = None
        self.ready = threading.Event()
        self.stop_requested = threading.Event()
        self.hwnd = None
        self.hicon = None
        self.thread_id = None
        self._win32 = None

    def start(self):
        if os.name != 'nt':
            return False
        if self.thread and self.thread.is_alive():
            return True
        try:
            import win32api
            import win32con
            import win32gui
        except Exception as exc:
            if self.logger:
                self.logger.warning('System tray unavailable: %s', exc)
            return False

        self._win32 = (win32api, win32con, win32gui)
        self.thread = threading.Thread(target=self._run, name='app-tray', daemon=True)
        self.thread.start()
        return self.ready.wait(timeout=3)

    def stop(self):
        self.stop_requested.set()
        if not self.hwnd or not self._win32:
            return
        win32api, win32con, win32gui = self._win32
        try:
            if self.hwnd:
                win32gui.PostMessage(self.hwnd, win32con.WM_CLOSE, 0, 0)
            if self.thread_id:
                win32api.PostThreadMessage(self.thread_id, win32con.WM_QUIT, 0, 0)
        except Exception:
            pass

    def _run(self):
        win32api, win32con, win32gui = self._win32
        self.thread_id = win32api.GetCurrentThreadId()
        message_id = win32con.WM_USER + 30
        menu_open = 1024
        menu_exit = 1025

        def wndproc(hwnd, msg, wparam, lparam):
            if msg == message_id:
                if lparam == win32con.WM_LBUTTONDBLCLK:
                    self._open_dashboard()
                    return 0
                if lparam in (win32con.WM_RBUTTONUP, win32con.WM_CONTEXTMENU):
                    self._show_menu(hwnd, menu_open, menu_exit)
                    return 0
            if msg == win32con.WM_COMMAND:
                command = win32api.LOWORD(wparam)
                if command == menu_open:
                    self._open_dashboard()
                    return 0
                if command == menu_exit:
                    self._request_exit()
                    return 0
            if msg == win32con.WM_CLOSE:
                self._remove_icon()
                win32gui.DestroyWindow(hwnd)
                return 0
            if msg == win32con.WM_DESTROY:
                win32gui.PostQuitMessage(0)
                return 0
            return win32gui.DefWindowProc(hwnd, msg, wparam, lparam)

        class_name = 'MicrosoftTrayWindow'
        wc = win32gui.WNDCLASS()
        wc.hInstance = win32api.GetModuleHandle(None)
        wc.lpszClassName = class_name
        wc.lpfnWndProc = wndproc
        try:
            atom = win32gui.RegisterClass(wc)
        except win32gui.error:
            atom = class_name

        self.hwnd = win32gui.CreateWindow(
            atom,
            f'{self.app_name} Tray',
            0,
            0,
            0,
            0,
            0,
            0,
            0,
            wc.hInstance,
            None,
        )
        self.hicon = self._load_icon()
        flags = win32gui.NIF_ICON | win32gui.NIF_MESSAGE | win32gui.NIF_TIP
        win32gui.Shell_NotifyIcon(
            win32gui.NIM_ADD,
            (self.hwnd, 0, flags, message_id, self.hicon, self.app_name),
        )
        self.ready.set()
        if self.logger:
            self.logger.info('System tray icon started.')
        try:
            win32gui.PumpMessages()
        finally:
            self._remove_icon()

    def _load_icon(self):
        win32api, win32con, win32gui = self._win32
        candidates = []
        if self.icon_path:
            candidates.append(self.icon_path)
        executable = Path(sys.executable)
        if executable.exists():
            candidates.append(executable)

        for candidate in candidates:
            try:
                if not candidate.exists():
                    continue
                return win32gui.LoadImage(
                    0,
                    str(candidate),
                    win32con.IMAGE_ICON,
                    0,
                    0,
                    win32con.LR_LOADFROMFILE | win32con.LR_DEFAULTSIZE,
                )
            except Exception:
                continue
        return win32gui.LoadIcon(0, win32con.IDI_APPLICATION)

    def _show_menu(self, hwnd, menu_open, menu_exit):
        win32api, win32con, win32gui = self._win32
        menu = win32gui.CreatePopupMenu()
        try:
            win32gui.AppendMenu(menu, win32con.MF_STRING, menu_open, 'Open Dashboard')
            win32gui.AppendMenu(menu, win32con.MF_SEPARATOR, 0, None)
            win32gui.AppendMenu(menu, win32con.MF_STRING, menu_exit, f'Exit {self.app_name}')
            win32gui.SetMenuDefaultItem(menu, menu_open, False)
            win32gui.SetForegroundWindow(hwnd)
            x, y = win32gui.GetCursorPos()
            command = win32gui.TrackPopupMenu(
                menu,
                win32con.TPM_LEFTALIGN | win32con.TPM_TOPALIGN | win32con.TPM_RIGHTBUTTON | win32con.TPM_RETURNCMD,
                x,
                y,
                0,
                hwnd,
                None,
            )
            if command == menu_open:
                self._open_dashboard()
            elif command == menu_exit:
                self._request_exit()
            win32gui.PostMessage(hwnd, win32con.WM_NULL, 0, 0)
        finally:
            win32gui.DestroyMenu(menu)

    def _open_dashboard(self):
        if self.dashboard_url:
            webbrowser.open(self.dashboard_url)

    def _request_exit(self):
        if self.logger:
            self.logger.info('Application shutdown requested from system tray.')
        self.stop_requested.set()
        self.exit_callback()

    def _remove_icon(self):
        if not self.hwnd or not self._win32:
            return
        _, _, win32gui = self._win32
        try:
            win32gui.Shell_NotifyIcon(win32gui.NIM_DELETE, (self.hwnd, 0))
        except Exception:
            pass
