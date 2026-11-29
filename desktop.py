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
SILENT = "Sem faixa adicional"


class Desktop:
    def __init__(self, root):
        self.root = root
        self.events = SimpleQueue()
        self.formats = []
        self.loaded_url = ""
        self.busy = False
        downloads = Path.home() / "Downloads"
        self.folder = tk.StringVar(value=str(downloads if downloads.is_dir() else Path.home()))
        self.url = tk.StringVar()
        self.title = tk.StringVar(value="Nenhum vídeo carregado")
        self.status = tk.StringVar(value="Cole um link do YouTube para começar.")

        root.title("YTDPY · YouTube Downloader")
        root.geometry("720x540")
        root.minsize(620, 540)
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
        self.label(panel, "Formato principal", 5)
        self.label(panel, "Faixa de áudio", 5, 1)
        self.video = ttk.Combobox(panel, state="disabled", values=[AUTO])
        self.audio = ttk.Combobox(panel, state="disabled", values=[AUTO, SILENT])
        self.video.current(0)
        self.audio.current(0)
        self.video.grid(row=6, column=0, sticky="ew", padx=(0, 8))
        self.audio.grid(row=6, column=1, sticky="ew")
        self.video.bind("<<ComboboxSelected>>", lambda _event: self.refresh_controls())

        self.label(panel, "Salvar em", 7, top=16)
        self.folder_entry, self.folder_button = self.entry_row(
            panel, self.folder, "Escolher pasta", self.choose_folder, 8
        )
        self.progress = ttk.Progressbar(panel)
        self.progress.grid(row=9, columnspan=2, sticky="ew", pady=(18, 8))
        ttk.Label(panel, textvariable=self.status, foreground=MUTED, wraplength=400
                  ).grid(row=10, column=0, sticky="w")
        self.download_button = ttk.Button(panel, text="Baixar", style="Accent.TButton",
                                          command=self.download, state="disabled")
        self.download_button.grid(row=10, column=1, sticky="e")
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
        return self.formats[index - 1] if index > 0 else None

    def refresh_controls(self):
        state = "disabled" if self.busy else "normal"
        for widget in (self.url_entry, self.load_button, self.folder_entry, self.folder_button):
            widget.configure(state=state)
        ready = not self.busy and bool(self.loaded_url) and self.url.get().strip() == self.loaded_url
        self.download_button.configure(state="normal" if ready else "disabled")
        self.video.configure(state="readonly" if ready else "disabled")
        selected = self.selected()
        separate = ready and selected and selected["type"] == "Apenas Vídeo"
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
        self.audio_formats = [f for f in self.formats if f["type"] == "Apenas Áudio"]
        self.video.configure(values=[AUTO, *(self.describe(f) for f in self.formats)])
        self.audio.configure(values=[AUTO, SILENT, *(self.describe(f) for f in self.audio_formats)])
        self.video.current(0)
        self.audio.current(0)
        self.status.set("Escolha o formato e baixe." if self.formats else "Nenhum formato disponível.")
        self.refresh_controls()

    @staticmethod
    def describe(fmt):
        return f'{fmt["format_id"]} · {fmt["ext"]} · {fmt["resolution"]} · {fmt["type"]} · {fmt["size"]}'

    def download(self):
        folder = Path(self.folder.get().strip()).expanduser()
        if not self.folder.get().strip() or not folder.is_dir():
            self.status.set("Escolha uma pasta de destino existente.")
            return
        ffmpeg = shutil.which("ffmpeg")
        selected = self.selected()
        selector = "bestvideo*+bestaudio/best" if ffmpeg else "best"
        if selected:
            selector = selected["format_id"]
            audio = self.audio.current()
            if selected["type"] == "Apenas Vídeo" and audio != 1:
                if not ffmpeg:
                    self.status.set("Instale o FFmpeg ou selecione “Sem faixa adicional”.")
                    return
                selector += "+" + (self.audio_formats[audio - 2]["format_id"] if audio > 1 else "bestaudio")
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
        app.loaded("https://youtu.be/example", ({"title": "Exemplo"}, []))
        root.destroy()
    else:
        root.mainloop()
