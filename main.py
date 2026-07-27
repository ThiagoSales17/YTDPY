import yt_dlp
import utils

# Menu principal
# escolha do usuario se video ou musica
# pede URL
url = input("")
# valida se a url e valida
if valida_url(url) == False:
    print("URL invalida")
else:
    dados = utils.infos(url)
    print(dados)  # chama funcao e mostra pro usuario metadados do video

# usuario escolhe qualidade
ytl_opts = {
    "format": input("Digite o ID de acordo com sua opcao de download \n")),
"outtmpl": input("Cole aqui a localizacao do video: \n"),
}

# chama a funcao pra baixar o video com os parametros do dic
utils.baixar_videos(url, ytl_opts)

# progresso(inicou, mudou, terminou, erro)
