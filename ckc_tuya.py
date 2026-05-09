import paho.mqtt.client as mqtt
import tinytuya
import json
import time
import ssl
import os
from datetime import datetime


# ===== CẤU HÌNH =====

# Tuya device
TUYA_DEVICE_ID = "nhap_device_id"
TUYA_IP = "192.168.x.x"
TUYA_KEY = "nhap_device_key"
TUYA_VERSION = 3.3

# CKC MQTT
MQTT_BROKER = "mqtt.ait.caothang.edu.vn"
MQTT_PORT = 1883
MQTT_USER = "nhap_email"
MQTT_PASS = "nhap_password"
USE_SSL = False

# ===== LẤY MAC =====
def get_mac():
    for iface in ["eth0", "wlan0"]:
        path = f"/sys/class/net/{iface}/address"
        if os.path.exists(path):
            with open(path) as f:
                return f.read().strip().upper()
    import uuid
    mac_raw = hex(uuid.getnode()).replace('0x', '').upper()
    return ':'.join(mac_raw[i:i+2] for i in range(0, 12, 2))

MAC = get_mac()
print(f"[INFO] MAC: {MAC}")

# ===== KẾT NỐI MQTT =====
connected = False

def on_connect(client, userdata, flags, reason_code, properties):
    global connected
    if reason_code == 0:
        connected = True
        print("[MQTT] Connected to CKC server")
        topics = [
            (f"device/{MAC}/command", 0),
            ("device/command", 0),
            ("device/+/command", 0),
            ("device/#", 0),
        ]
        for topic, qos in topics:
            client.subscribe(topic, qos)
            print(f"[MQTT] Subscribed to {topic}")
    else:
        print(f"[MQTT] Connection failed: {reason_code}")

def on_disconnect(client, userdata, rc):
    global connected
    connected = False
    print(f"[MQTT] Disconnected: {rc}")

def on_message(client, userdata, msg):
    try:
        now = datetime.now().strftime("%H:%M:%S")

        payload = json.loads(msg.payload)
        data = payload.get("data", {})

        if "pin" not in data:
            return

        print(f"[{now}] [MQTT] Command topic={msg.topic}, pin={data['pin']}, value={data.get('value')}")

        pin = data.get("pin", "")
        value = data.get("value", 0)

        if pin == "V1":
            print(f"[{now}] [TUYA] Controlling light...")
            d1 = tinytuya.Device(TUYA_DEVICE_ID, TUYA_IP, TUYA_KEY, version=TUYA_VERSION)
            if value == 1:
                d1.turn_on()
                print(f"[{now}] [TUYA] Light ON")
            else:
                d1.turn_off()
                print(f"[{now}] [TUYA] Light OFF")
        else:
            print(f"[{now}] [WARN] Unknown pin: {pin}")
    except Exception as e:
        print(f"[{now}] [ERROR] Command handler: {e}")

client = mqtt.Client(client_id=f"ckc_pi_{MAC.replace(':', '')}", callback_api_version=mqtt.CallbackAPIVersion.VERSION2)
client.username_pw_set(MQTT_USER, MQTT_PASS)

if USE_SSL:
    MQTT_PORT = 8883
    client.tls_set(cert_reqs=ssl.CERT_NONE)
    client.tls_insecure_set(True)
else:
    MQTT_PORT = 1883

client.on_connect = on_connect
client.on_disconnect = on_disconnect
client.on_message = on_message

print(f"[MQTT] Connecting to {MQTT_BROKER}:{MQTT_PORT}...")
client.connect(MQTT_BROKER, MQTT_PORT, 30)
client.loop_start()

for _ in range(10):
    time.sleep(0.5)
    if connected:
        break

if not connected:
    print("[WARN] MQTT not connected, will retry in loop")

# ===== GỬI TELEMETRY =====
telemetry_topic = "device/telemetry"

while True:
    try:
        d = tinytuya.Device(TUYA_DEVICE_ID, TUYA_IP, TUYA_KEY, version=TUYA_VERSION)
        data = d.status()
        dps = data.get('dps', {})

        temp = None
        hum = None
        for dp_id, value in dps.items():
            dp_id = int(dp_id)
            if dp_id == 101:
                temp = value
            elif dp_id == 102:
                hum = value

        if temp is not None:
            if isinstance(temp, int) and temp > 100:
                temp = temp / 10.0
            if isinstance(hum, int) and hum > 100:
                hum = hum / 10.0

            payload = {
                "mac_address": MAC,
                "data": {"TEM": temp, "HUM": hum or 0}
            }
            payload_str = json.dumps(payload)

            if not connected:
                client.connect(MQTT_BROKER, MQTT_PORT, 30)
                client.loop_start()

            result = client.publish(telemetry_topic, payload_str)
            now = datetime.now().strftime("%H:%M:%S")
            print(f"[{now}] Published: TEM={temp}, HUM={hum}")
        else:
            print(f"[TUYA] No temp found. Raw DPS: {dps}")

    except Exception as e:
        print(f"[ERROR] {e}")

    time.sleep(30)
