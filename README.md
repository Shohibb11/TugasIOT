# Tugas Praktek 9: REST API Node-RED IoT Dashboard

Proyek ini merupakan implementasi IoT Dashboard berbasis web yang terhubung dengan Node-RED REST API dan MQTT Broker (Mosquitto) untuk pemantauan data sensor suhu/kelembaban secara real-time serta eksekusi kontrol perangkat (lampu).

---

## 🏛 Arsitektur Sistem

1. **Broker MQTT**: Mosquitto (`localhost:1883`)
   - `iot/sensor` (Subscribe data dari sensor/simulator)
   - `iot/kontrol` (Publish status kontrol dari dashboard)
2. **Backend**: Node-RED (`http://localhost:1880`)
   - `GET /api/suhu` - Mengambil telemetry suhu & kelembaban terbaru
   - `GET /api/history` - Mengambil 10 riwayat data sensor terakhir
   - `POST /api/kontrol` - Menerima payload `{ "lampu": "ON" }` atau `{ "lampu": "OFF" }`
3. **Frontend**: Custom Dashboard (`dashboard.html`)
   - Interface HTML/CSS/JavaScript berbasis Fetch API untuk polling data dan mengirimkan perintah kontrol

---

## 📁 File dalam Repository

- `dashboard.html` — Antarmuka web IoT Dashboard.
- `flows.json` — Export flow Node-RED yang memuat endpoint REST API dan penanganan CORS.
- `simulasi_esp32.py` — Skrip simulator untuk mengirimkan data dummy sensor ke broker MQTT.
- `README.md` — Dokumentasi proyek.

---

## 🚀 Cara Menjalankan Proyek

1. **Jalankan Broker MQTT**:
   Pastikan service Mosquitto berjalan pada port `1883`.

2. **Import Flow ke Node-RED**:
   - Buka Node-RED (`http://localhost:1880`).
   - Klik menu garis tiga (`☰`) di pojok kanan atas → **Import**.
   - Pilih file `flows.json` yang ada di repository ini, lalu klik **Deploy**.

3. **Jalankan Simulator ESP32**:
   Eksekusi skrip simulator Python untuk mulai mempublikasikan data sensor:
   ```bash
   python simulasi_esp32.py