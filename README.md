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



🇬🇧 English Version

Z.CH.P.T. is a multi-camera Christmas tree monitoring system running entirely over your local Wi-Fi network (with zero external servers or cloud dependencies). It turns spare Android smartphones into wireless camera traps that catch anyone sneaking candy off the tree, play a voice alert, and instantly send evidence photos to the Command Panel.

🚀 Key Features

• Multi-Camera Support: Connect multiple phones at the same time (e.g., Camera 1 and Camera 2 placed in a cross-angle setup around the tree) to a single local host.
• Real-Time Motion Detection: Browser-based frame difference analysis — no extra apps needed on the camera devices.
• Voice Alert (TTS): After snapping a photo, the system waits 3 seconds and speaks a custom message via Text-to-Speech.
• Password Lock Screen + Alarm Siren: Entering a wrong password or moving/picking up the phone (via accelerometer) triggers a loud siren (mutable only with the password), a flashing red screen, and captures photos using both front and rear cameras.
• Dual Evidence Storage: Photos are automatically saved locally on the camera phone as well as inside the dowody_zchpt/ folder on the host machine.
• Built-in Local HTTPS: Automatically generates a self-signed SSL certificate so mobile browsers allow camera access over the local network.

🛠️ Requirements

• Host Device (Windows/Linux/macOS PC or an Android smartphone running Pydroid 3 / Termux):
	• Python 3.8+
	• cryptography library
• Camera Devices (1 or more smartphones/tablets with a camera):
	• Any modern web browser (Chrome, Firefox) connected to the same local Wi-Fi network.

📦 Installation & Setup

1. Clone the repository:
	```bash
	git clone https://github.com/xSjrus/Z.CH.P.T.git
	cd Z.CH.P.T

3. Install the required SSL library
	```bash
	pip install cryptography

5. Change the default password in serwer.py:
Locate const HASLO_DOSTEPU = "1234"; and set your own passcode.

6. Start the server
	```bash
	python serwer.py
Two addresses will appear in the terminal:
	• Local host URL: https://localhost:8443
	• Local network URL for phones: https://192.168.x.x:8443

7. Connect your devices:
	• On the Host, open https://localhost:8443 and select Command Panel (Host).
	• On the Camera phones, open https://192.168.x.x:8443 (accept the self-signed certificate warning via Advanced > Proceed), choose the camera station, and tap Start as CAMERA.
