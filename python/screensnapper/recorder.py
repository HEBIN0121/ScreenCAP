import subprocess
import sys
import time
import os
from typing import Optional, Tuple

from .capture import ScreenSnapperDLL


class Recorder:
    def __init__(self, ffmpeg_path: str, output_path: str, fps: int = 20, region: Optional[Tuple[int, int, int, int]] = None) -> None:
        self.ffmpeg_path = ffmpeg_path
        self.output_path = output_path
        self.fps = max(1, int(fps))
        self.region = region  # (left, top, right, bottom) or None for full screen
        self._proc: Optional[subprocess.Popen] = None
        self._snap = ScreenSnapperDLL()

        if self.region is None:
            w, h = self._snap.get_screen_size()
            self.width, self.height, self.stride = w, h, w * 4
        else:
            left, top, right, bottom = self.region
            _, w, h, stride = self._snap.capture_region(left, top, right, bottom)
            self.width, self.height, self.stride = w, h, stride

    def _start_ffmpeg(self) -> None:
        pix_fmt = "bgra"
        cmd = [
            self.ffmpeg_path,
            "-y",
            "-f", "rawvideo",
            "-pix_fmt", pix_fmt,
            "-s", f"{self.width}x{self.height}",
            "-r", str(self.fps),
            "-i", "-",
            "-an",
            "-c:v", "libx264",
            "-preset", "veryfast",
            "-pix_fmt", "yuv420p",
            self.output_path,
        ]
        si = None
        if os.name == "nt":
            si = subprocess.STARTUPINFO()
            si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        self._proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, startupinfo=si)

    def start(self) -> None:
        if self._proc is not None:
            return
        self._start_ffmpeg()

    def record_for(self, seconds: float) -> None:
        self.start()
        assert self._proc and self._proc.stdin
        frame_interval = 1.0 / self.fps
        end_time = time.time() + seconds
        while time.time() < end_time:
            start_t = time.time()
            if self.region is None:
                buf = self._snap.capture_full()
            else:
                left, top, right, bottom = self.region
                buf, _, _, _ = self._snap.capture_region(left, top, right, bottom)
            self._proc.stdin.write(buf)
            self._proc.stdin.flush()
            elapsed = time.time() - start_t
            sleep_time = frame_interval - elapsed
            if sleep_time > 0:
                time.sleep(sleep_time)

    def stop(self) -> None:
        if self._proc:
            if self._proc.stdin:
                try:
                    self._proc.stdin.close()
                except Exception:
                    pass
            try:
                self._proc.wait(timeout=5)
            except Exception:
                self._proc.kill()
            self._proc = None
        if self._snap:
            self._snap.close()
            self._snap = None  # type: ignore


