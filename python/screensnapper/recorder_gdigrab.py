import os
import subprocess
import time
from typing import Optional, Tuple


def default_ffmpeg_path() -> str:
    # 1) Try imageio-ffmpeg (auto-downloads a static ffmpeg on first use)
    try:
        import imageio_ffmpeg  # type: ignore

        exe = imageio_ffmpeg.get_ffmpeg_exe()
        if exe and os.path.exists(exe):
            return exe
    except Exception:
        pass

    # 2) Try project-local third_party or current folder
    candidates = [
        os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "third_party", "ffmpeg", "bin", "ffmpeg.exe")),
        os.path.abspath(os.path.join(os.path.dirname(__file__), "ffmpeg.exe")),
        "ffmpeg",
    ]
    for p in candidates:
        if os.path.exists(p) or p == "ffmpeg":
            return p
    return "ffmpeg"


class RecorderGDIGrab:
    def __init__(self, output_path: str, fps: int = 20, region: Optional[Tuple[int, int, int, int]] = None, ffmpeg_path: Optional[str] = None, container: str = "mkv", mic_device: Optional[str] = None, sys_device: Optional[str] = None, show_cursor: bool = True) -> None:
        self.output_path = output_path
        self.fps = max(1, int(fps))
        self.region = region
        self.ffmpeg_path = ffmpeg_path or default_ffmpeg_path()
        self._proc: Optional[subprocess.Popen] = None
        self.container = container.lower()
        self.mic_device = mic_device
        self.sys_device = sys_device
        self.show_cursor = show_cursor

    def _build_cmd(self) -> list[str]:
        cmd: list[str] = [
            self.ffmpeg_path,
            "-y",
            "-f", "gdigrab",
            "-framerate", str(self.fps),
        ]
        if self.region is not None:
            left, top, right, bottom = self.region
            width = max(1, right - left)
            height = max(1, bottom - top)
            cmd += [
                "-offset_x", str(left),
                "-offset_y", str(top),
                "-video_size", f"{width}x{height}",
            ]
        if self.show_cursor is False:
            cmd += ["-draw_mouse", "0"]
        cmd += [
            "-i", "desktop",
            "-an",
            "-c:v", "libx264",
            "-preset", "veryfast",
            "-pix_fmt", "yuv420p",
            "-movflags", "+faststart",
        ]

        # add audio inputs (dshow)
        audio_inputs: list[str] = []
        audio_maps: list[str] = []
        if self.mic_device:
            audio_inputs += [
                "-f", "dshow", "-i", f"audio={self.mic_device}",
            ]
            audio_maps.append("[1:a]")
        if self.sys_device:
            audio_inputs += [
                "-f", "dshow", "-i", f"audio={self.sys_device}",
            ]
            audio_maps.append("[2:a]" if self.mic_device else "[1:a]")

        cmd += audio_inputs

        # If both mic and system are present, mix them
        if len(audio_maps) == 2:
            cmd += [
                "-filter_complex", f"{audio_maps[0]}{audio_maps[1]}amix=inputs=2:duration=longest:dropout_transition=2[mix]",
                "-map", "0:v:0",
                "-map", "[mix]",
                "-c:a", "aac",
                "-b:a", "160k",
            ]
        elif len(audio_maps) == 1:
            sel = audio_maps[0]
            cmd += [
                "-map", "0:v:0",
                "-map", sel,
                "-c:a", "aac",
                "-b:a", "160k",
            ]
        else:
            cmd += [
                "-an",
            ]

        # Output container/filename
        cmd += [
            self.output_path,
        ]
        return cmd

    def start(self) -> None:
        if self._proc is not None:
            return
        si = None
        if os.name == "nt":
            si = subprocess.STARTUPINFO()
            si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        self._proc = subprocess.Popen(self._build_cmd(), startupinfo=si, stdin=subprocess.PIPE)

    def record_for(self, seconds: float) -> None:
        if seconds is None:
            seconds = 0.2
        if self._proc is None:
            self.start()
        # ffmpeg 以独立进程录制，等待给定时间片即可
        end_time = time.time() + max(0.0, float(seconds))
        while time.time() < end_time:
            if self._proc and self._proc.poll() is not None:
                break
            time.sleep(0.05)

    def stop(self) -> None:
        if self._proc is None:
            return
        try:
            if self._proc.stdin:
                try:
                    self._proc.stdin.write(b"q")
                    self._proc.stdin.flush()
                except Exception:
                    pass
            self._proc.wait(timeout=7)
        except Exception:
            try:
                self._proc.kill()
            except Exception:
                pass
        finally:
            self._proc = None


