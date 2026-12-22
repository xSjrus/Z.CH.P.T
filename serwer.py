from http.server import HTTPServer, BaseHTTPRequestHandler
import socket
import json
import ssl
import os
import base64
import datetime

try:
    from cryptography import x509
    from cryptography.x509.oid import NameOID
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.primitives.asymmetric import rsa
    MA_CRYPTO = True
except ImportError:
    MA_CRYPTO = False

dowody = []
FOLDER_ZAPISU = "dowody_zchpt"
os.makedirs(FOLDER_ZAPISU, exist_ok=True)

HTML_STRONA = """<!DOCTYPE html>
<html lang="pl">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Z.CH.P.T. - Lokalny HTTPS</title>
  <style>
    body { font-family: sans-serif; text-align: center; background: #111; color: #fff; margin: 0; padding: 14px; }
    .box { background: #1c1c1c; border: 1px solid #333; border-radius: 12px; padding: 14px; max-width: 460px; margin: 12px auto; }
    button { padding: 13px 16px; font-size: 15px; background: #2ecc71; color: #000; border: none; border-radius: 8px; font-weight: bold; margin: 5px 3px; cursor: pointer; }
    button.alt { background: #3498db; color: #fff; }
    button.warn { background: #f1c40f; color: #000; }
    button.lock { background: #e74c3c; color: #fff; }
    input, select { padding: 12px; font-size: 16px; border-radius: 8px; border: 1px solid #555; background: #222; color: #fff; margin: 6px 0; width: 85%; max-width: 280px; text-align: center; }
    video { width: 100%; border: 3px solid #2ecc71; border-radius: 10px; margin-top: 10px; }
    #status { color: #2ecc71; font-weight: bold; margin: 10px 0; }
    #infoKamery { color: #aaa; font-size: 13px; margin: 6px 0; }
    #galeria { display: flex; flex-direction: column; gap: 14px; align-items: center; margin-top: 14px; }
    .karta { background: #1e1e1e; padding: 10px; border-radius: 10px; max-width: 440px; width: 100%; border: 1px solid #444; }
    .karta.alarm { border: 2px solid #e74c3c; background: #2c1212; }
    .karta img { width: 100%; border-radius: 8px; }
    .karta p { margin: 8px 0 0; color: #f1c40f; font-weight: bold; }
    .ukryty { display: none !important; }
    #ekranBlokady {
      position: fixed; top: 0; left: 0; width: 100%; height: 100%;
      background: rgba(10, 10, 10, 0.97); z-index: 9999;
      display: flex; flex-direction: column; justify-content: center; align-items: center;
      padding: 20px; box-sizing: border-box;
    }
    .miganieAlarm { animation: alarmTlo 0.4s infinite alternate; }
    @keyframes alarmTlo {
      from { background: rgba(140, 0, 0, 0.97); }
      to { background: rgba(15, 15, 15, 0.97); }
    }
    #bladHasla { color: #ff6b6b; font-weight: bold; min-height: 24px; margin-top: 10px; font-size: 17px; }
  </style>
</head>
<body>
  <h2>🎄 Z.CH.P.T. — System Alarmowy</h2>
  <p id="status">Połączono lokalnie! Wybierz rolę:</p>

  <div id="wyborRoli" class="box">
    <select id="nazwaStanowiska">
      <option value="KAMERA 1 (Lewa strona)">📷 Kamera 1 (Lewa strona)</option>
      <option value="KAMERA 2 (Prawa strona)">📷 Kamera 2 (Prawa strona)</option>
      <option value="KAMERA 3 (Dodatkowa)">📷 Kamera 3 (Dodatkowa)</option>
    </select><br>
    <button onclick="uruchomKamereTryb()">📷 Uruchom jako KAMERĘ</button><br>
    <button class="alt" onclick="uruchomOdbiornikTryb()">🖥️ Uruchom jako PANEL (Host)</button>
  </div>

  <div id="panelKamery" class="box ukryty">
    <h3 id="tytulKamery">Tryb Kamery</h3>
    <p id="infoKamery">Szukam kamer...</p>
    <button class="warn" onclick="ustawKamere('environment')">Wymuś TYŁ</button>
    <button class="warn" onclick="ustawKamere('user')">Wymuś PRZÓD</button>
    <button onclick="zrobZdjecie(true, 'Test ręczny')">Testowe zdjęcie</button><br>
    <button class="lock" onclick="zablokujEkran()">🔒 Zablokuj ekran (Hasło)</button>
    <button id="btnWyciszKamera" class="alt ukryty" onclick="wyciszHaslem()">🔇 Wycisz alarm (Hasło)</button>
    <video id="video" autoplay playsinline></video>
    <canvas id="canvas" style="display:none;"></canvas>
  </div>

  <div id="panelOdbiornika" class="box ukryty">
    <h3>🖥️ Panel Dowodzenia (Host)</h3>
    <p style="color:#aaa;">Zdjęcia zapisują się automatycznie na telefonie oraz w folderze <b>dowody_zchpt</b> na hoście.</p>
    <button class="lock" onclick="wyciszHaslem()">🔇 Wycisz syrenę (Hasło)</button>
  </div>

  <div id="sekcjaGalerii" class="ukryty">
    <h3>📸 Złapane dowody (<span id="licznik">0</span>)</h3>
    <div id="galeria"></div>
  </div>

  <div id="ekranBlokady" class="ukryty">
    <h2>🔒 Z.CH.P.T. — STRAŻNIK AKTYWNY</h2>
    <p style="color:#ccc;">Wpisz hasło, aby wyciszyć alarm i odblokować:</p>
    <input type="password" id="poleHasla" placeholder="Wpisz hasło..."><br>
    <button onclick="odblokujEkran()">Odblokuj / Wycisz</button>
    <p id="bladHasla"></p>
  </div>

  <script>
    // DOMYŚLNE HASŁO (ZMIEŃ NA WŁASNE PRZED URUCHOMIENIEM):
    const HASLO_DOSTEPU = "1234";

    const statusEl = document.getElementById('status');
    const infoKameryEl = document.getElementById('infoKamery');
    const video = document.getElementById('video');
    const canvas = document.getElementById('canvas');
    const ctx = canvas.getContext('2d');
    const galeria = document.getElementById('galeria');
    const licznikEl = document.getElementById('licznik');

    let nazwaKamery = "KAMERA 1";
    let aktualnyKierunek = "environment";
    let stream = null;
    let poprzedniaKlatka = null;
    let blokada = false;
    let ekranZablokowany = false;
    let licznik = 0;
    let ostatnieId = 0;
    let audioCtx = null;
    let interwalSyreny = null;

    function uruchomSyrene() {
      const btnKam = document.getElementById('btnWyciszKamera');
      if (btnKam) btnKam.classList.remove('ukryty');
      if (interwalSyreny) return;
      try {
        audioCtx = new (window.AudioContext || window.webkitAudioContext)();
        let wysoki = true;
        interwalSyreny = setInterval(() => {
          if (!audioCtx) return;
          const osc = audioCtx.createOscillator();
          const gain = audioCtx.createGain();
          osc.type = "sawtooth";
          osc.frequency.value = wysoki ? 920 : 620;
          wysoki = !wysoki;
          gain.gain.value = 0.4;
          osc.connect(gain);
          gain.connect(audioCtx.destination);
          osc.start();
          osc.stop(audioCtx.currentTime + 0.35);
        }, 400);
      } catch (e) {}
    }

    function zatrzymajSyrene() {
      if (interwalSyreny) { clearInterval(interwalSyreny); interwalSyreny = null; }
      document.getElementById('ekranBlokady').classList.remove('miganieAlarm');
      const btnKam = document.getElementById('btnWyciszKamera');
      if (btnKam) btnKam.classList.add('ukryty');
    }

    function wyciszHaslem() {
      const wpisane = prompt("🔒 Podaj hasło, aby wyciszyć syrenę:");
      if (wpisane === null) return;
      if (wpisane.trim() === HASLO_DOSTEPU) {
        zatrzymajSyrene();
        statusEl.textContent = "🔇 Alarm wyciszony poprawnym hasłem.";
      } else {
        alert("❌ Błędne hasło! Syrena nadal wyje.");
        uruchomSyrene();
      }
    }

    function powiedzKomunikat(tekst) {
      try {
        if ('speechSynthesis' in window) {
          window.speechSynthesis.cancel();
          const mowa = new SpeechSynthesisUtterance(tekst);
          mowa.lang = 'pl-PL';
          window.speechSynthesis.speak(mowa);
        }
      } catch (e) {}
    }

    function zablokujEkran() {
      ekranZablokowany = true;
      document.getElementById('ekranBlokady').classList.remove('ukryty');
      document.getElementById('poleHasla').value = "";
      document.getElementById('bladHasla').textContent = "";
      if (document.documentElement.requestFullscreen) document.documentElement.requestFullscreen().catch(() => {});
    }

    function odblokujEkran() {
      if (document.getElementById('poleHasla').value.trim() === HASLO_DOSTEPU) {
        ekranZablokowany = false;
        zatrzymajSyrene();
        document.getElementById('ekranBlokady').classList.add('ukryty');
        if (document.fullscreenElement && document.exitFullscreen) document.exitFullscreen().catch(() => {});
      } else {
        document.getElementById('bladHasla').textContent = "🚨 BŁĘDNE HASŁO! ALARM!";
        document.getElementById('ekranBlokady').classList.add('miganieAlarm');
        document.getElementById('poleHasla').value = "";
        uruchomSyrene();
        powiedzKomunikat("Uwaga! Wpisano błędne hasło. Zdjęcie intruza zapisane.");
        zrobZdjecieZ2Kamer("🚨 BŁĘDNE HASŁO!");
      }
    }

    async function uruchomKamereTryb() {
      nazwaKamery = document.getElementById('nazwaStanowiska').value;
      document.getElementById('wyborRoli').classList.add('ukryty');
      document.getElementById('panelKamery').classList.remove('ukryty');
      document.getElementById('sekcjaGalerii').classList.remove('ukryty');
      document.getElementById('tytulKamery').textContent = nazwaKamery;
      statusEl.textContent = "✅ " + nazwaKamery + " gotowa!";
      try { const tmp = new (window.AudioContext || window.webkitAudioContext)(); tmp.resume(); } catch (e) {}
      await ustawKamere('environment');
      wlaczCzujnikPoruszeniaTelefonu();
      setInterval(sprawdzRuch, 500);
    }

    function wlaczCzujnikPoruszeniaTelefonu() {
      let ostatniWstrzas = 0;
      window.addEventListener('devicemotion', (event) => {
        const acc = event.acceleration || event.accelerationIncludingGravity;
        if (!acc) return;
        const sila = event.acceleration && event.acceleration.x !== null
          ? Math.abs(acc.x) + Math.abs(acc.y) + Math.abs(acc.z)
          : Math.abs(Math.sqrt(acc.x*acc.x + acc.y*acc.y + acc.z*acc.z) - 9.8);
        if (sila > 4.5 && Date.now() - ostatniWstrzas > 6000) {
          ostatniWstrzas = Date.now();
          uruchomSyrene();
          if (ekranZablokowany) document.getElementById('ekranBlokady').classList.add('miganieAlarm');
          powiedzKomunikat("Alarm! Nie ruszaj telefonu strażnika choinki!");
          zrobZdjecieZ2Kamer("🚨 RUSZONO TELEFONEM!");
        }
      });
    }

    async function ustawKamere(kierunek) {
      aktualnyKierunek = kierunek;
      if (stream) stream.getTracks().forEach(t => t.stop());
      poprzedniaKlatka = null;
      try {
        stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: { exact: kierunek } }, audio: false });
        video.srcObject = stream;
        infoKameryEl.textContent = "Obiektyw: " + (kierunek === 'environment' ? 'TYLNY' : 'PRZEDNI');
      } catch (e1) {
        try {
          const urzadzenia = await navigator.mediaDevices.enumerateDevices();
          const kamery = urzadzenia.filter(d => d.kind === 'videoinput');
          let wybrana = kamery.length > 1 ? (kierunek === 'environment' ? kamery[kamery.length - 1] : kamery[0]) : kamery[0];
          const opcje = wybrana && wybrana.deviceId ? { video: { deviceId: { exact: wybrana.deviceId } }, audio: false } : { video: true, audio: false };
          stream = await navigator.mediaDevices.getUserMedia(opcje);
          video.srcObject = stream;
          infoKameryEl.textContent = kamery.length <= 1 ? "Przeglądarka widzi 1 obiektyw." : "Przełączono obiektyw.";
        } catch (e2) {
          infoKameryEl.textContent = "Błąd kamery: " + e2.message;
        }
      }
    }

    function sprawdzRuch() {
      if (!video.videoWidth || blokada) return;
      canvas.width = video.videoWidth;
      canvas.height = video.videoHeight;
      ctx.drawImage(video, 0, 0);
      const obecna = ctx.getImageData(0, 0, canvas.width, canvas.height).data;
      if (poprzedniaKlatka) {
        let roznice = 0;
        for (let i = 0; i < obecna.length; i += 40) {
          if (Math.abs(obecna[i] - poprzedniaKlatka[i]) > 35) roznice++;
        }
        if (roznice > 450) {
          zrobZdjecie(false, "🎄 Ruch przy cukierkach");
          setTimeout(() => {
            powiedzKomunikat("Smacznego! Zostałeś zarejestrowany w systemie Z.CH.P.T.");
          }, 3000);
        }
      }
      poprzedniaKlatka = new Uint8ClampedArray(obecna);
    }

    async function zrobZdjecieZ2Kamer(powod) {
      if (blokada) return;
      blokada = true;
      const zapamietany = aktualnyKierunek;
      wykonajKlatke(powod + " [Obiektyw 1]", true);
      const drugi = zapamietany === "environment" ? "user" : "environment";
      await ustawKamere(drugi);
      setTimeout(() => {
        wykonajKlatke(powod + " [Obiektyw 2]", true);
        setTimeout(async () => { await ustawKamere(zapamietany); blokada = false; }, 800);
      }, 900);
    }

    function zrobZdjecie(testowe, powod) {
      if (!video.videoWidth || blokada) return;
      blokada = true;
      wykonajKlatke(powod || "Ruch", false);
      setTimeout(() => { blokada = false; }, testowe ? 1000 : 5000);
    }

    function wykonajKlatke(powod, czyAlarm) {
      if (!video.videoWidth) return;
      const czas = new Date().toLocaleString('pl-PL');
      const skala = 420 / video.videoWidth;
      canvas.width = 420;
      canvas.height = Math.round(video.videoHeight * skala);
      ctx.drawImage(video, 0, 0, canvas.width, canvas.height);

      ctx.fillStyle = czyAlarm ? "rgba(180, 0, 0, 0.85)" : "rgba(0, 0, 0, 0.75)";
      ctx.fillRect(4, canvas.height - 44, 412, 40);
      ctx.fillStyle = "#fff";
      ctx.font = "bold 13px sans-serif";
      ctx.fillText(nazwaKamery + " | " + powod, 10, canvas.height - 26);
      ctx.fillStyle = "#f1c40f";
      ctx.fillText("Z.CH.P.T. | " + czas, 10, canvas.height - 9);

      const obraz = canvas.toDataURL('image/jpeg', 0.65);

      try {
        const link = document.createElement('a');
        link.href = obraz;
        link.download = "ZCHPT_" + Date.now() + ".jpg";
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
      } catch (e) {}

      dodajDoGalerii(obraz, czas, nazwaKamery, powod, czyAlarm);

      const xhr = new XMLHttpRequest();
      xhr.open("POST", "/wyslij", true);
      xhr.setRequestHeader("Content-Type", "application/json");
      xhr.onload = function() {
        if (xhr.status === 200) statusEl.textContent = "✅ Zapisano na telefonie i wysłano do hosta (" + czas + ")";
      };
      xhr.onerror = function() {
        statusEl.textContent = "💾 Zapisano na telefonie (brak połączenia z hostem)";
      };
      xhr.send(JSON.stringify({ obraz: obraz, czas: czas, kamera: nazwaKamery, powod: powod, alarm: czyAlarm }));
    }

    function uruchomOdbiornikTryb() {
      document.getElementById('wyborRoli').classList.add('ukryty');
      document.getElementById('panelOdbiornika').classList.remove('ukryty');
      document.getElementById('sekcjaGalerii').classList.remove('ukryty');
      statusEl.textContent = "✅ Nasłuchuję lokalny serwer...";
      setInterval(async () => {
        try {
          const res = await fetch("/dowody");
          const lista = await res.json();
          for (const item of lista) {
            if (item.id > ostatnieId) {
              ostatnieId = item.id;
              dodajDoGalerii(item.obraz, item.czas, item.kamera || "KAMERA", item.powod || "", item.alarm);
              statusEl.textContent = "🚨 NOWY DOWÓD: " + item.kamera + " (" + item.czas + ")";
              if (item.alarm) uruchomSyrene();
            }
          }
        } catch (e) {}
      }, 2000);
    }

    function dodajDoGalerii(obraz, czas, zrodlo, powod, czyAlarm) {
      licznik++;
      licznikEl.textContent = licznik;
      const karta = document.createElement('div');
      karta.className = czyAlarm ? 'karta alarm' : 'karta';
      karta.innerHTML = `<img src="${obraz}" alt="Dowód"><p>📍 ${zrodlo} — ${powod}<br>#${licznik} (${czas})</p>`;
      galeria.prepend(karta);
    }
  </script>
</body>
</html>"""

def pobierz_lokalne_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
    except Exception:
        ip = "127.0.0.1"
    finally:
        s.close()
    return ip

def przygotuj_certyfikat_python():
    if os.path.exists("cert.pem") and os.path.exists("key.pem"):
        return True
    if not MA_CRYPTO:
        return False
    klucz = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    podmiot = wystawca = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "ZCHPT Local")])
    cert = (
        x509.CertificateBuilder()
        .subject_name(podmiot)
        .issuer_name(wystawca)
        .public_key(klucz.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(datetime.datetime.now(datetime.timezone.utc))
        .not_valid_after(datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(days=365))
        .sign(klucz, hashes.SHA256())
    )
    with open("key.pem", "wb") as f:
        f.write(klucz.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.TraditionalOpenSSL, serialization.NoEncryption()))
    with open("cert.pem", "wb") as f:
        f.write(cert.public_bytes(serialization.Encoding.PEM))
    return True

class SerwerZCHPT(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/dowody":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(dowody).encode("utf-8"))
        else:
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write(HTML_STRONA.encode("utf-8"))

    def do_POST(self):
        if self.path == "/wyslij":
            try:
                dlugosc = int(self.headers.get("Content-Length", 0))
                body = self.rfile.read(dlugosc).decode("utf-8")
                pakiet = json.loads(body)
                pakiet["id"] = len(dowody) + 1
                dowody.append(pakiet)

                _, zakodowane = pakiet["obraz"].split(",", 1)
                nazwa_pliku = os.path.join(FOLDER_ZAPISU, f"dowod_{pakiet['id']}.jpg")
                with open(nazwa_pliku, "wb") as f:
                    f.write(base64.b64decode(zakodowane))

                print(f"[ZAPISANO DOWOD #{pakiet['id']}] {pakiet.get('kamera')} -> {nazwa_pliku}")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(b'{"status":"ok"}')
            except Exception as e:
                print("Blad:", e)
                self.send_response(500)
                self.end_headers()

    def log_message(self, format, *args):
        pass

try:
    ip = pobierz_lokalne_ip()
    port = 8443
    serwer = HTTPServer(("0.0.0.0", port), SerwerZCHPT)

    if przygotuj_certyfikat_python():
        kontekst = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        kontekst.load_cert_chain(certfile="cert.pem", keyfile="key.pem")
        serwer.socket = kontekst.wrap_socket(serwer.socket, server_side=True)
        protokol = "https"
    else:
        protokol = "http"
        print("UWAGA: Wpisz 'pip install cryptography' w cmd, aby wlaczyc lokalne HTTPS dla aparatu!")

    print("====================================================")
    print("SERWER Z.CH.P.T. DZIALA!")
    print(f"Na Hoscie otworz:    {protokol}://localhost:{port}")
    print(f"Na telefonach wpisz: {protokol}://{ip}:{port}")
    print("====================================================")
    serwer.serve_forever()
except Exception as blad:
    print("WYSTAPIL BLAD:", blad)
    input("Nacisnij Enter, aby zamknac...")
