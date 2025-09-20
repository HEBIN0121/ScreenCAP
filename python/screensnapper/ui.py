import os
import threading
import tkinter as tk
from tkinter import filedialog, messagebox

from .recorder import Recorder
from .recorder_gdigrab import RecorderGDIGrab


def default_ffmpeg_path() -> str:
    candidates = [
        os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "third_party", "ffmpeg", "bin", "ffmpeg.exe")),
        os.path.abspath(os.path.join(os.path.dirname(__file__), "ffmpeg.exe")),
        "ffmpeg",
    ]
    for p in candidates:
        if os.path.exists(p) or p == "ffmpeg":
            return p
    return "ffmpeg"


class App(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Screen Recorder")
        self.geometry("520x300")
        self.resizable(True, True)
        # Make grid responsive
        for c in range(4):
            self.grid_columnconfigure(c, weight=1, uniform="col")
        for r in range(10):
            self.grid_rowconfigure(r, weight=0)
        self.grid_rowconfigure(9, weight=1)

        self.output_path_var = tk.StringVar(value=os.path.abspath("output.mp4"))
        self.fps_var = tk.IntVar(value=20)
        self.left_var = tk.IntVar(value=0)
        self.top_var = tk.IntVar(value=0)
        self.right_var = tk.IntVar(value=0)
        self.bottom_var = tk.IntVar(value=0)
        self.fullscreen_var = tk.BooleanVar(value=True)
        self.container_var = tk.StringVar(value="mkv")
        self.cursor_var = tk.BooleanVar(value=True)
        self.ffmpeg_path = default_ffmpeg_path()

        self.recorder = None  # type: ignore
        self.worker = None  # type: ignore

        self._build_ui()
        # simple mode: no device scanning

    def _build_ui(self) -> None:
        row = 0
        tk.Label(self, text="Output:").grid(row=row, column=0, sticky="e", padx=8, pady=6)
        tk.Entry(self, textvariable=self.output_path_var).grid(row=row, column=1, columnspan=2, sticky="nsew")
        tk.Button(self, text="Browse", command=self._browse).grid(row=row, column=3, padx=6, sticky="ew")
        row += 1

        tk.Label(self, text="FPS:").grid(row=row, column=0, sticky="e", padx=8, pady=6)
        tk.Entry(self, textvariable=self.fps_var).grid(row=row, column=1, sticky="w")
        row += 1

        tk.Checkbutton(self, text="Full screen", variable=self.fullscreen_var, command=self._toggle_fullscreen).grid(row=row, column=0, columnspan=2, sticky="w", padx=8, pady=6)
        row += 1

        tk.Label(self, text="Left,Top,Right,Bottom:").grid(row=row, column=0, sticky="e", padx=8)
        tk.Entry(self, textvariable=self.left_var).grid(row=row, column=1, sticky="ew")
        tk.Entry(self, textvariable=self.top_var).grid(row=row, column=2, sticky="ew")
        row += 1
        tk.Entry(self, textvariable=self.right_var).grid(row=row-1, column=1, sticky="e", padx=(120,0))
        tk.Entry(self, textvariable=self.bottom_var).grid(row=row-1, column=2, sticky="e", padx=(70,0))

        row += 1
        tk.Button(self, text="Start", command=self.start_recording).grid(row=row, column=1, pady=12, sticky="ew")
        tk.Button(self, text="Stop", command=self.stop_recording).grid(row=row, column=2, pady=12, sticky="ew")

        row += 1
        tk.Label(self, text="Container:").grid(row=row, column=0, sticky="e", padx=8)
        tk.OptionMenu(self, self.container_var, "mkv", "mp4").grid(row=row, column=1, sticky="ew")
        tk.Checkbutton(self, text="Show cursor", variable=self.cursor_var).grid(row=row, column=2, sticky="w")
        # simple mode: no audio device selectors

    def _browse(self) -> None:
        path = filedialog.asksaveasfilename(defaultextension=".mp4", filetypes=[["MP4", ".mp4"], ["MKV", ".mkv"], ["All", ".*"]])
        if path:
            self.output_path_var.set(path)

    def _toggle_fullscreen(self) -> None:
        enabled = self.fullscreen_var.get()
        state = "disabled" if enabled else "normal"
        for var in [self.left_var, self.top_var, self.right_var, self.bottom_var]:
            # Inputs remain but user understands state from checkbox
            pass

    def start_recording(self) -> None:
        if self.recorder is not None:
            return
        fps = max(1, int(self.fps_var.get()))
        region = None
        if not self.fullscreen_var.get():
            left = int(self.left_var.get())
            top = int(self.top_var.get())
            right = int(self.right_var.get())
            bottom = int(self.bottom_var.get())
            if right <= left or bottom <= top:
                messagebox.showerror("Error", "Invalid region coordinates")
                return
            region = (left, top, right, bottom)
        # Ensure output directory exists
        try:
            import os
            out_path = self.output_path_var.get()
            out_dir = os.path.dirname(out_path)
            if out_dir and not os.path.exists(out_dir):
                os.makedirs(out_dir, exist_ok=True)
        except Exception:
            pass

        # Prefer gdigrab backend (no native DLL). Fall back to DLL backend if needed.
        try:
            self.recorder = RecorderGDIGrab(
                self.output_path_var.get(),
                fps=fps,
                region=region,
                ffmpeg_path=self.ffmpeg_path,
                container=self.container_var.get() or "mkv",
                show_cursor=self.cursor_var.get(),
            )
        except Exception:
            try:
                self.recorder = Recorder(self.ffmpeg_path, self.output_path_var.get(), fps=fps, region=region)
            except Exception as e:
                self.recorder = None
                messagebox.showerror("Error", f"Failed to init recorder: {e}")
                return

    # simple mode: no device helpers

        def worker():
            try:
                # Record until stopped; here we run a long loop with sleep
                self.recorder.start()
                while self.recorder is not None:
                    time_slice = 0.2
                    self.recorder.record_for(time_slice)
            except Exception as e:
                messagebox.showerror("Error", f"Recording error: {e}")
            finally:
                # ensure resources closed
                if self.recorder:
                    self.recorder.stop()

        self.worker = threading.Thread(target=worker, daemon=True)
        self.worker.start()

    def stop_recording(self) -> None:
        if self.recorder is None:
            return
        rec = self.recorder
        self.recorder = None
        try:
            rec.stop()
        finally:
            self.worker = None



