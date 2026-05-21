import customtkinter as ctk
import serial
import serial.tools.list_ports
import json
import time
import threading
import winreg

# Configurações Visuais
ctk.set_appearance_mode("dark") 

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("ESP32 Sensors")
        self.geometry("350x450")
        
        self.ser = None
        self.running = False
        
        # UI Elements
        self.label = ctk.CTkLabel(self, text="Monitor de Hardware", font=("Roboto", 20))
        self.label.pack(pady=20)

        self.ports = [port.device for port in serial.tools.list_ports.comports()]
        self.port_menu = ctk.CTkOptionMenu(self, values=self.ports if self.ports else ["Nenhuma"])
        self.port_menu.pack(pady=10)

        # Container para os Índices
        self.frame_indexes = ctk.CTkFrame(self)
        self.frame_indexes.pack(pady=10, padx=20, fill="x")

        ctk.CTkLabel(self.frame_indexes, text="Configurar Índices HWiNFO", font=("Roboto", 14, "bold")).pack(pady=5)

        # Criando campos de entrada para cada sensor
        self.index_ct = self.criar_campo_index("Temp CPU (CT):", "1")
        self.index_cu = self.criar_campo_index("Uso CPU (CU):", "0")
        self.index_gt = self.criar_campo_index("Temp GPU (GT):", "2")
        self.index_gu = self.criar_campo_index("Uso GPU (GU):", "3")

        # Botão Iniciar (agora ele vai ler esses campos)
        self.btn_connect = ctk.CTkButton(self, text="Iniciar Monitoramento", command=self.toggle_conexao)
        self.btn_connect.pack(pady=20)

    def criar_campo_index(self, texto, valor_padrao):
        frame = ctk.CTkFrame(self.frame_indexes, fg_color="transparent")
        frame.pack(fill="x", padx=10, pady=2)
        
        label = ctk.CTkLabel(frame, text=texto, width=120, anchor="w")
        label.pack(side="left")
        
        entry = ctk.CTkEntry(frame, width=50)
        entry.insert(0, valor_padrao)
        entry.pack(side="right")
        return entry

    def toggle_conexao(self):
        if not self.running:
            try:
                self.ser = serial.Serial(self.port_menu.get(), 115200, timeout=0)
                self.running = True
                self.btn_connect.configure(text="Parar", fg_color="red")
                self.status_label.configure(text="Monitorando...", text_color="green")
                threading.Thread(target=self.loop_envio, daemon=True).start()
            except Exception:
                self.status_label.configure(text="Erro na conexão", text_color="red")
        else:
            self.running = False
            if self.ser: self.ser.close()
            self.btn_connect.configure(text="Iniciar", fg_color=["#3a7ebf", "#1f538d"])
            self.status_label.configure(text="Status: Desconectado", text_color="gray")

    def loop_envio(self):
        path = r"SOFTWARE\HWiNFO64\VSB"
        try:
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, path)
            
            # Captura os índices definidos pelo usuário na UI
            # Usamos int() para garantir que sejam números
            idx_ct = int(self.index_ct.get())
            idx_cu = int(self.index_cu.get())
            idx_gt = int(self.index_gt.get())
            idx_gu = int(self.index_gu.get())

        except Exception as e:
            self.after(0, lambda: self.status_label.configure(text="Erro nos Índices", text_color="red"))
            return

        while self.running:
            try:
                def read(i):
                    try:
                        raw = winreg.QueryValueEx(key, f"Value{i}")[0]
                        clean_num = "".join(c for c in raw if c.isdigit() or c == '.')
                        return int(float(clean_num)) if clean_num else 0
                    except: return 0

                # Usa as variáveis capturadas antes do loop
                dados = {
                    "CT": read(idx_ct), 
                    "CU": read(idx_cu), 
                    "GT": read(idx_gt), 
                    "GU": read(idx_gu)
                }
                
                payload = json.dumps(dados, separators=(',', ':')) + "\n"
                self.ser.write(payload.encode('ascii'))
                
                time.sleep(1.5) 
                
            except Exception:
                break
        
        winreg.CloseKey(key)

if __name__ == "__main__":
    app = App()
    app.mainloop()