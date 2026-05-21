import customtkinter as ctk
import serial.tools.list_ports # Para listar as portas COM
import json

# Configurações Visuais
ctk.set_appearance_mode("dark") 
ctk.set_default_color_theme("blue")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("ESP32 Sensor Hub")
        self.geometry("400x300")

        # UI - Título
        self.label = ctk.CTkLabel(self, text="Monitor de Hardware", font=("Roboto", 20))
        self.label.pack(pady=20)

        # UI - Seleção de Porta COM
        self.ports = [port.device for port in serial.tools.list_ports.comports()]
        self.port_menu = ctk.CTkOptionMenu(self, values=self.ports if self.ports else ["Nenhuma porta"])
        self.port_menu.pack(pady=10)

        # UI - Botão Conectar
        self.btn_connect = ctk.CTkButton(self, text="Conectar ESP32", command=self.conectar)
        self.btn_connect.pack(pady=10)

    def conectar(self):
        porta = self.port_menu.get()
        print(f"Tentando conectar na porta: {porta}")
        # Aqui entra sua lógica de ler o Registro do HWiNFO e enviar o JSON

if __name__ == "__main__":
    app = App()
    app.mainloop()