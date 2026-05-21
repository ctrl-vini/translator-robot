#include <WiFi.h>
#include <HTTPClient.h>
#include <WiFiClient.h> 
#include <ArduinoJson.h>
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

// --- PINAGEM DA FRANZININHO LAB01 ---
#define BTN_DIR     5   
#define BTN_ESQ     6   
#define BTN_CONFIRM 3   
#define BTN_ENVIAR  2   
#define BTN_APAGAR  4   

// I2C para OLED
#define OLED_SDA    8
#define OLED_SCL    9

Adafruit_SSD1306 display(128, 64, &Wire, -1);

const char* alfabeto = " ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.?!";
int indice = 0;
String frase = "";

// --- SUAS CREDENCIAIS DE REDE ---
const char* ssid = "POCO X7 Pro";
const char* password = "nery12345";

bool lerBotao(int pino) {
  if (digitalRead(pino) == LOW) {
    delay(50); 
    if (digitalRead(pino) == LOW) {
      while(digitalRead(pino) == LOW); 
      return true;
    }
  }
  return false;
}

void atualizarInterface() {
  display.clearDisplay();
  
  display.drawRect(0, 0, 128, 30, SSD1306_WHITE);
  display.setTextColor(SSD1306_WHITE);
  display.setCursor(4, 4);
  display.setTextSize(1);
  display.print(frase + "_");

  display.drawRoundRect(52, 38, 24, 25, 4, SSD1306_WHITE);
  for (int i = -2; i <= 2; i++) {
    int idx = (indice + i + 40) % 40;
    int xPos = 58 + (i * 25);
    if (i == 0) {
      display.setTextColor(SSD1306_BLACK, SSD1306_WHITE);
      display.setTextSize(2);
      display.setCursor(58, 43);
    } else {
      display.setTextColor(SSD1306_WHITE);
      display.setTextSize(1);
      display.setCursor(xPos + 2, 47);
    }
    if (xPos > 0 && xPos < 115) display.print(alfabeto[idx]);
  }
  display.display();
}

void setup() {
  Serial.begin(115200);
  Wire.begin(OLED_SDA, OLED_SCL);
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  
  pinMode(BTN_DIR, INPUT_PULLUP);
  pinMode(BTN_ESQ, INPUT_PULLUP);
  pinMode(BTN_CONFIRM, INPUT_PULLUP);
  pinMode(BTN_ENVIAR, INPUT_PULLUP);
  pinMode(BTN_APAGAR, INPUT_PULLUP);

  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setCursor(15, 25);
  display.print("CONECTANDO...");
  display.display();

  WiFi.begin(ssid, password);
  while (WiFi.status() != WL_CONNECTED) delay(500);
  
  Serial.println("\nConectado ao WiFi local!");
}

void loop() {
  if (lerBotao(BTN_DIR)) indice++;
  if (lerBotao(BTN_ESQ)) indice--;
  
  if (indice < 0) indice = 39;
  if (indice > 39) indice = 0;

  if (lerBotao(BTN_CONFIRM)) frase += alfabeto[indice];
  if (lerBotao(BTN_APAGAR) && frase.length() > 0) frase.remove(frase.length() - 1);

  if (lerBotao(BTN_ENVIAR) && frase.length() > 0) {
    traduzirViaServidor();
    frase = ""; 
  }

  atualizarInterface();
}

void traduzirViaServidor() {
  display.clearDisplay();
  display.setCursor(15, 25);
  display.print("ENVIANDO...");
  display.display();
  
  WiFiClient client;
  HTTPClient http;
  
  http.setTimeout(10000); // 10 segundos de limite
  
  // =========================================================
  // O IP EXATO DO SEU COMPUTADOR NA REDE DO POCO X7 PRO
  // =========================================================
  String url = "http://10.121.123.46:8000/traduzir_texto"; 

  if (http.begin(client, url)) {
    http.addHeader("Content-Type", "application/json");
    
    // Monta o JSON formatado para o nosso servidor Python ler
    String payload = "{\"texto_pt\": \"" + frase + "\"}";
    
    int code = http.POST(payload);
    
    if (code == 200) {
      JsonDocument doc;
      deserializeJson(doc, http.getString());
      
      // Extrai a tradução do JSON de resposta
      String res = doc["traducao_en"];
      
      display.clearDisplay();
      display.drawRect(0, 0, 128, 15, SSD1306_WHITE);
      display.setCursor(35, 4);
      display.print("ENGLISH:"); 
      display.setCursor(0, 25);
      display.print(res);
      display.display();
      
      delay(8000); 
    } else {
      display.clearDisplay();
      display.setCursor(10, 25);
      display.print("ERRO SERV: " + String(code));
      display.display();
      delay(4000);
    }
    http.end();
  } else {
    display.clearDisplay();
    display.setCursor(10, 25);
    display.print("FALHA CONEXAO");
    display.display();
    delay(4000);
  }
}