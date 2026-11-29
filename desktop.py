import re
import shutil
import sys
import tkinter as tk
from pathlib import Path
from queue import Empty, SimpleQueue
from threading import Thread
from tkinter import filedialog, messagebox, ttk

from yt_dlp import YoutubeDL

from utils import consultar_video, validar_url


BG = "#12191d"
FIELD = "#222e34"
TEXT = "#f1f5ee"
MUTED = "#b0c2c2"
ACCENT = "#b9ed90"
AUTO = "Melhor qualidade disponível"
VIDEO_AUDIO = "Vídeo + áudio"
VIDEO_ONLY = "Só vídeo"
AUDIO_ONLY = "Só áudio"


class Desktop:
    def __init__(self, root):
        self.root = root
        self.events = SimpleQueue()
        self.formats = []
        self.primary_formats = []
        self.audio_formats = []
        self.loaded_url = ""
        self.busy = False
        downloads = Path.home() / "Downloads"
        self.folder = tk.StringVar(value=str(downloads if downloads.is_dir() else Path.home()))
        self.url = tk.StringVar()
        self.title = tk.StringVar(value="Nenhum vídeo carregado")
        self.status = tk.StringVar(value="Cole um link do YouTube para começar.")

        root.title("YTDPY · YouTube Downloader")
        root.geometry("760x620")
        root.minsize(650, 600)
        root.configure(bg=BG)
        style = ttk.Style(root)
        style.theme_use("clam")
        style.configure(".", background=BG, foreground=TEXT, font=("TkDefaultFont", 11))
        style.configure("TButton", padding=(14, 9), background=FIELD, borderwidth=0)
        style.map("TButton", background=[("active", "#304047")])
        style.configure("Accent.TButton", background=ACCENT, foreground=BG)
        style.map("Accent.TButton", background=[("disabled", FIELD), ("active", "#d5f6bb")],
                  foreground=[("disabled", MUTED)])
        style.configure("TCombobox", padding=6)
        style.map("TCombobox", fieldbackground=[("readonly", FIELD)],
                  foreground=[("readonly", TEXT)])
        style.configure("Horizontal.TProgressbar", background=ACCENT, troughcolor=FIELD)

        panel = ttk.Frame(root, padding=(32, 24))
        panel.pack(fill="both", expand=True)
        panel.columnconfigure(0, weight=1)
        panel.columnconfigure(1, weight=1)
        ttk.Label(panel, text="YTDPY", foreground=ACCENT,
                  font=("TkFixedFont", 12, "bold")).grid(row=0, columnspan=2, sticky="w")
        ttk.Label(panel, text="Baixar do YouTube", font=("TkHeadingFont", 25, "bold")
                  ).grid(row=1, columnspan=2, sticky="w", pady=(4, 18))

        self.label(panel, "Link do vídeo", 2)
        self.url_entry, self.load_button = self.entry_row(panel, self.url, "Buscar", self.load, 3)
        self.url_entry.bind("<Return>", lambda _event: self.load())
        self.url.trace_add("write", lambda *_args: self.refresh_controls())
        title = ttk.Label(panel, textvariable=self.title, font=("TkHeadingFont", 12, "bold"),
                          wraplength=540)
        title.grid(row=4, columnspan=2, sticky="ew", pady=(15, 15))
        title.bind("<Configure>", lambda event: title.configure(wraplength=event.width))
        self.label(panel, "Tipo de download", 5)
        self.mode = ttk.Combobox(panel, state="readonly", values=[VIDEO_AUDIO, VIDEO_ONLY, AUDIO_ONLY])
        self.mode.current(0)
        self.mode.grid(row=6, columnspan=2, sticky="ew", pady=(0, 12))
        self.mode.bind("<<ComboboxSelected>>", lambda _event: self.update_formats())

        self.label(panel, "Qualidade / formato", 7)
        self.label(panel, "Faixa de áudio", 7, 1)
        self.video = ttk.Combobox(panel, state="disabled", values=[AUTO])
        self.audio = ttk.Combobox(panel, state="disabled", values=[AUTO])
        self.video.current(0)
        self.audio.current(0)
        self.video.grid(row=8, column=0, sticky="ew", padx=(0, 8))
        self.audio.grid(row=8, column=1, sticky="ew")
        self.video.bind("<<ComboboxSelected>>", lambda _event: self.refresh_controls())

        self.label(panel, "Salvar em", 9, top=16)
        self.folder_entry, self.folder_button = self.entry_row(
            panel, self.folder, "Escolher pasta", self.choose_folder, 10
        )
        self.progress = ttk.Progressbar(panel)
        self.progress.grid(row=11, columnspan=2, sticky="ew", pady=(18, 8))
        ttk.Label(panel, textvariable=self.status, foreground=MUTED, wraplength=400
                  ).grid(row=12, column=0, sticky="w")
        self.download_button = ttk.Button(panel, text="Baixar", style="Accent.TButton",
                                          command=self.download, state="disabled")
        self.download_button.grid(row=12, column=1, sticky="e")
        root.protocol("WM_DELETE_WINDOW", self.close)
        self.url_entry.focus_set()
        root.after(80, self.poll)

    def label(self, panel, text, row, column=0, top=0):
        ttk.Label(panel, text=text, foreground=MUTED).grid(
            row=row, column=column, sticky="w", pady=(top, 5)
        )

    def entry_row(self, panel, variable, text, command, row):
        frame = ttk.Frame(panel)
        frame.grid(row=row, columnspan=2, sticky="ew")
        entry = tk.Entry(frame, textvariable=variable, bg=FIELD, fg=TEXT,
                         insertbackground=TEXT, disabledbackground=FIELD,
                         disabledforeground=MUTED, relief="flat", font=("TkDefaultFont", 11),
                         highlightthickness=1, highlightbackground=FIELD, highlightcolor=ACCENT)
        entry.pack(side="left", fill="both", expand=True, padx=(0, 8), ipady=5)
        button = ttk.Button(frame, text=text, command=command)
        button.pack(side="right")
        return entry, button

    def choose_folder(self):
        chosen = filedialog.askdirectory(initialdir=self.folder.get(), parent=self.root)
        if chosen:
            self.folder.set(chosen)

    def close(self):
        if not self.busy or messagebox.askyesno(
            "Encerrar YTDPY", "Uma operação está em andamento. Encerrar agora?", parent=self.root
        ):
            self.root.destroy()

    def selected(self):
        index = self.video.current()
        return self.primary_formats[index - 1] if index > 0 else None

    def refresh_controls(self):
        state = "disabled" if self.busy else "normal"
        for widget in (self.url_entry, self.load_button, self.folder_entry, self.folder_button):
            widget.configure(state=state)
        ready = not self.busy and bool(self.loaded_url) and self.url.get().strip() == self.loaded_url
        self.mode.configure(state="disabled" if self.busy else "readonly")
        available = ready and bool(self.primary_formats)
        self.download_button.configure(state="normal" if available else "disabled")
        self.video.configure(state="readonly" if available else "disabled")
        selected = self.selected()
        separate = (
            available and self.mode.get() == VIDEO_AUDIO and bool(self.audio_formats)
            and (selected is None or selected["type"] == "Apenas Vídeo")
        )
        self.audio.configure(state="readonly" if separate else "disabled")

    def start(self, action, callback, status):
        self.busy = True
        self.status.set(status)
        self.progress.configure(value=0)
        self.refresh_controls()

        def run():
            try:
                self.events.put((callback, action()))
            except Exception as error:
                self.events.put((self.failed, str(error)))

        Thread(target=run, daemon=True).start()

    def poll(self):
        try:
            while True:
                callback, result = self.events.get_nowait()
                callback(result)
        except Empty:
            pass
        self.root.after(80, self.poll)

    def failed(self, error):
        self.busy = False
        self.status.set("A operação falhou.")
        self.refresh_controls()
        clean = re.sub(r"\x1b\[[0-9;]*m", "", error)
        messagebox.showerror("YTDPY", clean, parent=self.root)

    def load(self):
        if self.busy:
            return
        url = self.url.get().strip()
        if not validar_url(url):
            self.status.set("Use um link válido de youtube.com ou youtu.be.")
            self.url_entry.focus_set()
            return
        self.loaded_url = ""
        self.title.set("Buscando vídeo…")
        self.start(lambda: consultar_video(url), lambda result: self.loaded(url, result),
                   "Consultando formatos…")

    def loaded(self, url, result):
        info, self.formats = result
        self.busy = False
        self.title.set(info.get("title") or "Vídeo sem título")
        self.loaded_url = url if self.formats else ""
        self.update_formats()

    def update_formats(self):
        mode = self.mode.get()
        self.audio_formats = [f for f in self.formats if f["type"] == "Apenas Áudio"]
        videos = [f for f in self.formats if f["type"] == "Apenas Vídeo"]
        combined = [f for f in self.formats if f["type"] == VIDEO_AUDIO]
        if mode == VIDEO_AUDIO:
            self.primary_formats = combined + (videos if self.audio_formats else [])
        elif mode == VIDEO_ONLY:
            self.primary_formats = videos
        else:
            self.primary_formats = self.audio_formats
        self.video.configure(values=[AUTO, *(self.describe(f) for f in self.primary_formats)])
        self.audio.configure(values=[AUTO, *(self.describe(f) for f in self.audio_formats)])
        self.video.current(0)
        self.audio.current(0)
        if self.loaded_url:
            self.status.set(
                "Escolha a qualidade e baixe." if self.primary_formats
                else "Nenhum formato disponível para esse tipo de download."
            )
        elif self.formats == [] and self.title.get() != "Nenhum vídeo carregado":
            self.status.set("Nenhum formato disponível.")
        self.refresh_controls()

    def format_selector(self, ffmpeg):
        mode = self.mode.get()
        selected = self.selected()
        if mode != VIDEO_AUDIO:
            return selected["format_id"] if selected else {
                VIDEO_ONLY: "bestvideo", AUDIO_ONLY: "bestaudio"
            }[mode]
        if selected and selected["type"] == VIDEO_AUDIO:
            return selected["format_id"]

        audio_index = self.audio.current()
        if not ffmpeg:
            if not selected and audio_index == 0 and any(
                f["type"] == VIDEO_AUDIO for f in self.primary_formats
            ):
                return "best"
            raise ValueError("Instale o FFmpeg para juntar vídeo e áudio separados.")

        audio = self.audio_formats[audio_index - 1]["format_id"] if audio_index > 0 else "bestaudio"
        if selected:
            return f'{selected["format_id"]}+{audio}'
        if audio_index > 0:
            return f"bestvideo+{audio}"
        return "bestvideo+bestaudio/best"

    @staticmethod
    def describe(fmt):
        return f'{fmt["format_id"]} · {fmt["ext"]} · {fmt["resolution"]} · {fmt["type"]} · {fmt["size"]}'

    def download(self):
        folder = Path(self.folder.get().strip()).expanduser()
        if not self.folder.get().strip() or not folder.is_dir():
            self.status.set("Escolha uma pasta de destino existente.")
            return
        try:
            selector = self.format_selector(shutil.which("ffmpeg"))
        except ValueError as error:
            self.status.set(str(error))
            return
        url = self.loaded_url
        options = {
            "format": selector,
            "outtmpl": str(folder.resolve()).replace("%", "%%") + "/%(title)s [%(id)s].%(ext)s",
            "noplaylist": True,
            "quiet": True,
            "noprogress": True,
            "progress_hooks": [self.report_progress],
        }
        self.start(lambda: self.save(url, options), self.finished, "Iniciando download…")

    @staticmethod
    def save(url, options):
        with YoutubeDL(options) as downloader:
            if downloader.download([url]):
                raise RuntimeError("O yt-dlp não concluiu o download.")

    def report_progress(self, event):
        total = event.get("total_bytes") or event.get("total_bytes_estimate")
        if event["status"] == "downloading" and total:
            percent = min(100, event.get("downloaded_bytes", 0) * 100 / total)
            self.events.put((self.show_progress, percent))
        elif event["status"] == "finished":
            self.events.put((self.show_progress, None))

    def show_progress(self, percent):
        if percent is None:
            self.status.set("Processando arquivos…")
        else:
            self.progress.configure(value=percent)
            self.status.set(f"Baixando… {percent:.0f}%")

    def finished(self, _result):
        self.busy = False
        self.progress.configure(value=100)
        self.status.set("Download concluído.")
        self.refresh_controls()


if __name__ == "__main__":
    root = tk.Tk()
    app = Desktop(root)
    if "--smoke-test" in sys.argv:
        root.update()
        url = "https://youtu.be/example"
        app.url.set(url)
        formats = [
            dict(format_id=fmt, ext="mp4", resolution="720p", type=kind, size="N/A")
            for fmt, kind in [("18", VIDEO_AUDIO), ("136", "Apenas Vídeo"), ("140", "Apenas Áudio")]
        ]
        app.loaded(url, ({"title": "Exemplo"}, formats))
        assert app.mode.get() == VIDEO_AUDIO
        assert app.format_selector(False) == "best"
        app.video.current(1)
        assert app.format_selector(False) == "18"
        app.video.current(2)
        app.refresh_controls()
        assert str(app.audio.cget("state")) == "readonly"
        app.audio.current(1)
        assert app.format_selector(True) == "136+140"
        try:
            app.format_selector(False)
        except ValueError:
            pass
        else:
            raise AssertionError("Vídeo e áudio separados exigem FFmpeg")
        app.mode.set(AUDIO_ONLY)
        app.update_formats()
        assert app.format_selector(False) == "bestaudio"
        app.mode.set(VIDEO_ONLY)
        app.update_formats()
        assert app.format_selector(False) == "bestvideo"
        root.destroy()
    else:
        root.mainloop()
