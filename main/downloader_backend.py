import os
import shutil
import sys
from pathlib import Path
from typing import Callable

try:
    import yt_dlp
    from yt_dlp.utils import DownloadError
except ImportError:
    yt_dlp = None


    class DownloadError(Exception):
        pass

LogCallback = Callable[[str], None]
ProgressCallback = Callable[[float], None]

BROWSER_CHOICES = {
    "Edge": "edge", "Chrome": "chrome",
    "Firefox": "firefox", "Brave": "brave", "Opera": "opera"
}

INSTALL_HINT = "Dependência ausente. Instale os pacotes de requirements.txt e tenha o FFmpeg disponível."


class DownloaderError(RuntimeError):
    pass


class CallbackLogger:
    def __init__(self, log_callback: LogCallback | None):
        self.log_callback = log_callback
        self._seen_messages: set[str] = set()

    def debug(self, message: str) -> None: pass

    def info(self, message: str) -> None: pass

    def warning(self, message: str) -> None: self._emit(message)

    def error(self, message: str) -> None: self._emit(message)

    def _emit(self, message: str) -> None:
        message = message.strip()
        if not self.log_callback or not message:
            return

        message_lower = message.lower()
        if "account cookies are no longer valid" in message_lower:
            message = (
                "⚠️ O cookies.txt expirou. Se o YouTube bloquear o acesso, use a sessão "
                "do navegador na opção acima."
            )
        elif "no supported javascript runtime" in message_lower:
            message = "⚠️ Node.js não encontrado; a proteção anti-bot pode impedir o download."

        if message not in self._seen_messages:
            self._seen_messages.add(message)
            self.log_callback(f"{message}\n")


def _application_dirs() -> list[Path]:
    """Return likely locations for files placed beside the app/project."""
    dirs = [Path.cwd(), Path(__file__).resolve().parent.parent]
    if getattr(sys, "frozen", False):
        dirs.insert(0, Path(sys.executable).resolve().parent)
    return list(dict.fromkeys(dirs))


def find_cookie_file() -> Path | None:
    for directory in _application_dirs():
        cookie_file = directory / "cookies.txt"
        if cookie_file.is_file() and cookie_file.stat().st_size > 0:
            return cookie_file
    return None


def find_node() -> str | None:
    node = shutil.which("node") or shutil.which("node.exe")
    if node:
        return node

    if os.name == "nt":
        for env_name in ("ProgramFiles", "ProgramFiles(x86)"):
            base = os.environ.get(env_name)
            if base:
                candidate = Path(base) / "nodejs" / "node.exe"
                if candidate.is_file():
                    return str(candidate)
    return None


def _set_progress(progress_callback: ProgressCallback | None, value: float) -> None:
    if progress_callback:
        progress_callback(max(0.0, min(100.0, value)))


def _make_progress_hook(progress_callback: ProgressCallback | None, log_callback: LogCallback | None) -> Callable[
    [dict], None]:
    def hook(data: dict) -> None:
        status = data.get("status")
        if status == "downloading":
            total = data.get("total_bytes") or data.get("total_bytes_estimate")
            downloaded = data.get("downloaded_bytes", 0)
            if total:
                _set_progress(progress_callback, downloaded * 100 / total)
        elif status == "finished":
            _set_progress(progress_callback, 100)
            if data.get("filename"):
                if log_callback: log_callback(f"Etapa concluída: {os.path.basename(data['filename'])}\n")

    return hook


def _base_options(output_dir: str, browser: str | None, cookie_file: Path | None,
                  log_callback: LogCallback | None,
                  progress_callback: ProgressCallback | None) -> dict:
    options = {
        "noplaylist": True,
        "quiet": True,
        "windowsfilenames": True,
        "outtmpl": str(Path(output_dir) / "%(title).200B [%(id)s].%(ext)s"),
        "logger": CallbackLogger(log_callback),
        "progress_hooks": [_make_progress_hook(progress_callback, log_callback)],
    }

    node = find_node()
    if node:
        options["js_runtimes"] = {"node": {"path": node}}

    if browser:
        options["cookiesfrombrowser"] = (browser,)
    elif cookie_file:
        options["cookiefile"] = str(cookie_file)
    return options


def _friendly_download_error(exc: Exception) -> str:
    detail = str(exc).strip()
    detail_lower = detail.lower()

    if "sign in to confirm" in detail_lower or "not a bot" in detail_lower:
        return (
            "O YouTube pediu confirmação de acesso. Marque 'Usar sessão do navegador', "
            "selecione o navegador em que sua conta está conectada, feche esse navegador e tente novamente."
        )
    if "could not copy" in detail_lower or "database is locked" in detail_lower:
        return "Não foi possível ler a sessão. Feche completamente o navegador selecionado e tente novamente."
    if "no supported javascript runtime" in detail_lower:
        return "O Node.js não foi encontrado. Instale o Node.js para responder aos desafios do YouTube."
    if "ffmpeg" in detail_lower and ("not found" in detail_lower or "not installed" in detail_lower):
        return "O FFmpeg não foi encontrado. Instale-o ou adicione-o ao PATH do Windows."

    return f"Falha no download. Detalhe: {detail}"


def _format_options(media_type: str) -> dict:
    if media_type == "audio":
        return {
            "format": "bestaudio/best",
            "postprocessors": [{"key": "FFmpegExtractAudio", "preferredcodec": "mp3", "preferredquality": "192"}]
        }
    return {
        "format": "bv*[ext=mp4][height<=1080]+ba[ext=m4a]/bv*[height<=1080]+ba/b",
        "merge_output_format": "mp4"
    }


def download_media(url: str, output_dir: str, media_type: str = "video", auth_browser: str | None = None,
                   log_callback: LogCallback | None = None, progress_callback: ProgressCallback | None = None) -> str:
    if yt_dlp is None:
        raise DownloaderError(INSTALL_HINT)

    if media_type not in {"video", "audio"}:
        raise DownloaderError("Tipo de mídia inválido.")

    Path(output_dir).mkdir(parents=True, exist_ok=True)
    browser = BROWSER_CHOICES.get(auth_browser) if auth_browser else None
    cookie_file = None if browser else find_cookie_file()
    node = find_node()

    if log_callback:
        log_callback(f"Preparando download de {media_type}...\n")
        if node:
            log_callback("Proteção anti-bot: suporte JavaScript ativado.\n")
        else:
            log_callback("⚠️ Node.js não encontrado; alguns vídeos podem exigir sua instalação.\n")
        if browser:
            log_callback(f"Usando sessão do navegador: {auth_browser}.\n")
        elif cookie_file:
            log_callback("Usando cookies.txt para autenticação.\n")

    options = _base_options(output_dir, browser, cookie_file, log_callback, progress_callback)

    options.update(_format_options(media_type))
    ext = ".mp3" if media_type == "audio" else ".mp4"

    def _run(opts: dict) -> str:
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=True)
            return str(Path(ydl.prepare_filename(info)).with_suffix(ext))

    try:
        try:
            final_path = _run(options)
        except DownloadError as first_exc:
            if not (browser or cookie_file):
                raise
            # Sessão do navegador travada (Chrome em segundo plano) ou cookies.txt vencido:
            # tenta o cookies.txt (se a falha veio do navegador) e depois sem cookie nenhum.
            fallbacks = []
            if browser and (cf := find_cookie_file()):
                fallbacks.append(("cookies.txt", cf))
            fallbacks.append(("sem cookies", None))
            final_path = None
            for label, cf in fallbacks:
                if log_callback:
                    log_callback(f"⚠️ Falhou com a autenticação atual. Tentando novamente {label}...\n")
                options = _base_options(output_dir, None, cf, log_callback, progress_callback)
                options.update(_format_options(media_type))
                try:
                    final_path = _run(options)
                    break
                except DownloadError:
                    continue
            if final_path is None:
                raise first_exc
    except DownloadError as exc:
        raise DownloaderError(_friendly_download_error(exc)) from exc
    except (OSError, ValueError) as exc:
        raise DownloaderError(_friendly_download_error(exc)) from exc

    _set_progress(progress_callback, 100)
    if log_callback: log_callback(f"Download concluído!\nSalvo em: {final_path}\n")
    return final_path
