import ctypes
import os
from ctypes import c_int32, c_uint8, c_void_p, POINTER, Structure
from typing import Optional, Tuple


class SS_Rect(Structure):
    _fields_ = [
        ("left", c_int32),
        ("top", c_int32),
        ("right", c_int32),
        ("bottom", c_int32),
    ]


class SS_Frame(Structure):
    _fields_ = [
        ("pixels", POINTER(c_uint8)),
        ("width", c_int32),
        ("height", c_int32),
        ("stride", c_int32),
    ]


class ScreenSnapperDLL:
    def __init__(self, dll_path: Optional[str] = None) -> None:
        if dll_path is None:
            # Try local dev location and packaged location
            candidates = [
                os.path.join(os.path.dirname(__file__), "..", "..", "native", "build", "Release", "screensnapper.dll"),
                os.path.join(os.path.dirname(__file__), "screensnapper.dll"),
                os.path.join(os.getcwd(), "screensnapper.dll"),
            ]
            for path in candidates:
                abs_path = os.path.abspath(path)
                if os.path.exists(abs_path):
                    dll_path = abs_path
                    break
        if dll_path is None or not os.path.exists(dll_path):
            raise FileNotFoundError("screensnapper.dll not found. Build native DLL first.")

        self.lib = ctypes.WinDLL(dll_path)

        self.lib.ss_create.argtypes = [c_int32]
        self.lib.ss_create.restype = c_void_p
        self.lib.ss_destroy.argtypes = [c_void_p]
        self.lib.ss_get_screen_size.argtypes = [c_void_p, ctypes.POINTER(c_int32), ctypes.POINTER(c_int32)]
        self.lib.ss_get_screen_size.restype = c_int32
        self.lib.ss_capture_full.argtypes = [c_void_p, ctypes.POINTER(SS_Frame)]
        self.lib.ss_capture_full.restype = c_int32
        self.lib.ss_capture_region.argtypes = [c_void_p, SS_Rect, ctypes.POINTER(SS_Frame)]
        self.lib.ss_capture_region.restype = c_int32
        self.lib.ss_free_frame.argtypes = [ctypes.POINTER(SS_Frame)]

        self.handle = self.lib.ss_create(0)
        if not self.handle:
            raise RuntimeError("Failed to create capture handle")

    def get_screen_size(self) -> Tuple[int, int]:
        w = c_int32()
        h = c_int32()
        ok = self.lib.ss_get_screen_size(self.handle, ctypes.byref(w), ctypes.byref(h))
        if not ok:
            raise RuntimeError("Failed to query screen size")
        return w.value, h.value

    def capture_full(self) -> bytes:
        frame = SS_Frame()
        ok = self.lib.ss_capture_full(self.handle, ctypes.byref(frame))
        if not ok:
            raise RuntimeError("Capture failed")
        try:
            size = frame.stride * frame.height
            buf = ctypes.string_at(frame.pixels, size)
            return buf
        finally:
            self.lib.ss_free_frame(ctypes.byref(frame))

    def capture_region(self, left: int, top: int, right: int, bottom: int) -> Tuple[bytes, int, int, int]:
        frame = SS_Frame()
        rect = SS_Rect(left, top, right, bottom)
        ok = self.lib.ss_capture_region(self.handle, rect, ctypes.byref(frame))
        if not ok:
            raise RuntimeError("Capture region failed")
        try:
            size = frame.stride * frame.height
            buf = ctypes.string_at(frame.pixels, size)
            return buf, frame.width, frame.height, frame.stride
        finally:
            self.lib.ss_free_frame(ctypes.byref(frame))

    def close(self) -> None:
        if self.handle:
            self.lib.ss_destroy(self.handle)
            self.handle = None



