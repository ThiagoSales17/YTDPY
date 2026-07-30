import yt_dlp
import utils
import os

# Menu principal
# pede URL
url = input("")
# valida se a url e valida
if utils.validar_url(url) == False:
    print("URL invalida")
    exit()
else:
    dados = utils.infos(url)
    print(dados)  # chama funcao e mostra pro usuario metadados do video
# usuario escolhe qualidade
diretorio = input("Cole aqui a localização para salvar o vídeo: \n")
caminho = os.path.join(diretorio, "%(title)s.%(ext)s")

ytl_opts = {
    "format": input("Digite o ID de acordo com sua opcao de download \n"),
    "outtmpl": caminho,
}

# chama a funcao pra baixar o video com os parametros do dic
utils.baixar_videos(url, ytl_opts)

# progresso(inicou, mudou, terminou, erro)
print("Download iniciado")
