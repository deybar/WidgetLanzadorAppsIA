"""
Pruebas automatizadas para Issue #1 de WidgetLanzadorAppsIA:
- parse_hotkey_spec (presets, combinaciones válidas e inválidas)
- stop_all_apps enviando QUIT a un QLocalServer real de prueba
- Instanciación headless de QuickLauncherWidget, presencia de btn_stop_all y toggle_panel_from_hotkey()
"""

import os
import sys
import unittest

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from PyQt6.QtNetwork import QLocalServer
from PyQt6.QtWidgets import QApplication

from hotkey_utils import HOTKEY_PRESETS, MOD_NOREPEAT, parse_hotkey_spec
from launcher_window import QuickLauncherWidget, stop_all_apps


class TestHotkeyAndStopAll(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        cls._app = QApplication.instance() or QApplication([])

    def test_parse_hotkey_spec(self):
        p1 = parse_hotkey_spec("Ctrl+Alt+Space")
        self.assertIsNotNone(p1)
        self.assertEqual(p1[1], 0x20)
        self.assertTrue((p1[0] & MOD_NOREPEAT) != 0)

        p2 = parse_hotkey_spec("Ctrl+Alt+L")
        self.assertIsNotNone(p2)
        self.assertEqual(p2[1], ord("L"))

        p3 = parse_hotkey_spec("Ctrl+Shift+Space")
        self.assertIsNotNone(p3)
        self.assertEqual(p3[1], 0x20)

        self.assertIsNone(parse_hotkey_spec("Desactivado"))
        self.assertIsNone(parse_hotkey_spec(""))
        self.assertIsNone(parse_hotkey_spec("Space"))
        self.assertIsNone(parse_hotkey_spec("Ctrl+InvalidKeyName"))
        self.assertEqual(len(HOTKEY_PRESETS), 4)

    def test_stop_all_apps_sends_quit_over_ipc(self):
        sock_name = f"SuiteIALocal_TestStop_{os.getpid()}"
        QLocalServer.removeServer(sock_name)
        server = QLocalServer()
        self.assertTrue(server.listen(sock_name))
        received = []

        def _on_conn():
            client = server.nextPendingConnection()
            if client:
                if client.bytesAvailable() > 0 or client.waitForReadyRead(300):
                    received.append(client.readAll().data().decode("utf-8", errors="ignore"))
                client.disconnectFromServer()

        server.newConnection.connect(_on_conn)
        try:
            import threading
            import time

            signaled = []

            def _caller():
                time.sleep(0.02)
                signaled.extend(stop_all_apps([
                    {"id": "fake_running_app", "socket": sock_name},
                    {"id": "fake_idle_app", "socket": f"NonExistent_Socket_{os.getpid()}"},
                ]))

            t = threading.Thread(target=_caller, daemon=True)
            t.start()
            for _ in range(50):
                self._app.processEvents()
                if not t.is_alive() and received:
                    break
                time.sleep(0.02)
            t.join(timeout=1.0)
            self._app.processEvents()

            self.assertEqual(signaled, ["fake_running_app"])
            self.assertTrue(any("QUIT" in msg for msg in received))
        finally:
            server.close()
            QLocalServer.removeServer(sock_name)

    def test_widget_stop_all_button_and_hotkey_toggle(self):
        widget = QuickLauncherWidget()
        try:
            self.assertTrue(hasattr(widget, "btn_stop_all"))
            self.assertFalse(widget.is_expanded)
            widget.toggle_panel_from_hotkey()
            self.assertTrue(widget.is_expanded)
            widget.toggle_panel_from_hotkey()
            self.assertFalse(widget.is_expanded)
        finally:
            widget.status_timer.stop()
            widget.auto_hide_timer.stop()
            widget.close()


if __name__ == "__main__":
    unittest.main()
