# Projeto Verao - LCD 16x2

Monitor de hardware (CPU/GPU) com ESP32 e display LCD 16x2, usando FreeRTOS.

## Visao Geral

Este projeto consiste em duas partes:

1. **Firmware ESP32** (`ProjetoVerao.ino`) - Le dados de CPU/GPU via serial JSON e exibe no LCD 16x2
2. **Python GUI** (`programaPython.pyw`) - Le dados do HWiNFO64 via Windows Registry e envia via serial

## Hardware

- ESP32
- LCD 16x2 (interface paralela 8-bit)
- 2 botoes: backlight e contraste
- Potenciometro para contraste do LCD (opcional)

## Pinos ESP32

| Sinal    | GPIO |
|----------|------|
| LCD_RS   | 2    |
| LCD_RW   | 13   |
| LCD_EN   | 4    |
| LCD_D0   | 16   |
| LCD_D1   | 17   |
| LCD_D2   | 14   |
| LCD_D3   | 18   |
| LCD_D4   | 19   |
| LCD_D5   | 21   |
| LCD_D6   | 33   |
| LCD_D7   | 23   |
| LCD_VO   | 25   |
| LCD_LED  | 22   |
| BTN_BKLT | 26   |
| BTN_V0   | 27   |

## Firmware

### Tarecas FreeRTOS

- `lcdTask` - Atualiza display LCD a cada 500ms (CPU/GPU temp e usage)
- `buttonsTask` - Le botoes e ajusta backlight/contraste (salva em NVS)
- `serialReadTask` - Parse JSON recebido via serial

### Protocolo JSON

Recebe via Serial (115200 baud):

```json
{"CT":62,"CU":45,"GT":71,"GU":80}
```

| Campo | Descricao |
|-------|-----------|
| CT    | CPU Temperature (C) |
| CU    | CPU Usage (%) |
| GT    | GPU Temperature (C) |
| GU    | GPU Usage (%) |

### Build

1. Abra `ProjetoVerao.ino` no Arduino IDE
2. Instale as bibliotecas: `Adafruit_LiquidCrystal`, `ArduinoJson`
3. Selecione a board ESP32
4. Faca upload via USB

## Python GUI

A interface Python le dados do HWiNFO64 via Windows Registry e envia para o ESP32.

### Requisitos

- Windows
- HWiNFO64 instalado e configurado com "Shared Memory Support" ativado
- Python 3.x

### Instalacao

```bash
pip install customtkinter pyserial
```

### Uso

```bash
python programaPython.pyw
```

1. Selecione a porta COM do ESP32
2. Configure os indices do HWiNFO64 (Value0, Value1, etc.)
3. Clique em "Iniciar"

## Dependencias

### Firmware
- `Adafruit_LiquidCrystal`
- `ArduinoJson`
- `Preferences` (ESP32 NVS)

### Python
- `customtkinter>=5.2.0`
- `pyserial>=3.5`
