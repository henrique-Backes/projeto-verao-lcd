#include "config.h"
#include <Adafruit_LiquidCrystal.h>
#include <ArduinoJson.h>
#include <Preferences.h>

//==== Memoria nao volatil ====
Preferences prefs;

//==== Display Variables ====
volatile uint8_t lcdV0 = 255u;
volatile uint8_t lcdLed = 255u;

//==== Process Variables ====
volatile uint8_t cpuTemperature = 0u;
volatile uint8_t cpuUse = 0u;
volatile uint8_t gpuTemperature = 0u;
volatile uint8_t gpuUse = 0u;

//==== Program Tasks ====
void lcdTask(void *vParameters);
void buttonsTask(void *vParameters);
void serialReadTask(void *vParameters);

void 
setup()
{
    prefs.begin("config", false);
    lcdV0 = prefs.getUChar("lcdV0", 255);
    lcdLed = prefs.getUChar("lcdLed", 255);
    prefs.end();

    xTaskCreate(lcdTask, "lcd controller", 8192, NULL, 1, NULL);
    xTaskCreate(buttonsTask, "buttons controller", 8192, NULL, 1, NULL);
    xTaskCreate(serialReadTask, "process serial commands", 8192, NULL, 1, NULL);
}

void 
loop()
{
}

// on arduino ide y cant use static for functions in dot ino file
void
printValues(Adafruit_LiquidCrystal *lcd, uint8_t temperature, uint8_t usage, bool isCpu)
{
    lcd->setCursor(0u, (isCpu ? 0u : 1u));
    lcd->printf(isCpu ? "C" : "G");
    lcd->printf("PU: %3d", temperature);
    lcd->write(223);
    lcd->print("C");
    lcd->setCursor(12u, (isCpu ? 0u : 1u));
    lcd->printf("%3d%%", usage);
}

void
printCpuValues(Adafruit_LiquidCrystal *lcd, uint8_t temperature, uint8_t usage)
{
    printValues(lcd, temperature, usage, true);
}

void
printGpuValues(Adafruit_LiquidCrystal *lcd, uint8_t temperature, uint8_t usage)
{
    printValues(lcd, temperature, usage, false);
}

void 
lcdTask(void *vParameters)
{
    Adafruit_LiquidCrystal lcd(LCD_RS, LCD_RW, LCD_EN,
                           LCD_D0, LCD_D1, LCD_D2, LCD_D3,
                           LCD_D4, LCD_D5, LCD_D6, LCD_D7);
    lcd.begin(16, 2);
    pinMode(LCD_VO, OUTPUT);
    pinMode(LCD_LED, OUTPUT);

    for (;;)
    {
        printCpuValues(&lcd, cpuTemperature, cpuUse);
        printGpuValues(&lcd, gpuTemperature, gpuUse);
        analogWrite(LCD_VO, lcdV0);
        analogWrite(LCD_LED, lcdLed);
        vTaskDelay(pdMS_TO_TICKS(500));
    }
}

void
buttonsTask(void *vParameters)
{
    enum
    {
        BTN_PRESSED = 0u,
        BTN_RELEASSED = 1u,
    };

    bool btnBkLtPressed = false;
    bool btnV0Pressed = false;
    bool btnBkLtLastState = BTN_RELEASSED;
    bool btnV0LastState = BTN_RELEASSED;
    bool hasButtonPressed = false;
    uint32_t btnBkLtTimer = 0u;
    uint32_t btnV0Timer = 0u;

    pinMode(BUTTON_BKLT, INPUT_PULLUP);
    pinMode(BUTTON_V0, INPUT_PULLUP);

    for (;;)
    {
        bool btnBkLtState = digitalRead(BUTTON_BKLT);
        bool btnV0State = digitalRead(BUTTON_V0);

        if (btnBkLtLastState != btnBkLtState)
        {
            btnBkLtLastState = btnBkLtState;

            if (BTN_PRESSED == btnBkLtState)
            {
                lcdLed += 5u;
                hasButtonPressed = true;
            }
        }

        if (btnV0LastState != btnV0State)
        {
            btnV0LastState = btnV0State;

            if (BTN_PRESSED == btnV0State)
            {
                lcdV0 += 5u;
                hasButtonPressed = true;
            }
        }
        
        if (hasButtonPressed) 
        {
            prefs.begin("config", false);
            prefs.putUChar("lcdV0", lcdV0);
            prefs.putUChar("lcdLed", lcdLed);
            prefs.end();
            hasButtonPressed = false; // Reseta a flag
        }

        vTaskDelay(pdMS_TO_TICKS(50));
    }
}


void
serialReadTask(void *vParameters)
{
    uint8_t serial_buf[SERIAL_BUF_SIZE];

    Serial.begin(115200);

    // Tamanho do documento JSON (pode ser pequeno para esses 4 valores)
    // Use https://arduinojson.org/v7/assistant/ para calcular se o JSON crescer
    JsonDocument doc;

    for (;;)
    {
        if (Serial.available() > 0) 
        {
            // Lê a string até o caractere de nova linha
            String input = Serial.readStringUntil('\n');

            // Tenta decodificar o JSON recebido
            DeserializationError error = deserializeJson(doc, input);

            if (!error)
            {
                // Sucesso! Atualiza as variáveis globais
                // O ArduinoJson faz o cast automático para uint8_t
                cpuTemperature = doc["CT"];
                cpuUse         = doc["CU"];
                gpuTemperature = doc["GT"];
                gpuUse         = doc["GU"];
            }
        }

        vTaskDelay(pdMS_TO_TICKS(10));
    }
}

