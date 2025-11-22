import qrcode                        # Biblioteca para gerar códigos QR
import tkinter as tk                 # Framework para criar interfaces gráficas
from tkinter import ttk, messagebox  # Widgets avançados e caixas de diálogo do tkinter
from PIL import Image, ImageTk       # Processamento de imagens e integração com tkinter
import os                            # Funções do sistema operacional
from clipboard_utils import copiar_imagem_para_clipboard # Módulo separado cuida da lógica de copiar para a área de transferência


# ---------------- CONFIGURAÇÃO DE DIRETÓRIO ---------------- #
# Detecta automaticamente se existe "Imagens" (pt-BR) ou "Pictures" (en-US).
home_dir = os.path.expanduser("~")
pictures_dir = os.path.join(home_dir, "Pictures")
imagens_dir = os.path.join(home_dir, "Imagens")
if os.path.exists(imagens_dir):
    BASE_PATH = os.path.join(imagens_dir, "QRcodeImage")
elif os.path.exists(pictures_dir):
    BASE_PATH = os.path.join(pictures_dir, "QRcodeImage")
else:
    # fallback: cria em ~/Pictures/QRcodeImage
    BASE_PATH = os.path.join(pictures_dir, "QRcodeImage")
# Cria a pasta se não existir
os.makedirs(BASE_PATH, exist_ok=True)

def gerar_qrcode():
    """
    Função chamada quando o botão 'Gerar QRCode' é pressionado.
    Ela pega os valores dos campos de texto, gera o QRCode e salva a imagem.
    """
    url = entry_url.get().strip()      
    imgName = entry_name.get().strip()
    # Verifica se os campos foram preenchidos
    if not url or not imgName:
        messagebox.showwarning("CAMPOS VAZIOS!", "Por favor, preencha a URL e o nome do arquivo.")
        return
    # Define o caminho completo do arquivo
    file_path = os.path.join(BASE_PATH, f"{imgName}.png")
    # Verifica se já existe um arquivo com o mesmo nome
    if os.path.exists(file_path):
        resposta = messagebox.askyesno("AVISO!",
                                       f"Já existe um arquivo chamado '{imgName}.png'.\nDeseja sobrescrever?")
        if not resposta:
            return
    # Cria o objeto QRCode
    qr = qrcode.QRCode(box_size=10, border=4)
    qr.add_data(url)   # Adiciona a URL ao QRCode
    qr.make(fit=True)  # Ajusta automaticamente o tamanho
    # Gera a imagem do QRCode
    img = qr.make_image(fill_color="black", back_color="white")
    try:
        img.save(file_path)  # Salva no caminho definido
        # Mostra uma mensagem de sucesso
        messagebox.showinfo("SUCESSO!", f"QR code salvo em:\n{file_path}")
        # Exibe a imagem na interface
        mostrar_imagem(file_path)
    except Exception as e:
        messagebox.showerror("ERRO!", f"Não foi possível salvar o QR code:\n{e}")

def mostrar_imagem(file_path):
    """
    Função que abre a imagem gerada e exibe na interface gráfica.
    """
    img = Image.open(file_path)       # Abre a imagem com Pillow
    img = img.resize((200, 200))      # Redimensiona para caber na janela
    img_tk = ImageTk.PhotoImage(img)  # Converte para formato compatível com Tkinter
    # Se o label ainda não está visível, empacota agora
    if not label_img.winfo_ismapped():
        label_img.pack()
    # Atualiza o label para mostrar a imagem
    label_img.config(image=img_tk)
    label_img.image = img_tk  # Mantém referência para não ser descartado pelo garbage collector
    label_img.file_path = file_path   # guarda o caminho para o botão copiar usar
    # Exibe o botão "Copiar" abaixo da imagem
    if not btn_copy.winfo_ismapped():
        btn_copy.pack(pady=5)

# ---------------- INTERFACE GRÁFICA ---------------- #
# Janela principal
root = tk.Tk()
root.title("Gerador de QRCode")
root.geometry("600x300")
root.configure(bg="#2b2b2b")  # fundo escuro
# Panel (LabelFrame) para inputs
panel = tk.LabelFrame(root, text="Configurações do QRCode",
                      bg="#2b2b2b", fg="white", padx=10, pady=10,
                      font=("Arial", 10, "bold"))
panel.pack(side="left", fill="y", padx=15, pady=15)
# Campo de entrada para URL
tk.Label(panel, text="URL:", bg="#2b2b2b", fg="white").pack(anchor="w", pady=(20, 0))
entry_url = tk.Entry(panel, width=40, bg="#3c3f41", fg="white", insertbackground="white")
entry_url.pack(pady=5)
# Campo de entrada para nome do arquivo
tk.Label(panel, text="Nome do arquivo:", bg="#2b2b2b", fg="white").pack(anchor="w")
entry_name = tk.Entry(panel, width=40, bg="#3c3f41", fg="white", insertbackground="white")
entry_name.pack(pady=5)
# Botão para gerar QRCode (cinza claro)
btn_generate = tk.Button(panel, text="Gerar QRCode", command=gerar_qrcode,
                         bg="#5a5a5a", fg="white",
                         activebackground="#7a7a7a", activeforeground="white")
btn_generate.pack(pady=10)

# Frame para exibir a imagem
frame_img = tk.Frame(root, bg="#2b2b2b", padx=10, pady=10)
frame_img.pack(side="right", expand=True)
# Label onde a imagem será exibida (com borda preta)
label_img = tk.Label(frame_img, bg="#2b2b2b", bd=2, relief="solid")
# Botão "Copiar" (inicialmente invisível, só aparece quando há imagem)
btn_copy = tk.Button(frame_img, text="Copiar",
                     command=lambda: copiar_imagem_para_clipboard(label_img.file_path),
                     bg="#5a5a5a", fg="white",
                     activebackground="#7a7a7a", activeforeground="white")

# Loop da interface
root.mainloop()
