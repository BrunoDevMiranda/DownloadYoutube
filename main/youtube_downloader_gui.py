from __future__ import annotations

import os
import threading
import tkinter as tk
from tkinter import scrolledtext, ttk
from downloader_backend import BROWSER_CHOICES, DownloaderError, download_media

# Configuração de pastas baseada no seu padrão original
BASE_PATH = r"J:\tiktoke\dowloadsYoutube"
VIDEO_PATH = os.path.join(BASE_PATH, "videos")
AUDIO_PATH = os.path.join(BASE_PATH, "audio")


def append_log(message: str) -> None:
    root.after(0, lambda: _append_log(message))


def _append_log(message: str) -> None:
    log_text.insert(tk.END, message)
    log_text.see(tk.END)


def set_progress(value: float) -> None:
    root.after(0, lambda: progress_bar.configure(value=value))


def set_busy(is_busy: bool) -> None:
    state = tk.DISABLED if is_busy else tk.NORMAL
    url_entry.configure(state=state)
    btn_video.configure(state=state)
    btn_audio.configure(state=state)
    auth_check.configure(state=state)
    browser_combo.configure(state="readonly" if use_auth_var.get() and not is_busy else tk.DISABLED)


def toggle_auth() -> None:
    browser_combo.configure(state="readonly" if use_auth_var.get() else tk.DISABLED)


def start_download(media_type: str) -> None:
    url = url_entry.get().strip()
    if not url:
        append_log("❌ Digite uma URL válida do YouTube.\n")
        return

    browser = browser_var.get().strip() if use_auth_var.get() else None
    output_dir = VIDEO_PATH if media_type == "video" else AUDIO_PATH

    log_text.delete("1.0", tk.END)
    set_progress(0)
    set_busy(True)

    append_log(f"🔄 Iniciando download de {'Vídeo' if media_type == 'video' else 'Áudio'}.\n")

    thread = threading.Thread(target=download_worker, args=(url, output_dir, media_type, browser), daemon=True)
    thread.start()


def download_worker(url: str, output_dir: str, media_type: str, browser: str | None) -> None:
    try:
        download_media(url, output_dir, media_type, auth_browser=browser, log_callback=append_log,
                       progress_callback=set_progress)
    except DownloaderError as exc:
        append_log(f"🚨 {exc}\n")
    except Exception as exc:
        append_log(f"🚨 Erro inesperado: {exc}\n")
    finally:
        root.after(0, lambda: set_busy(False))


# === CONFIGURAÇÃO DA JANELA ===
root = tk.Tk()
root.title("YouTube Downloader Pro (yt-dlp)")
root.geometry("650x520")
root.resizable(False, False)

style = ttk.Style()
style.theme_use('clam')

ttk.Label(root, text="Cole a URL do YouTube abaixo:", font=("Arial", 11, "bold")).pack(pady=10)
url_entry = ttk.Entry(root, width=70, font=("Arial", 10))
url_entry.pack(pady=5)

# Autenticação
auth_frame = ttk.LabelFrame(root, text="Autenticação do YouTube")
auth_frame.pack(fill="x", padx=18, pady=10)

use_auth_var = tk.BooleanVar(value=False)
browser_var = tk.StringVar(value="Edge")

auth_check = ttk.Checkbutton(auth_frame, text="Usar sessão do navegador se o YouTube bloquear",
                             variable=use_auth_var, command=toggle_auth)
auth_check.grid(row=0, column=0, sticky="w", padx=10, pady=8)

ttk.Label(auth_frame, text="Navegador:").grid(row=0, column=1, sticky="e", padx=(10, 4))
browser_combo = ttk.Combobox(auth_frame, textvariable=browser_var, values=list(BROWSER_CHOICES.keys()),
                             state=tk.DISABLED, width=14)
browser_combo.grid(row=0, column=2, sticky="w", padx=(0, 10))

ttk.Label(auth_frame, text="Sem essa opção, o programa usa cookies.txt automaticamente. Feche o navegador ao usar a sessão.",
          foreground="gray").grid(row=1, column=0,
                                                                                                     columnspan=3,
                                                                                                     sticky="w",
                                                                                                     padx=10,
                                                                                                     pady=(0, 8))

# Botões de Ação
btn_frame = ttk.Frame(root)
btn_frame.pack(pady=10)

btn_video = ttk.Button(btn_frame, text="⬇️ Baixar Vídeo + Áudio", command=lambda: start_download("video"), width=25)
btn_video.pack(side=tk.LEFT, padx=10)

btn_audio = ttk.Button(btn_frame, text="🎧 Baixar Apenas Áudio", command=lambda: start_download("audio"), width=25)
btn_audio.pack(side=tk.LEFT, padx=10)

# Progresso e Log
ttk.Label(root, text="Progresso:").pack(pady=(5, 0))
progress_bar = ttk.Progressbar(root, orient="horizontal", length=550, mode="determinate")
progress_bar.pack(pady=5)

log_text = scrolledtext.ScrolledText(root, wrap=tk.WORD, width=75, height=10, font=("Consolas", 9))
log_text.pack(pady=5)

root.mainloop()
