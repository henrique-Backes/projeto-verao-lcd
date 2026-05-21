import customtkinter as ctk
import serial
import serial.tools.list_ports
import json
import time
import threading
import random
import winreg

# Configurações Visuais
ctk.set_appearance_mode("dark") 
ctk.set_default_color_theme("blue")

def get_hwinfo_by_index(index):
    """Lê o valor de um sensor do HWiNFO pelo índice do Gadget (0-4)"""
    try:
        path = r"SOFTWARE\HWiNFO64\VSB"
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, path)
        
        #ValueX contém o número (ex: "55.4 °C")
        raw_value = winreg.QueryValueEx(key, f"Value{index}")[0]
        
        # Limpeza: mantém apenas números e o ponto decimal
        clean_num = "".join(c for c in raw_value if c.isdigit() or c == '.')
        return int(float(clean_num)) if clean_num else 0
    except Exception:
        return 0

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("ESP32 Sensor Hub")
        self.geometry("400x400")
        
        # Variáveis de controle
        self.ser = None
        self.running = False

        # UI - Título
        self.label = ctk.CTkLabel(self, text="Monitor de Hardware", font=("Roboto", 20))
        self.label.pack(pady=20)

        # UI - Seleção de Porta COM
        self.ports = [port.device for port in serial.tools.list_ports.comports()]
        self.port_menu = ctk.CTkOptionMenu(self, values=self.ports if self.ports else ["Nenhuma porta"])
        self.port_menu.pack(pady=10)

        # UI - Botão Conectar
        self.btn_connect = ctk.CTkButton(self, text="Conectar e Iniciar", command=self.toggle_conexao)
        self.btn_connect.pack(pady=10)

        # UI - Status
        self.status_label = ctk.CTkLabel(self, text="Status: Desconectado", text_color="gray")
        self.status_label.pack(pady=10)

        # UI - Console de Logs (Opcional para ver o que está saindo)
        self.log_box = ctk.CTkTextbox(self, width=350, height=100)
        self.log_box.pack(pady=10)

    def log(self, mensagem):
        self.log_box.insert("end", mensagem + "\n")
        self.log_box.see("end")

    def toggle_conexao(self):
        if not self.running:
            porta = self.port_menu.get()
            try:
                self.ser = serial.Serial(porta, 115200, timeout=1)
                self.running = True
                self.btn_connect.configure(text="Parar Monitoramento", fg_color="red")
                self.status_label.configure(text=f"Conectado em {porta}", text_color="green")
                self.log(f"Conectado em {porta}")
                
                # Inicia a Thread para não travar a GUI
                threading.Thread(target=self.loop_envio, daemon=True).start()
            except Exception as e:
                self.log(f"Erro: {e}")
        else:
            self.running = False
            if self.ser: self.ser.close()
            self.btn_connect.configure(text="Conectar e Iniciar", fg_color=["#3a7ebf", "#1f538d"])
            self.status_label.configure(text="Status: Desconectado", text_color="gray")
            self.log("Conexão encerrada.")
    def loop_envio(self):
        """Roda em background lendo o HWiNFO e enviando ao ESP32"""
        while self.running:
            try:
                # Mapeamento conforme sua configuração no HWiNFO:
                # Index 1: CPU Temp | Index 0: CPU Usage
                # Index 2: GPU Temp | Index 3: GPU Usage
                dados = {
                    "CT": get_hwinfo_by_index(1),
                    "CU": get_hwinfo_by_index(0),
                    "GT": get_hwinfo_by_index(2),
                    "GU": get_hwinfo_by_index(3)
                }

                # Transforma em JSON e envia
                json_payload = json.dumps(dados) + "\n"
                self.ser.write(json_payload.encode('utf-8'))
                
                # Atualiza o log na interface
                msg = f"Lido HWiNFO: CPU {dados['CT']}°C | GPU {dados['GT']}°C"
                self.after(0, lambda m=msg: self.log(m))
                
                # Delay de 1 segundo (ajustável)
                time.sleep(1) 
                
            except Exception as e:
                self.after(0, lambda ex=e: self.log(f"Erro no Loop: {ex}"))
                self.running = False
                break

if __name__ == "__main__":
    app = App()
    app.mainloop()