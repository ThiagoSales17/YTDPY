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
    print("valido")

# chama funcao pra mostrar pro usuario metadados do video
# usuario escolhe qualidade
# usuario escolhe diretorio pra onde vai o video
# chama a funcao pra baixar o video
# progresso(inicou, mudou, terminou, erro)
