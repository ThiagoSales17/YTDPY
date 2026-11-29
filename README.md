# YTDPY

Aplicativo de desktop para baixar vídeos ou faixas de áudio do YouTube. Cole o link, clique em **Buscar**, escolha o formato e a pasta de destino e clique em **Baixar**. Ao escolher um formato de vídeo sem áudio, você pode selecionar a faixa de áudio, usar a melhor disponível ou salvar só o vídeo.

## Windows e Linux

1. Abra [GitHub Actions](https://github.com/ThiagoSales17/YTDPY/actions/workflows/desktop.yml), entre em uma execução bem-sucedida e baixe o artefato da sua plataforma.
2. No Windows x64, extraia o ZIP e abra `YTDPY.exe`. No Linux x64 (Ubuntu 22.04 ou compatível), extraia o ZIP e rode `tar -xzf YTDPY-Linux-x64.tar.gz && ./YTDPY`.
3. Instale o [Deno](https://docs.deno.com/runtime/getting_started/installation/) para a extração do YouTube e deixe-o no `PATH`. Para combinar vídeo com áudio em alta qualidade, instale também o [FFmpeg](https://ffmpeg.org/download.html) e deixe `ffmpeg` no `PATH`.

O GitHub Actions compila em cada sistema e testa a abertura da janela. O executável já inclui Python e as bibliotecas Python.

## Rodar pelo código-fonte

Use Python 3.12 com Tkinter (no Ubuntu, pacote `python3-tk`).

```sh
python -m pip install -r requirements.txt
python desktop.py
```

A interface original de terminal continua disponível em `python main.py`.
