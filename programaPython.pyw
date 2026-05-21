import customtkinter as ctk
import serial
import serial.tools.list_ports
import json
import time
import threading
import winreg

ctk.set_appearance_mode("dark") 

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Monitor de Hardware com ESP32")
        self.geometry("350x450")
        
        self.ser = None
        self.running = False

        self.label = ctk.CTkLabel(self, text="Monitor de Hardware", font=("Roboto", 20))
        self.label.pack(pady=15)

        self.ports = [port.device for port in serial.tools.list_ports.comports()]
        self.port_menu = ctk.CTkOptionMenu(self, values=self.ports if self.ports else ["Nenhuma"])
        self.port_menu.pack(pady=5)

        self.frame_idx = ctk.CTkFrame(self)
        self.frame_idx.pack(pady=15, padx=20, fill="x")
        
        ctk.CTkLabel(self.frame_idx, text="Índices do HWiNFO", font=("Roboto", 12, "bold")).pack(pady=5)

        self.idx_cu = self.add_index_field("Uso CPU :", "0")
        self.idx_ct = self.add_index_field("Temp CPU :", "1")
        self.idx_gu = self.add_index_field("Uso GPU :", "3")
        self.idx_gt = self.add_index_field("Temp GPU :", "2")

        self.btn_connect = ctk.CTkButton(self, text="Iniciar", command=self.toggle_conexao)
        self.btn_connect.pack(pady=15)

        self.status_label = ctk.CTkLabel(self, text="Status: Desconectado", text_color="gray")
        self.status_label.pack(pady=5)

    def add_index_field(self, label_text, default_val):
        frame = ctk.CTkFrame(self.frame_idx, fg_color="transparent")
        frame.pack(fill="x", padx=10, pady=2)
        ctk.CTkLabel(frame, text=label_text).pack(side="left")
        entry = ctk.CTkEntry(frame, width=40)
        entry.insert(0, default_val)
        entry.pack(side="right")
        return entry

    def toggle_conexao(self):
        if not self.running:
            try:
                porta = self.port_menu.get()
                if porta == "Nenhuma": raise Exception("Selecione uma porta COM")
                
                self.ser = serial.Serial(porta, 115200, timeout=0)
                self.running = True
                self.btn_connect.configure(text="Parar", fg_color="red")
                self.status_label.configure(text="Monitorando...", text_color="green")

                indices = {
                    "CU": int(self.idx_cu.get()),
                    "CT": int(self.idx_ct.get()),
                    "GU": int(self.idx_gu.get()),
                    "GT": int(self.idx_gt.get())
                }
                
                threading.Thread(target=self.loop_envio, args=(indices,), daemon=True).start()
            except Exception as e:
                self.status_label.configure(text=f"Erro: {str(e)}", text_color="red")
        else:
            self.running = False
            if self.ser: self.ser.close()
            self.btn_connect.configure(text="Iniciar", fg_color=["#3a7ebf", "#1f538d"])
            self.status_label.configure(text="Status: Desconectado", text_color="gray")

    def loop_envio(self, indices):
        path = r"SOFTWARE\HWiNFO64\VSB"
        try:
            key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, path)
        except:
            self.after(0, lambda: self.status_label.configure(text="HWiNFO não configurado!", text_color="red"))
            return

        while self.running:
            try:
                def read(i):
                    try:
                        raw = winreg.QueryValueEx(key, f"Value{i}")[0]
                        clean = "".join(c for c in raw if c.isdigit() or c == '.')
                        return int(float(clean))
                    except: return 0

                dados = {
                    "CU": read(indices["CU"]),
                    "CT": read(indices["CT"]),
                    "GU": read(indices["GU"]),
                    "GT": read(indices["GT"])
                }
                
                payload = json.dumps(dados, separators=(',', ':')) + "\n"
                self.ser.write(payload.encode('ascii'))
                
                time.sleep(1.5) 
            except:
                break
        
        winreg.CloseKey(key)

if __name__ == "__main__":
    app = App()
    app.mainloop()