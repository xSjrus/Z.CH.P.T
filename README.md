# 🎄 Z.CH.P.T. — System Obrony Choinki i Cukierków / Christmas Tree & Candy Defense System

🇵🇱 **Wersja polska** | 🇬🇧 **[English version below](#-english-version)**

---

## 🇵🇱 Wersja polska

**Z.CH.P.T.** to wielokamerowy system monitoringu choinki działający w lokalnej sieci Wi-Fi (bez zewnętrznych serwerów i chmur). Zamienia starsze smartfony z Androidem w bezprzewodowe fotopułapki, które rejestrują każdego łasucha podkradającego cukierki, ostrzegają komunikatem głosowym i przesyłają zdjęcia dowodowe bezpośrednio do Panelu Dowodzenia.

### 🚀 Główne funkcje

* **Obsługa wielu kamer naraz (Multi-Cam):** Możliwość podłączenia kilku telefonów jednocześnie (np. Kamera 1, Kamera 2 ustawione na krzyż wokół choinki) do jednego lokalnego hosta.
* **Wykrywanie ruchu w czasie rzeczywistym:** Analiza klatek z aparatu w przeglądarce bez instalowania dodatkowych aplikacji na telefonach-kamerach.
* **Komunikat głosowy (TTS):** Po zrobieniu zdjęcia system odczekuje 3 sekundy i wypowiada komunikat syntezatorem mowy (*„Smacznego! Zostałeś zarejestrowany w systemie Z.CH.P.T.”*).
* **Blokada ekranu na hasło + Syrena alarmowa:** Wpisanie błędnego hasła lub poruszenie telefonu (czujnik akcelerometru) uruchamia głośną syrenę (wyciszaną hasłem), migający czerwony ekran oraz wykonuje zdjęcia jednocześnie przednim i tylnym obiektywem.
* **Podwójny zapis dowodów:** Zdjęcia zapisują się automatycznie zarówno w pamięci telefonu, jak i w folderze `dowody_zchpt/` na urządzeniu hostującym serwer.
* **Wbudowane lokalne HTTPS:** Serwer samodzielnie generuje certyfikat SSL, dzięki czemu przeglądarki na Androidzie odblokowują dostęp do kamer w sieci lokalnej.

### 🛠️ Wymagania

* **Urządzenie Host (PC z Windows/Linux/macOS lub smartfon z Androidem np. przez Pydroid 3 / Termux):**
  * Python 3.8+
  * Biblioteka `cryptography`
* **Urządzenia Kamery (1 lub więcej telefonów / tabletów z aparatem):**
  * Dowolna współczesna przeglądarka internetowa (Chrome, Firefox) połączona z tym samym domowym Wi-Fi.

### 📦 Instalacja i uruchomienie

1. **Pobierz pliki projektu:**
   ```bash
   git clone https://github.com/xSjrus/Z.CH.P.T.git
   cd Z.CH.P.T

2. Zainstaluj wymaganą bibliotekę SSL:bash

	```bash
	pip install cryptography

4. Zmień domyślne hasło w pliku serwer.py:
Znajdź linijkę const HASLO_DOSTEPU = "1234"; i ustaw własny kod dostępu.

5. Uruchom serwer:
	```bash
	python serwer.py

W konsoli pojawią się dwa adresy:
	• Lokalny dla hosta: https://localhost:8443
	• Sieciowy dla telefonów w Wi-Fi: https://192.168.x.x:8443

5. Połącz urządzenia:
	• Na Hoście otwórz https://localhost:8443 i wybierz Uruchom jako PANEL (Host).
	• Na Telefonach przy choince otwórz https://192.168.x.x:8443 (zaakceptuj lokalny certyfikat: Zaawansowane > Kontynuuj), wybierz numer stanowiska i kliknij Uruchom jako KAMERĘ.
