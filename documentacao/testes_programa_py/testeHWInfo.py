import winreg

def scan_hwinfo_sensors(num_sensors=5):
    print(f"{'Index':<7} | {'Label (Nome no HWiNFO)':<30} | {'Value (Valor Atual)':<15}")
    print("-" * 60)
    
    try:
        # Caminho do Registro onde o HWiNFO grava os dados do Gadget
        reg_path = r"SOFTWARE\HWiNFO64\VSB"
        key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, reg_path)
        
        for i in range(num_sensors):
            try:
                # Busca o nome e o valor pelo índice
                label = winreg.QueryValueEx(key, f"Label{i}")[0]
                value = winreg.QueryValueEx(key, f"Value{i}")[0]
                
                print(f"Index {i:<2} | {label:<30} | {value:<15}")
            except FileNotFoundError:
                print(f"Index {i:<2} | --- Vazio ou não configurado ---")
                
    except Exception as e:
        print(f"Erro ao acessar o Registro: {e}")
        print("Certifique-se que o HWiNFO está aberto e 'Habilitar relatórios para o Gadget' está marcado.")

if __name__ == "__main__":
    scan_hwinfo_sensors(10) # Escaneia os 10 primeiros para garantir