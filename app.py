from flask import Flask, render_template_string, request
import uuid
import urllib.parse
import requests

app = Flask(__name__)

# --- 1. THÔNG TIN NGÂN HÀNG CỦA BẠN ---
BANK_ID = "MB"
ACCOUNT_NO = "0343318887"
ACCOUNT_NAME = "HA NGOC TIEN"

# --- 2. LINK DISCORD WEBHOOK ĐẦY ĐỦ ---
WEBHOOK_DOMAIN = "https://discord.com"
WEBHOOK_PATH = "/api/webhooks/1584666096479506452/xkOd4rW6TfinJ3gkdWfOgn4Kx3y5BZOY6Wc1QAAW8qPSh9QcPaEB8_DhK-V8BfIclJGS"
DISCORD_WEBHOOK_URL = WEBHOOK_DOMAIN + WEBHOOK_PATH

# --- 3. DANH SÁCH 4 SẢN PHẨM CỦA SHOP ---
PRODUCTS = {
    "1": {
        "name": "iPhone 8 64GB (Full chức năng)",
        "price": 1300000,
        "desc": "Máy nguyên bản, đầy đủ mọi chức năng, vân tay nhạy, bản quốc tế 64GB."
    },
    "2": {
        "name": "iPhone XS 64GB Quốc Tế",
        "price": 2200000,
        "desc": "Màn hình OLED sắc nét, Face ID nhạy, ngoại hình đẹp, pin tốt."
    },
    "3": {
        "name": "Cáp Sạc Nhanh iPhone Chính Hãng",
        "price": 100000,
        "desc": "Sạc nhanh ổn định, không nóng máy, bảo hành 6 tháng."
    },
    "4": {
        "name": "Combo sạc nhanh ip 20w",
        "price": 150000,
        "desc": "Sạc nhanh ổn định không nóng máy phù hợp cho các dòng ip từ 6-14."
    }
}

def send_discord_order(order_id, item_name, price, name, phone, address):
    message = (
        f"🛒 **CÓ ĐƠN ĐẶT HÀNG MỚI (ĐỒ CÔNG NGHỆ CŨ)!**\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"📦 **Mã đơn:** `{order_id}`\n"
        f"📱 **Sản phẩm:** {item_name}\n"
        f"💰 **Giá tiền:** {price:,} VNĐ\n"
        f"👤 **Khách hàng:** {name}\n"
        f"📞 **SĐT:** `{phone}`\n"
        f"📍 **Địa chỉ:** {address}\n"
        f"━━━━━━━━━━━━━━━━━━\n"
        f"⏳ *Chờ khách quét mã QR thanh toán...*"
    )
    try:
        requests.post(DISCORD_WEBHOOK_URL, json={"content": message}, timeout=5)
    except Exception as e:
        print("Lỗi gửi Discord:", e)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Đồ Công Nghệ Cũ</title>
    <style>
        body { font-family: -apple-system, sans-serif; background: #f4f4f9; margin: 0; padding: 20px; color: #333; }
        .container { max-width: 450px; margin: auto; background: white; padding: 20px; border-radius: 16px; box-shadow: 0 4px 12px rgba(0,0,0,0.1); }
        h2 { text-align: center; color: #1a1a1a; margin-top: 0; }
        .card { border: 1px solid #e0e0e0; border-radius: 12px; padding: 15px; margin-bottom: 15px; }
        .price { color: #e53935; font-weight: bold; font-size: 20px; margin: 10px 0; }
        .btn { display: block; width: 100%; box-sizing: border-box; padding: 12px; background: #007aff; color: white; text-align: center; text-decoration: none; border-radius: 10px; font-weight: bold; font-size: 16px; border: none; cursor: pointer; }
        .form-group { margin-bottom: 12px; text-align: left; }
        .form-group label { display: block; font-size: 14px; font-weight: bold; margin-bottom: 5px; }
        .form-group input, .form-group textarea { width: 100%; box-sizing: border-box; padding: 10px; border: 1px solid #ccc; border-radius: 8px; font-size: 15px; font-family: inherit; }
        .qr-box { text-align: center; margin-top: 10px; padding: 15px; background: #f9f9fb; border-radius: 12px; }
        .info-box { text-align: left; background: #fff; padding: 12px; border-radius: 8px; border: 1px dashed #ccc; margin: 12px 0; font-size: 14px; line-height: 1.6; }
        img { max-width: 100%; border-radius: 8px; margin: 10px 0; }
    </style>
</head>
<body>
    <div class="container">
        <h2>ĐỒ CÔNG NGHỆ CŨ</h2>

        {% if step == 'list' %}
            {% for id, item in products.items() %}
            <div class="card">
                <h3 style="margin-top:0;">{{ item.name }}</h3>
                <p style="color:#666; font-size:14px; line-height: 1.5;">{{ item.desc }}</p>
                <div class="price">{{ "{:,}".format(item.price) }} VNĐ</div>
                <a href="/checkout?id={{ id }}" class="btn">Đặt Mua Ngay</a>
            </div>
            {% endfor %}

        {% elif step == 'checkout' %}
            <div class="card">
                <h3 style="margin-top:0;">THÔNG TIN GIAO HÀNG</h3>
                <p style="font-size:14px; color:#555;">Sản phẩm: <b>{{ selected_item.name }}</b> - <b style="color:#e53935;">{{ "{:,}".format(selected_item.price) }} VNĐ</b></p>
                <form action="/pay" method="POST">
                    <input type="hidden" name="prod_id" value="{{ prod_id }}">
                    <div class="form-group">
                        <label>Họ và tên người nhận *</label>
                        <input type="text" name="customer_name" required placeholder="Nhập họ tên của bạn...">
                    </div>
                    <div class="form-group">
                        <label>Số điện thoại liên hệ *</label>
                        <input type="tel" name="customer_phone" required placeholder="Nhập số điện thoại...">
                    </div>
                    <div class="form-group">
                        <label>Địa chỉ nhận hàng chi tiết *</label>
                        <textarea name="customer_address" rows="3" required placeholder="Số nhà, thôn/xóm, xã/phường, quận/huyện, tỉnh/thành phố..."></textarea>
                    </div>
                    <button type="submit" class="btn">Tiếp Tục Thanh Toán</button>
                </form>
                <a href="/" class="btn" style="background: #666; margin-top: 10px;">Quay lại</a>
            </div>

        {% elif step == 'pay' %}
            <div class="qr-box">
                <h3 style="margin-top:0; color:#2e7d32;">ĐÃ TẠO ĐƠN HÀNG</h3>
                <div class="info-box">
                    <b>Mã đơn hàng:</b> {{ order_id }}<br>
                    <b>Người nhận:</b> {{ customer_name }}<br>
                    <b>Số điện thoại:</b> {{ customer_phone }}<br>
                    <b>Địa chỉ:</b> {{ customer_address }}
                </div>
                <p>Số tiền cần thanh toán: <b style="color:red; font-size:18px;">{{ "{:,}".format(selected_item.price) }} VNĐ</b></p>
                <img src="{{ qr_url }}" alt="Mã QR Thanh Toán">
                <p style="font-size: 13px; color: #555;">Quét mã QR để chuyển khoản (Nội dung CK tự động điền: <b>{{ order_id }} - {{ customer_phone }}</b>). Chụp lại màn hình sau khi chuyển khoản thành công để shop xác nhận gửi hàng.</p>
                <a href="/" class="btn" style="background: #666; margin-top: 10px;">Về Trang Chủ</a>
            </div>
        {% endif %}
    </div>
</body>
</html>
"""

@app.route('/')
def index():
    return render_template_string(HTML_TEMPLATE, step='list', products=PRODUCTS)

@app.route('/checkout')
def checkout():
    prod_id = request.args.get('id')
    item = PRODUCTS.get(prod_id)
    if not item:
        return "Sản phẩm không tồn tại", 404
    return render_template_string(HTML_TEMPLATE, step='checkout', prod_id=prod_id, selected_item=item)

@app.route('/pay', methods=['POST'])
def pay():
    prod_id = request.form.get('prod_id')
    item = PRODUCTS.get(prod_id)
    if not item:
        return "Sản phẩm không tồn tại", 404

    customer_name = request.form.get('customer_name', '').strip()
    customer_phone = request.form.get('customer_phone', '').strip()
    customer_address = request.form.get('customer_address', '').strip()

    order_id = "DH" + str(uuid.uuid4().hex[:5]).upper()
    
    send_discord_order(order_id, item['name'], item['price'], customer_name, customer_phone, customer_address)
    
    add_info = f"{order_id} {customer_phone}"
    encoded_name = urllib.parse.quote(ACCOUNT_NAME)
    encoded_info = urllib.parse.quote(add_info)
    
    qr_host = "https://vietqr.io"
    qr_url = f"{qr_host}/image/{BANK_ID}-{ACCOUNT_NO}-compact2.png?amount={item['price']}&addInfo={encoded_info}&accountName={encoded_name}"

    return render_template_string(
        HTML_TEMPLATE,
        step='pay',
        selected_item=item,
        order_id=order_id,
        customer_name=customer_name,
        customer_phone=customer_phone,
        customer_address=customer_address,
        qr_url=qr_url
    )

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
