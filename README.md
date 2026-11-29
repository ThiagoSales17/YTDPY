# YTDPY

Aplicativo de desktop para baixar vídeos ou faixas de áudio do YouTube. Cole o link, clique em **Buscar** e escolha **Vídeo + áudio**, **Só vídeo** ou **Só áudio** em **Tipo de download**. Em **Vídeo + áudio**, você pode baixar um formato que já contém as duas faixas ou escolher separadamente a qualidade do vídeo e a faixa de áudio. A combinação de faixas separadas requer FFmpeg. Escolha a pasta e clique em **Baixar**.

## Windows e Linux

1. Abra [Releases](https://github.com/ThiagoSales17/YTDPY/releases/latest) e baixe o arquivo da sua plataforma.
2. No Windows x64, abra `YTDPY.exe`. No Linux x64 (Ubuntu 22.04 ou compatível), rode `tar -xzf YTDPY-Linux-x64.tar.gz && ./YTDPY`.
3. Instale o [Deno](https://docs.deno.com/runtime/getting_started/installation/) para a extração do YouTube e deixe-o no `PATH`. Para combinar vídeo com áudio em alta qualidade, instale também o [FFmpeg](https://ffmpeg.org/download.html) e deixe `ffmpeg` no `PATH`.

O GitHub Actions compila em cada sistema e testa a abertura da janela. O executável já inclui Python e as bibliotecas Python.

## Rodar pelo código-fonte

Use Python 3.12 com Tkinter (no Ubuntu, pacote `python3-tk`).

```sh
python -m pip install -r requirements.txt
python desktop.py
```

A interface original de terminal continua disponível em `python main.py`.
