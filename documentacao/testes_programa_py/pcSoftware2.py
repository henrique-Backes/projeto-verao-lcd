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
        self.title("ESP32 Hub")
        self.geometry("400x350")
        
        self.ser = None
        self.running = False
        
        # UI Elements
        self.label = ctk.CTkLabel(self, text="Monitor de Hardware", font=("Roboto", 20))
        self.label.pack(pady=10)

        self.ports = [port.device for port in serial.tools.list_ports.comports()]
        self.port_menu = ctk.CTkOptionMenu(self, values=self.ports if self.ports else ["Nenhuma"])
        self.port_menu.pack(pady=5)

        self.btn_connect = ctk.CTkButton(self, text="Iniciar", command=self.toggle_conexao)
        self.btn_connect.pack(pady=10)

        self.log_box = ctk.CTkTextbox(self, width=350, height=100)
        self.log_box.pack(pady=10)

    def log(self, mensagem):
        # Limita o tamanho do log para economizar RAM
        if len(self.log_box.get("1.0", "end")) > 5000:
            self.log_box.delete("1.0", "2.0")
        self.log_box.insert("end", f"{mensagem}\n")
        self.log_box.see("end")

    def toggle_conexao(self):
        if not self.running:
            try:
                self.ser = serial.Serial(self.port_menu.get(), 115200, timeout=0) # Timeout 0 para não bloquear
                self.running = True
                self.btn_connect.configure(text="Parar", fg_color="red")
                threading.Thread(target=self.loop_envio, daemon=True).start()
            except Exception as e:
                self.log(f"Erro: {e}")
        else:
            self.running = False
            if self.ser: self.ser.close()
            self.btn_connect.configure(text="Iniciar", fg_color=["#3a7ebf", "#1f538d"])

    def loop_envio(self):
        # OTIMIZAÇÃO: Abre a chave do registro uma única vez para todos os sensores
        path = r"SOFTWARE\HWiNFO64\VSB"
        try:
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, path)
        except Exception as e:
            self.after(0, lambda: self.log("Erro: HWiNFO não configurado!"))
            return

        while self.running:
            try:
                # OTIMIZAÇÃO: Leitura direta sem reabrir a chave
                def read(i):
                    try:
                        raw = winreg.QueryValueEx(key, f"Value{i}")[0]
                        # Filtro de números ultra-veloz
                        return int(float("".join(c for c in raw if c.isdigit() or c == '.')))
                    except: return 0

                dados = {"CU": read(0), "CT": read(1), "GT": read(2), "GU": read(3)}
                
                # Envio Serial
                payload = json.dumps(dados, separators=(',', ':')) + "\n" # separators economiza bytes
                self.ser.write(payload.encode('ascii')) # ASCII é mais leve que UTF-8
                
                # OTIMIZAÇÃO: Apenas logamos se houver erro ou a cada X ciclos
                # Para economizar CPU, não atualizaremos a tela com sucesso o tempo todo
                time.sleep(1.5) # 1.5s é o "sweet spot" para monitoramento sem lag percebido
                
            except Exception as e:
                self.after(0, lambda ex=e: self.log(f"Erro: {ex}"))
                break
        winreg.CloseKey(key)

if __name__ == "__main__":
    app = App()
    app.mainloop()