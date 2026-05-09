# CKC Tuya - IoT Bridge

Đọc dữ liệu từ thiết bị Tuya WiFi và gửi lên Server IoT Cao Thắng (MQTT).

## Yêu cầu

- Python 3.8+
- Thiết bị Tuya WiFi trên cùng mạng LAN
- Kết nối internet

## Cài đặt

```bash
git clone <repo-url> ckc_tuya
cd ckc_tuya
python3 -m venv venv
source venv/bin/activate      # Linux/macOS
pip install -r requirements.txt
```

## Cấu hình

Sửa 4 thông số thiết bị Tuya trong `ckc_tuya.py`:

```python
TUYA_DEVICE_ID = "..."    # ID thiết bị Tuya
TUYA_IP = "192.168.x.x"  # IP thiết bị Tuya
TUYA_KEY = "..."          # Key thiết bị Tuya
TUYA_VERSION = 3.3
```

Và thông tin MQTT từ [ait.caothang.edu.vn](https://ait.caothang.edu.vn) → Hồ sơ:

```python
MQTT_USER = "email_của_bạn"
MQTT_PASS = "mật_khẩu"
```

## Chạy

```bash
source venv/bin/activate
python3 ckc_tuya.py
```

Chạy nền:

```bash
nohup python3 ckc_tuya.py > log.txt 2>&1 &
```

## Lấy thông số thiết bị Tuya

```bash
pip install tinytuya
python -m tinytuya.scan
```

Quét mạng LAN để tìm thiết bị. Bấm reset trên thiết bị nếu không thấy.

## License

MIT
