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
        .qr-img { width: 260px; max-width: 100%; height: auto; margin: 15px auto; display: block; border-radius: 10px; border: 1px solid #ddd; }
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
    encoded_name = urllib.parse.quote(ACCOUNT_NAME)
    qr_url = f"https://vietqr.io{BANK_ID}-{ACCOUNT_NO}-compact2.png?amount={item['price']}&addInfo={order_id}&accountName={encoded_name}"
    return render_template_string(CHECKOUT_HTML, item=item, order_id=order_id, qr_url=qr_url)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
