import os
import time
import subprocess
import yt_dlp
from tabulate import tabulate
from urllib.parse import urlparse

ydl = yt_dlp.YoutubeDL()


def validar_url(url):
    try:
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https"):
            return False
        netloc = parsed.netloc.replace("www.", "")
        return netloc in ("youtube.com", "youtu.be")
    except Exception:
        return False


def infos(url):
    ydl_opts = {
        "quiet": True,
        "skip_download": True,
        "no_warnings": True,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
    except Exception as e:
        print(f"Erro ao obter informações do vídeo: {e}")
        return []

    # Metadados Básicos
    titulo = info.get("title", "N/A")
    canal = info.get("uploader") or info.get("channel", "N/A")
    thumbnail = info.get("thumbnail", "N/A")

    width = info.get("width")
    height = info.get("height")
    max_res = f"{width}x{height}" if width and height else "N/A"

    # Converte duração em segundos para formato HH:MM:SS ou MM:SS
    duracao_seg = info.get("duration", 0)
    duracao_formatada = time.strftime("%H:%M:%S", time.gmtime(duracao_seg))
    if duracao_formatada.startswith("00:"):
        duracao_formatada = duracao_formatada[3:]

    # Filtragem e montagem da tabela de formatos
    tabela_formatos = []
    formatos_filtrados = []

    for f in info.get("formats", []):
        format_id = f.get("format_id")
        ext = f.get("ext")
        fmt_height = f.get("height")
        res = f.get("resolution") or (f"{fmt_height}p" if fmt_height else "N/A")
        vcodec = f.get("vcodec")
        acodec = f.get("acodec")

        # Calcula o tamanho aproximado em MB
        filesize = f.get("filesize") or f.get("filesize_approx")
        size_mb = f"{filesize / (1024 * 1024):.1f} MB" if filesize else "N/A"

        if vcodec != "none" and acodec != "none":
            tipo = "Vídeo + Áudio"
        elif vcodec != "none":
            tipo = "Apenas Vídeo"
        elif acodec != "none":
            tipo = "Apenas Áudio"
        else:
            continue

        # Adiciona à lista de formatos estruturados
        formatos_filtrados.append(
            {
                "format_id": format_id,
                "ext": ext,
                "resolution": res,
                "type": tipo,
                "size": size_mb,
                "url": f.get("url"),
            }
        )

        # Adiciona a linha formatada para a tabela no terminal
        tabela_formatos.append([format_id, ext, res, tipo, size_mb])

    # Exibição dos Metadados
    print("=" * 60)
    print(f"TÍTULO:      {titulo}")
    print(f"CANAL:       {canal}")
    print(f"DURAÇÃO:     {duracao_formatada}")
    print(f"RES. MÁXIMA: {max_res}")
    print(f"THUMBNAIL:   {thumbnail}")
    print("=" * 60)

    # Exibição da Tabela de Qualidades
    print("\n QUALIDADES E FORMATOS DISPONÍVEIS:")
    headers = ["ID Formato", "Extensão", "Resolução", "Tipo", "Tamanho"]
    print(tabulate(tabela_formatos, headers=headers, tablefmt="fancy_grid"))

    return formatos_filtrados


def baixar_videos(url, ydl_opts):
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])

        print("Download concluído com sucesso!")
    except Exception as erro:
        print(f"erro ao baixar o vídeo: {erro}")


def verificar_ffmpeg():
    try:
        subprocess.run(
            ["ffmpeg", "-version"],
            capture_output=True,
            check=True,
        )
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False


def baixar_arquivo(url, ydl_opts):
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            return ydl.prepare_filename(info)
    except Exception as e:
        print(f"Erro ao baixar arquivo: {e}")
        return None


def merge_ffmpeg(video_path, audio_path, output_path):
    cmd = [
        "ffmpeg",
        "-i", video_path,
        "-i", audio_path,
        "-c:v", "copy",
        "-c:a", "aac",
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-shortest",
        "-y",
        output_path,
    ]
    subprocess.run(cmd, check=True, capture_output=True, text=True)


def limpar_temporarios(*paths):
    for p in paths:
        if p and os.path.exists(p):
            os.remove(p)
