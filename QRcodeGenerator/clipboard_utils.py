import platform                    # Detecta o sistema operacional atual (Windows, Linux, macOS)
import subprocess                  # Executa comandos externos no terminal (usado para copiar imagem via ferramentas do sistema)
import os                          # Funções do sistema operacional (verifica caminhos, arquivos, etc.)
from PIL import Image              # Biblioteca Pillow para abrir e manipular imagens

def copiar_imagem_para_clipboard(file_path):
    """
    Copia a imagem real para a área de transferência.
    Detecta o sistema operacional e usa a ferramenta/ABI adequada.
    """
    sistema = platform.system()

    if sistema == "Windows":
        try:
            # win32clipboard fornece acesso à área de transferência do Windows.
            # Só importa este módulo em Windows para não quebrar em outros SO.
            import win32clipboard
            from io import BytesIO

            # Abre a imagem e converte para RGB: BMP/DIB do Windows não aceita alfa.
            image = Image.open(file_path)
            output = BytesIO()
            image.convert("RGB").save(output, "BMP")

            # A API CF_DIB espera dados DIB sem o cabeçalho BMP de 14 bytes,
            # por isso descartamos os primeiros 14 bytes do arquivo BMP gerado.
            data = output.getvalue()[14:]
            output.close()

            # Operações sobre a clipboard: abrir, esvaziar, setar e fechar.
            win32clipboard.OpenClipboard()
            win32clipboard.EmptyClipboard()
            win32clipboard.SetClipboardData(win32clipboard.CF_DIB, data)
            win32clipboard.CloseClipboard()
            print("Imagem copiada para a área de transferência (Windows).")
        except Exception as e:
            print("Erro ao copiar no Windows:", e)

    elif sistema == "Linux":
        try:
            # Preferimos wl-copy (Wayland) se estiver disponível.
            # Caso contrário, tentamos xclip (X11). Ambos recebem bytes da imagem.
            if subprocess.call("which wl-copy", shell=True, stdout=subprocess.DEVNULL) == 0:
                # wl-copy lê os bytes da imagem; abrimos em binário.
                with open(file_path, "rb") as f:
                    img_bytes = f.read()
                # Para imagens, em alguns sistemas pode ser necessário especificar o tipo:
                # subprocess.run(["wl-copy", "--type", "image/png"], input=img_bytes)
                subprocess.run(["wl-copy"], input=img_bytes)
                print("Imagem copiada para a área de transferência (Linux, wl-clipboard).")
            elif subprocess.call("which xclip", shell=True, stdout=subprocess.DEVNULL) == 0:
                with open(file_path, "rb") as f:
                    img_bytes = f.read()
                # xclip usa -t para indicar o tipo MIME (image/png).
                subprocess.run(["xclip", "-selection", "clipboard", "-t", "image/png"],
                               input=img_bytes)
                print("Imagem copiada para a área de transferência (Linux, xclip).")
            else:
                print("Nenhum utilitário de clipboard encontrado (instale wl-clipboard ou xclip).")
        except Exception as e:
            print("Erro ao copiar no Linux:", e)

    elif sistema == "Darwin":  # macOS
        try:
            # pbcopy geralmente lida com texto; para imagens nem sempre funciona diretamente.
            # Aqui enviamos os bytes do arquivo; dependendo do macOS pode ser preciso um utilitário
            # específico (ex: pngpaste/pngcopy) para trabalhar com imagens binárias.
            with open(file_path, "rb") as f:
                img_bytes = f.read()
            subprocess.run("pbcopy", input=img_bytes)
            print("Imagem copiada para a área de transferência (macOS).")
        except Exception as e:
            print("Erro ao copiar no macOS:", e)

    else:
        print("Sistema operacional não suportado:", sistema)
