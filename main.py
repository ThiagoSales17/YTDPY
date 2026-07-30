import os
import utils

print("=" * 60)
print("          YTDpy - YouTube Downloader")
print("=" * 60)

url = input("\nCole a URL do vídeo do YouTube: ").strip()
if not utils.validar_url(url):
    print("URL inválida. Use uma URL do YouTube (youtube.com ou youtu.be).")
    exit()

print("\nBuscando informações...\n")
formatos = utils.infos(url)

if not formatos:
    print("Nenhum formato encontrado para este vídeo.")
    exit()

print("\n" + "=" * 60)
print("Opções de download:")
print("  1 - Download simples (formato único)")
print("  2 - Melhor qualidade (vídeo + áudio separados + FFmpeg)")
print("=" * 60)

opcao = input("\nEscolha (1 ou 2): ").strip()

if opcao == "2":
    print("\n--- FORMATOS DE VÍDEO (Apenas Vídeo) ---")
    for f in formatos:
        if f["type"] == "Apenas Vídeo":
            print(f"  {f['format_id']:>6}  {f['ext']:>4}  {f['resolution']:>10}  {f['size']}")

    print("\n--- FORMATOS DE ÁUDIO (Apenas Áudio) ---")
    for f in formatos:
        if f["type"] == "Apenas Áudio":
            print(f"  {f['format_id']:>6}  {f['ext']:>4}  {f['size']}")

    fmt_video = input("\nID do formato de VÍDEO: ").strip()
    fmt_audio = input("ID do formato de ÁUDIO (Enter para melhor automático): ").strip()

    diretorio = input("Diretório para salvar o arquivo: ").strip()
    if not os.path.isdir(diretorio):
        print("Diretório inválido.")
        exit()

    if not utils.verificar_ffmpeg():
        print("FFmpeg não encontrado. Usando download simples como fallback.")
        ydl_opts = {
            "format": fmt_video,
            "outtmpl": os.path.join(diretorio, "%(title)s.%(ext)s"),
        }
        utils.baixar_videos(url, ydl_opts)
        exit()

    base = os.path.join(diretorio, "%(title)s.%(ext)s")
    opts_video = {"format": fmt_video, "outtmpl": base}
    opts_audio = {
        "format": fmt_audio if fmt_audio else "bestaudio/best",
        "outtmpl": base,
    }

    print("\nBaixando vídeo...")
    path_video = utils.baixar_arquivo(url, opts_video)
    if not path_video:
        print("Falha ao baixar vídeo. Abortando.")
        exit()

    print("Baixando áudio...")
    path_audio = utils.baixar_arquivo(url, opts_audio)
    if not path_audio:
        print("Falha ao baixar áudio. Limpando arquivos temporários...")
        utils.limpar_temporarios(path_video)
        exit()

    nome_final = path_video.rsplit(".", 1)[0] + "_final.mp4"
    print("Mesclando com FFmpeg...")
    utils.merge_ffmpeg(path_video, path_audio, nome_final)

    print("Removendo arquivos temporários...")
    utils.limpar_temporarios(path_video, path_audio)

    print(f"\nDownload concluído: {nome_final}")

else:
    opcao_format = input("Digite o ID do formato desejado: ").strip()
    diretorio = input("Diretório para salvar o arquivo: ").strip()
    if not os.path.isdir(diretorio):
        print("Diretório inválido.")
        exit()

    ydl_opts = {
        "format": opcao_format,
        "outtmpl": os.path.join(diretorio, "%(title)s.%(ext)s"),
    }
    utils.baixar_videos(url, ydl_opts)
