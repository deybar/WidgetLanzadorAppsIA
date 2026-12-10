"""
Atajo Global Nativo de Windows (sin dependencias externas) mediante RegisterHotKey
y QAbstractNativeEventFilter para invocar/plegar el Lanzador Suite IA Local.
"""

import os
import ctypes
from typing import Callable, Optional, Tuple
from PyQt6.QtCore import QAbstractNativeEventFilter

HOTKEY_PRESETS = [
    "Ctrl+Alt+Space",
    "Ctrl+Alt+L",
    "Ctrl+Shift+Space",
    "Desactivado",
]

WM_HOTKEY = 0x0312
MOD_ALT = 0x0001
MOD_CONTROL = 0x0002
MOD_SHIFT = 0x0004
MOD_WIN = 0x0008
MOD_NOREPEAT = 0x4000

_MODIFIER_MAP = {
    "ctrl": MOD_CONTROL,
    "control": MOD_CONTROL,
    "alt": MOD_ALT,
    "shift": MOD_SHIFT,
    "win": MOD_WIN,
    "cmd": MOD_WIN,
    "super": MOD_WIN,
}

_SPECIAL_VK = {
    "space": 0x20,
    "tab": 0x09,
    "enter": 0x0D,
    "return": 0x0D,
    "esc": 0x1B,
    "escape": 0x1B,
}


def parse_hotkey_spec(spec: str) -> Optional[Tuple[int, int]]:
    """
    Convierte una cadena legible (ej. 'Ctrl+Alt+Space') en (modifiers, vk_code) para RegisterHotKey.
    Retorna None si está desactivado o es inválido.
    """
    raw = (spec or "").strip()
    if not raw or raw.lower() in ("desactivado", "disabled", "none", "off"):
        return None

    parts = [p.strip().lower() for p in raw.split("+") if p.strip()]
    if len(parts) < 2:
        return None

    mods = 0
    vk: Optional[int] = None
    for part in parts:
        if part in _MODIFIER_MAP:
            mods |= _MODIFIER_MAP[part]
        elif part in _SPECIAL_VK:
            vk = _SPECIAL_VK[part]
        elif len(part) == 1 and part.isalnum():
            vk = ord(part.upper())
        elif part.startswith("f") and part[1:].isdigit():
            f_num = int(part[1:])
            if 1 <= f_num <= 24:
                vk = 0x70 + (f_num - 1)
            else:
                return None
        else:
            return None

    if mods == 0 or vk is None:
        return None
    return (mods | MOD_NOREPEAT, vk)


class WindowsGlobalHotkey(QAbstractNativeEventFilter):
    """Registra un hotkey global nativo de Windows y lo enruta a on_triggered."""

    def __init__(
        self,
        app,
        on_triggered: Callable[[], None],
        hotkey_id: int = 0x5A11,
    ):
        super().__init__()
        self.app = app
        self.on_triggered = on_triggered
        self.hotkey_id = int(hotkey_id)
        self.current_spec = "Desactivado"
        self.is_registered = False
        self._filter_installed = False

    def register(self, spec: str) -> bool:
        self.unregister()
        self.current_spec = (spec or "Desactivado").strip()
        if os.name != "nt":
            return False

        parsed = parse_hotkey_spec(self.current_spec)
        if parsed is None:
            return False

        mods, vk = parsed
        try:
            user32 = ctypes.windll.user32
            ok = bool(user32.RegisterHotKey(None, self.hotkey_id, mods, vk))
            if not ok:
                return False
            if self.app is not None and not self._filter_installed:
                self.app.installNativeEventFilter(self)
                self._filter_installed = True
            self.is_registered = True
            return True
        except Exception:
            self.is_registered = False
            return False

    def unregister(self):
        if os.name == "nt" and self.is_registered:
            try:
                ctypes.windll.user32.UnregisterHotKey(None, self.hotkey_id)
            except Exception:
                pass
        self.is_registered = False
        if self.app is not None and self._filter_installed:
            try:
                self.app.removeNativeEventFilter(self)
            except Exception:
                pass
            self._filter_installed = False

    def nativeEventFilter(self, eventType, message):
        if not self.is_registered or os.name != "nt":
            return False, 0
        try:
            if bytes(eventType) == b"windows_generic_MSG" and message is not None:
                from ctypes import wintypes
                msg = wintypes.MSG.from_address(int(message))
                if msg.message == WM_HOTKEY and int(msg.wParam) == self.hotkey_id:
                    if callable(self.on_triggered):
                        self.on_triggered()
                    return True, 0
        except Exception:
            pass
        return False, 0
