import subprocess
import os
from typing import Dict, List, Optional


def _default_ffmpeg() -> str:
    try:
        import imageio_ffmpeg  # type: ignore

        exe = imageio_ffmpeg.get_ffmpeg_exe()
        if exe and os.path.exists(exe):
            return exe
    except Exception:
        pass
    return "ffmpeg"


def list_dshow_devices(ffmpeg_path: Optional[str] = None) -> Dict[str, List[str]]:
    exe = ffmpeg_path or _default_ffmpeg()
    try:
        proc = subprocess.run(
            [exe, "-hide_banner", "-list_devices", "true", "-f", "dshow", "-i", "dummy"],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            check=False,
        )
        out = proc.stdout.splitlines()
    except Exception:
        out = []

    video: List[str] = []
    audio: List[str] = []
    mode = None
    for line in out:
        s = line.strip()
        if "DirectShow video devices" in s:
            mode = "video"
            continue
        if "DirectShow audio devices" in s:
            mode = "audio"
            continue
        if "Alternative name" in s:
            # ignore alternative names
            continue
        # lines like: "\"Stereo Mix (Realtek(R) Audio)\""
        if s.startswith('"') and s.endswith('"'):
            name = s.strip('"')
            if mode == "video":
                video.append(name)
            elif mode == "audio":
                audio.append(name)

    return {"video": video, "audio": audio}


