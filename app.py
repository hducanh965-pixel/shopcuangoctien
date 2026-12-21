from flask import Flask, render_template_string
import uuid
import urllib.parse

app = Flask(__name__)

# --- THÔNG TIN NGÂN HÀNG CỦA BẠN ---
BANK_ID = "MB"
ACCOUNT_NO = "0343318887"
ACCOUNT_NAME = "HA NGOC TIEN"
# ------------------------------------

PRODUCTS = {
    "1": {
        "name": "iPhone 8 64GB (Full chức năng)",
        "price": 1300000,
        "desc": "Máy nguyên bản, đầy đủ chức năng, vân tay nhạy."
    }
}

def build_vietqr_emv(account_no, amount, add_info):
    def f(tag, val):
        return f"{tag}{len(val):02d}{val}"
    
    bank_info = f("00", "970422") + f("01", account_no)
    merchant_acc = f("00", "A000000727") + f("01", bank_info) + f("02", "QRIBFTTA")
    add_data = f("08", add_info)
    
    payload = (
        f("00", "01") +
        f("01", "12") +
        f("38", merchant_acc) +
        f("53", "704") +
        f("54", str(amount)) +
        f("58", "VN") +
        f("62", add_data) +
        "6304"
    )
    
    crc = 0xFFFF
    for ch in payload:
        crc ^= ord(ch) << 8
        for _ in range(8):
            if crc & 0x8000:
                crc = (crc << 1) ^ 0x1021
            else:
                crc <<= 1
            crc &= 0xFFFF
    return payload + f"{crc:04X}"

HOME_HTML = """
<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>SHOP CỦA NGỌC TIẾN</title>
    <style>
        body { font-family: -apple-system, BlinkMacSystemFont, sans-serif; background: #f4f4f9; margin: 0; padding: 20px; display: flex; justify-content: center; }
        .container { max-width: 450px; width: 100%; background: #fff; padding: 25px; border-radius: 16px; box-shadow: 0 4px 15px rgba(0,0,0,0.08); text-align: center; }
        h1 { color: #222; font-size: 24px; margin-bottom: 20px; }
        .card { border: 1px solid #eee; border-radius: 12px; padding: 20px; margin-bottom: 15px; background: #fafafa; }
        .price { color: #e53935; font-size: 20px; font-weight: bold; margin: 10px 0; }
        .btn { display: inline-block; width: 100%; padding: 14px 0; background: #2e7d32; color: #fff; text-decoration: none; border-radius: 10px; font-weight: bold; font-size: 16px; }
    </style>
</head>
<body>
    <div class="container">
        <h1>SHOP CỦA NGỌC TIẾN</h1>
        {% for pid, item in products.items() %}
        <div class="card">
            <h2>{{ item.name }}</h2>
            <p style="color: #555;">{{ item.desc }}</p>
            <div class="price">{{ "{:,}".format(item.price) }} VNĐ</div>
            <a href="/checkout/{{ pid }}" class="btn">Mua ngay</a>
        </div>
        {% endfor %}
    </div>
</body>
</html>
"""

CHECKOUT_HTML = """
<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Thanh toán - SHOP CỦA NGỌC TIẾN</title>
    <style>
        body { font-family: -apple-system, BlinkMacSystemFont, sans-serif; background: #f4f4f9; margin: 0; padding: 20px; display: flex; justify-content: center; }
        .container { max-width: 450px; width: 100%; background: #fff; padding: 25px; border-radius: 16px; box-shadow: 0 4px 15px rgba(0,0,0,0.08); text-align: center; }
        h1 { color: #222; font-size: 24px; margin-bottom: 10px; }
        h2 { color: #333; font-size: 18px; margin-bottom: 20px; }
        .box { background: #f8f9fa; padding: 20px; border-radius: 12px; border: 1px solid #e9ecef; }
        .amount { color: #e53935; font-weight: bold; font-size: 18px; }
        .qr-img { width: 240px; height: 240px; margin: 15px auto; display: block; border-radius: 10px; border: 1px solid #ddd; background: #fff; padding: 10px; }
        .note { font-size: 13px; color: #666; line-height: 1.5; margin: 15px 0; }
        .btn-back { display: block; width: 100%; padding: 14px 0; background: #5a5255; color: #fff; text-decoration: none; border-radius: 10px; font-weight: bold; font-size: 16px; }
    </style>
</head>
<body>
    <div class="container">
        <h1>SHOP CỦA NGỌC TIẾN</h1>
        <div class="box">
            <h2>THANH TOÁN ĐƠN HÀNG</h2>
            <p>Sản phẩm: <strong>{{ item.name }}</strong></p>
            <p>Số tiền: <span class="amount">{{ "{:,}".format(item.price) }} VNĐ</span></p>
            <p>Nội dung CK: <strong>{{ order_id }}</strong></p>
            <p style="font-size: 14px; color: #444;">MBBank: <strong>{{ account_no }}</strong> - {{ account_name }}</p>
            
            <img src="{{ qr_url }}" alt="Mã QR Thanh Toán" class="qr-img">
            
            <p class="note">Mở App Ngân hàng bất kỳ để quét mã. Hệ thống đã tự điền sẵn {{ "{:,}".format(item.price) }}đ và mã đơn hàng.</p>
            <a href="/" class="btn-back">Quay lại</a>
        </div>
    </div>
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HOME_HTML, products=PRODUCTS)

@app.route("/checkout/<pid>")
def checkout(pid):
    item = PRODUCTS.get(pid, PRODUCTS["1"])
    order_id = "DH" + uuid.uuid4().hex[:6].upper()
    emv_data = build_vietqr_emv(ACCOUNT_NO, item['price'], order_id)
    encoded_qr = urllib.parse.quote(emv_data)
    domain = "api" + chr(46) + "qrserver" + chr(46) + "com"
    qr_url = "https://" + domain + "/v1/create-qr-code/?size=250x250&data=" + encoded_qr
    return render_template_string(CHECKOUT_HTML, item=item, order_id=order_id, qr_url=qr_url, account_no=ACCOUNT_NO, account_name=ACCOUNT_NAME)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
