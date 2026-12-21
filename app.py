from flask import Flask, render_template_string, request
import uuid
import urllib.parse

app = Flask(__name__)

# --- THAY THÔNG TIN NGÂN HÀNG CỦA BẠN VÀO ĐÂY ---
BANK_ID = "MB"                # Mã ngân hàng: MB, VCB, TCB, BIDV, ACB, TPB, VPB...
ACCOUNT_NO = "0343318887"     # Nhập số tài khoản ngân hàng của bạn
ACCOUNT_NAME = "HA NGOC TIEN" # Tên chủ tài khoản viết hoa không dấu
# ------------------------------------------------

PRODUCTS = {
    "1": {
        "name": "iPhone 8 64GB (Full chức năng)",
        "price": 1300000,
        "desc": "Máy nguyên bản, đầy đủ mọi chức năng, vân tay nhạy, bản quốc tế 64GB."
    }
}

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Shop Của Ngọc Tiến</title>
    <style>
        body { font-family: -apple-system, sans-serif; background: #f4f4f9; margin: 0; padding: 20px; color: #333; }
        .container { max-width: 450px; margin: auto; background: white; padding: 20px; border-radius: 16px; box-shadow: 0 4px 12px rgba(0,0,0,0.1); }
        h2 { text-align: center; color: #1a1a1a; margin-top: 0; }
        .card { border: 1px solid #e0e0e0; border-radius: 12px; padding: 15px; margin-bottom: 15px; }
        .price { color: #e53935; font-weight: bold; font-size: 20px; margin: 10px 0; }
        .btn { display: block; width: 100%; box-sizing: border-box; padding: 12px; background: #007aff; color: white; text-align: center; text-decoration: none; border-radius: 10px; font-weight: bold; font-size: 16px; }
        .qr-box { text-align: center; margin-top: 10px; padding: 15px; background: #f9f9fb; border-radius: 12px; }
        img { max-width: 100%; border-radius: 8px; margin: 10px 0; }
    </style>
</head>
<body>
    <div class="container">
        <h2>SHOP CỦA NGỌC TIẾN</h2>
        {% if not qr_url %}
            {% for id, item in products.items() %}
            <div class="card">
                <h3 style="margin-top:0;">{{ item.name }}</h3>
                <p style="color:#666; font-size:14px; line-height: 1.5;">{{ item.desc }}</p>
                <div class="price">{{ "{:,}".format(item.price) }} VNĐ</div>
                <a href="/buy?id={{ id }}" class="btn">Mua Ngay</a>
            </div>
            {% endfor %}
        {% else %}
            <div class="qr-box">
                <h3 style="margin-top:0;">THANH TOÁN ĐƠN HÀNG</h3>
                <p>Sản phẩm: <b>{{ selected_item.name }}</b></p>
                <p>Số tiền: <b style="color:red">{{ "{:,}".format(selected_item.price) }} VNĐ</b></p>
                <p>Nội dung CK: <b>{{ order_id }}</b></p>
                <img src="{{ qr_url }}" alt="Mã QR Thanh Toán">
                <p style="font-size: 13px; color: #666;">Mở App Ngân hàng bất kỳ để quét mã. Hệ thống đã tự điền sẵn 1.300.000đ và mã đơn hàng.</p>
                <a href="/" class="btn" style="background: #666; margin-top: 10px;">Quay lại</a>
            </div>
        {% endif %}
    </div>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE, products=PRODUCTS, qr_url=None)

@app.route('/buy')
def buy():
    prod_id = request.args.get('id')
    item = PRODUCTS.get(prod_id)
    if not item:
        return "Sản phẩm không tồn tại", 404
    
    order_id = "DH" + str(uuid.uuid4().hex[:6]).upper()
    encoded_name = urllib.parse.quote(ACCOUNT_NAME)
    qr_url = f"https://vietqr.io{BANK_ID}-{ACCOUNT_NO}-compact2.png?amount={item['price']}&addInfo={order_id}&accountName={encoded_name}"
    
    return render_template_string(HTML_TEMPLATE, selected_item=item, order_id=order_id, qr_url=qr_url)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
