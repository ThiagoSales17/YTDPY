import time
import yt_dlp
from tabulate import tabulate

ydl = yt_dlp.YoutubeDL()


# validar url
def validar_url(url):
    # valida se e uma url
    validar = url.startswith("https://")
    if not validar:
        return False
    else:  # verifica se e do youtube
        # limpar o https da url
        url_limpa = url.replace("https://", "").replace("http://", "").strip()
        # verifica o dominio
        return url_limpa.startswith(("youtube.com", "youtu.be"))


url = "https://youtu.be/dQw4w9WgXcQ?si=ZJ3gvH2lAGIAdYLi"


def infos(url):
    ydl_opts = {
        "quiet": True,
        "skip_download": True,
        "no_warnings": True,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(url, download=False)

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
            res = f.get("resolution") or f"{f.get('height')}p"
            vcodec = f.get("vcodec")
            acodec = f.get("acodec")

            # Calcula o tamanho aproximado em MB
            filesize = f.get("filesize") or f.get("filesize_approx")
            size_mb = f"{filesize / (1024 * 1024):.1f} MB" if filesize else "N/A"

            # Define se é Vídeo+Áudio, Apenas Vídeo ou Apenas Áudio
            if vcodec != "none" and acodec != "none":
                tipo = "Vídeo + Áudio"
            elif vcodec != "none":
                tipo = "Apenas Vídeo"
            else:
                tipo = "Apenas Áudio"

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

        # Retorna o dicionário caso precise usar as URLs ou IDs via código
        """return {
            "titulo": titulo,
            "canal": canal,
            "duracao": duracao_formatada,
            "thumbnail": thumbnail,
            "resolucao_maxima": max_res,
            "formatos": formatos_filtrados,
        }"""


dados = infos(url)
print(dados)


# funcoes pra baixar os videos
# def baixar_video(url):
def baixar_videos(url, ydl_opts):
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])

        print("Download concluído com sucesso!")
    except Exception as erro:
        print(f"erro ao baixar o vídeo: {erro}")
