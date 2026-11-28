"""
Simulasi perangkat IoT (pengganti ESP32).

Fungsi:
1. Membaca suhu (simulasi atau DHT22 asli)
2. Mempublikasikan suhu ke topik MQTT setiap 5 detik
3. Subscribe ke topik kontrol LED dan mengeksekusi perintah
4. Mengirim feedback status LED ke broker

Install dependensi:
    pip install paho-mqtt
"""

import random
import threading
import time

import paho.mqtt.client as mqtt

# ================= KONFIGURASI =================
MQTT_BROKER = "localhost"          # Mosquitto lokal
MQTT_PORT = 1883
MQTT_CLIENT_ID = "PythonDevice-001"

TOPIC_SUHU = "iot/kelas/sensor/suhu"
TOPIC_LED = "iot/kelas/aktuator/led"
TOPIC_STATUS = "iot/kelas/status/led"   # feedback status LED

INTERVAL_PUBLISH = 5               # detik

# ================= STATE GLOBAL =================
led_state = "OFF"                  # status LED saat ini
stop_event = threading.Event()     # sinyal untuk menghentikan thread


# ================= CALLBACK MQTT =================
def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("[MQTT] Terhubung ke broker")
        client.subscribe(TOPIC_LED, qos=0)
        print(f"[MQTT] Subscribe ke topik: {TOPIC_LED}")
        # Kirim status awal LED supaya dashboard langsung sinkron
        client.publish(TOPIC_STATUS, led_state, qos=0, retain=True)
    else:
        print(f"[MQTT] Gagal terhubung, kode: {rc}")


def on_message(client, userdata, msg):
    """Dipanggil setiap ada pesan pada topik yang di-subscribe."""
    global led_state

    payload = msg.payload.decode("utf-8").strip()
    print(f"[MQTT] Pesan masuk [{msg.topic}]: {payload}")

    if msg.topic != TOPIC_LED:
        return

    cmd = payload.upper()
    if cmd in ("ON", "1", "TRUE"):
        led_state = "ON"
        print("[AKTUATOR] LED MENYALA")
    elif cmd in ("OFF", "0", "FALSE"):
        led_state = "OFF"
        print("[AKTUATOR] LED MATI")
    else:
        print(f"[AKTUATOR] Perintah tidak dikenal: {payload}")
        return

    # Kirim feedback status kembali ke broker
    client.publish(TOPIC_STATUS, led_state, qos=0, retain=True)
    print(f"[MQTT] Publish status: {TOPIC_STATUS} -> {led_state}")


def on_disconnect(client, userdata, rc):
    if rc != 0:
        print(f"[MQTT] Terputus (kode: {rc}). Mencoba reconnect otomatis...")


# ================= PEMBACAAN SENSOR =================
def baca_suhu():
    """
    Simulasi pembacaan suhu DHT22.

    Jika menggunakan DHT22 asli di Raspberry Pi, ganti dengan:
        import Adafruit_DHT
        sensor = Adafruit_DHT.DHT22
        pin = 4
        hum, temp = Adafruit_DHT.read_retry(sensor, pin)
        return round(temp, 2) if temp is not None else None
    """
    # Simulasi: suhu acak sekitar 27 C (24.0 - 30.0 C)
    base = 27.0
    noise = random.uniform(-3.0, 3.0)
    return round(base + noise, 2)


# ================= THREAD PUBLISH SENSOR =================
def publish_loop(client):
    """Loop terpisah untuk publish data sensor setiap INTERVAL_PUBLISH detik."""
    while not stop_event.is_set():
        suhu = baca_suhu()
        if suhu is not None:
            client.publish(TOPIC_SUHU, str(suhu), qos=0)
            print(f"[SENSOR] Publish suhu: {TOPIC_SUHU} -> {suhu} °C")
        stop_event.wait(INTERVAL_PUBLISH)


# ================= PEMBUATAN CLIENT =================
def buat_client():
    """Buat client MQTT yang kompatibel dengan paho-mqtt 1.x dan 2.x."""
    try:
        # paho-mqtt 2.x
        client = mqtt.Client(
            mqtt.CallbackAPIVersion.VERSION1,
            client_id=MQTT_CLIENT_ID,
            protocol=mqtt.MQTTv311,
        )
    except AttributeError:
        # paho-mqtt 1.x
        client = mqtt.Client(
            client_id=MQTT_CLIENT_ID,
            protocol=mqtt.MQTTv311,
        )
    return client


# ================= MAIN =================
def main():
    client = buat_client()
    client.on_connect = on_connect
    client.on_message = on_message
    client.on_disconnect = on_disconnect

    # Koneksi ke broker lokal
    print(f"[MQTT] Menghubungkan ke {MQTT_BROKER}:{MQTT_PORT}...")
    try:
        client.connect(MQTT_BROKER, MQTT_PORT, keepalive=60)
    except (ConnectionRefusedError, OSError):
        print("[MQTT] Broker tidak aktif. Jalankan Mosquitto dulu.")
        return

    # Jalankan loop network di background
    client.loop_start()

    # Tunggu sebentar agar koneksi selesai
    time.sleep(1)

    # Jalankan thread publish sensor
    publisher = threading.Thread(target=publish_loop, args=(client,), daemon=True)
    publisher.start()

    try:
        # Loop utama: tunggu interrupt (Ctrl+C)
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[MAIN] Menghentikan program...")
    finally:
        stop_event.set()
        publisher.join(timeout=2)
        client.loop_stop()
        client.disconnect()


if __name__ == "__main__":
    main()