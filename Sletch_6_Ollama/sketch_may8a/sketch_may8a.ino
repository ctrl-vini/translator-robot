#include <WiFi.h>
#include <HTTPClient.h>
#include <WiFiManager.h>
#include <ArduinoJson.h>
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

// --- PINAGEM FRANZININHO WIFI ---
#define BTN_DIR     5   
#define BTN_ESQ     6   
#define BTN_CONFIRM 3   
#define BTN_ENVIAR  2   
#define BTN_APAGAR  4   

// Pinos I2C para OLED na Franzininho
#define OLED_SDA    8
#define OLED_SCL    9

Adafruit_SSD1306 display(128, 64, &Wire, -1);

const char* alfabeto = " ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.?!";
int indice = 0;
String frase = "";

// --- CONFIGURAÇÃO DO SERVIDOR LOCAL (PC COM LLAMA 3) ---
const char* serverIP = "172.16.5.126";
const int serverPort = 8000;

bool lerBotao(int pino) {
  if (digitalRead(pino) == LOW) {
    delay(50); // debounce
    if (digitalRead(pino) == LOW) {
      while(digitalRead(pino) == LOW); 
      return true;
    }
  }
  return false;
}

// Função de aviso no OLED se precisar configurar o Wi-Fi
void aoEntrarNoModoConfiguracao(WiFiManager *myWiFiManager) {
  Serial.println("\n[AVISO] Modo de Configuração Ativado!");
  
  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setTextSize(1);
  display.setCursor(0, 0);
  display.println("WIFI NAO ENCONTRADO");
  display.println("-----------------");
  display.println("No celular, conecte:");
  display.println(myWiFiManager->getConfigPortalSSID()); // Mostra "Tradutor_TCC"
  display.println("-----------------");
  display.println("E configure a rede.");
  display.display();
}

void atualizarInterface() {
  display.clearDisplay();
  
  // Caixa superior da frase
  display.drawRect(0, 0, 128, 30, SSD1306_WHITE);
  display.setTextColor(SSD1306_WHITE);
  display.setCursor(4, 4);
  display.setTextSize(1);
  display.print(frase + "_");

  // Caixa de seleção da letra (carrossel)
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
  
  // Exclusivo da Franzininho WiFi (descomente para testes de bancada no PC)
  // while (!Serial) { delay(100); } 

  // Inicia Tela OLED
  Wire.begin(OLED_SDA, OLED_SCL);
  if(!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
    Serial.println("Erro ao iniciar OLED");
    for(;;);
  }
  
  pinMode(BTN_DIR, INPUT_PULLUP);
  pinMode(BTN_ESQ, INPUT_PULLUP);
  pinMode(BTN_CONFIRM, INPUT_PULLUP);
  pinMode(BTN_ENVIAR, INPUT_PULLUP);
  pinMode(BTN_APAGAR, INPUT_PULLUP);

  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setCursor(15, 25);
  display.print("BUSCANDO WIFI...");
  display.display();

  // Inicia o WiFiManager
  WiFiManager wm;
  wm.setAPCallback(aoEntrarNoModoConfiguracao);

  // wm.resetSettings(); // Descomente apenas se quiser apagar a rede salva para testar

  bool conectado = wm.autoConnect("Tradutor_Manager"); 

  if (!conectado) {
    Serial.println("[ERRO] Falha ao conectar. Reiniciando...");
    delay(3000);
    ESP.restart();
  }
  
  Serial.println("\n[SUCESSO] Conectado ao WiFi local!");
  
  display.clearDisplay();
  display.setCursor(20, 25);
  display.print("CONECTADO!");
  display.display();
  delay(1500);
}

void loop() {
  // --- ENTRADA VIA PYTHON (PC) PARA TESTES RÁPIDOS ---
  while (Serial.available() > 0) {
    char c = Serial.read();
    
    if (c == '\n') {
      if (frase.length() > 0) {
        traduzir_via_servidor_local();
      }
    } 
    else if (c != '\r') {
      if (c == '\b' || c == 127) {
        if (frase.length() > 0) frase.remove(frase.length() - 1);
      } else {
        frase += c;
      }
    }
  }

  // --- CONTROLE DOS BOTÕES FÍSICOS ---
  if (lerBotao(BTN_DIR)) indice++;
  if (lerBotao(BTN_ESQ)) indice--;
  
  if (indice < 0) indice = 39;
  if (indice > 39) indice = 0;

  if (lerBotao(BTN_CONFIRM)) frase += alfabeto[indice];
  if (lerBotao(BTN_APAGAR) && frase.length() > 0) frase.remove(frase.length() - 1);

  if (lerBotao(BTN_ENVIAR) && frase.length() > 0) {
    traduzir_via_servidor_local();
  }

  atualizarInterface();
}

void traduzir_via_servidor_local() {
  // Atualiza OLED para avisar o usuário
  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setCursor(15, 25);
  display.print("TRADUZINDO...");
  display.display();
  
  Serial.println("\nEnviando para Servidor Local: " + frase);

  if (WiFi.status() == WL_CONNECTED) {
    HTTPClient http;
    String url = "http://" + String(serverIP) + ":" + String(serverPort) + "/traduzir_voz";
    
    http.begin(url);
    http.addHeader("Content-Type", "application/json");

    // Limpa possíveis aspas no texto para não quebrar o JSON
    frase.replace("\"", "\\\""); 
    String jsonPayload = "{\"texto_pt\": \"" + frase + "\"}";
    
    int code = http.POST(jsonPayload);
    
    if (code > 0) {
      String response = http.getString();
      Serial.println("Resposta crua do servidor: " + response);

      // Deserializa o JSON retornado pelo seu server.py
      JsonDocument doc;
      DeserializationError error = deserializeJson(doc, response);

      if (!error) {
        // Extrai o texto em inglês da chave "texto_en"
        String textoTraduzido = doc["texto_en"].as<String>();
        
        // Exibe o resultado na tela OLED
        display.clearDisplay();
        display.drawRect(0, 0, 128, 15, SSD1306_WHITE);
        display.setCursor(35, 4);
        display.print("ENGLISH:"); 
        display.setCursor(0, 25);
        display.print(textoTraduzido);
        display.display();
        
        Serial.println(">>> TRADUZIDO: " + textoTraduzido);
        
        // Mantém na tela por 6 segundos e depois reseta
        delay(6000); 
        frase = ""; 
      } else {
        Serial.println("Erro ao ler o JSON do servidor.");
      }
    } else {
      Serial.println("Erro no HTTP POST: " + String(code));
      display.clearDisplay();
      display.setCursor(10, 25);
      display.print("ERRO DE REDE: " + String(code));
      display.display();
      delay(3000);
    }
    http.end();
  } else {
    Serial.println("Erro: WiFi Desconectado!");
  }
}