import os
import sys
import subprocess
import sqlite3
import qrcode
from flask import Flask, render_template_string, request
import threading
import webbrowser

# ---------------------------
# 1. Eksik kütüphaneleri yükle
# ---------------------------
def install_missing_packages():
    packages = ["flask", "qrcode[pil]"]
    for package in packages:
        try:
            __import__(package.split("[")[0])
        except ImportError:
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])

install_missing_packages()

# ---------------------------
# 2. Veritabanı ve menü
# ---------------------------
conn = sqlite3.connect("menu.db")
c = conn.cursor()
c.execute("""
CREATE TABLE IF NOT EXISTS menu (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    price REAL
)
""")
c.execute("SELECT COUNT(*) FROM menu")
if c.fetchone()[0] == 0:
    c.execute("INSERT INTO menu (name, price) VALUES ('Türk Kahvesi', 30)")
    c.execute("INSERT INTO menu (name, price) VALUES ('Latte', 40)")
    c.execute("INSERT INTO menu (name, price) VALUES ('Çay', 15)")
    c.execute("INSERT INTO menu (name, price) VALUES ('Filtre Kahve', 35)")
    c.execute("INSERT INTO menu (name, price) VALUES ('Mocha', 45)")
conn.commit()
conn.close()

# ---------------------------
# 3. QR kod üret
# ---------------------------
url = "http://127.0.0.1:5000/menu?masa=1"
img = qrcode.make(url)
img.save("masa1_qr.png")
print("Masa 1 QR kodu 'masa1_qr.png' olarak kaydedildi.")

# ---------------------------
# 4. Flask uygulaması
# ---------------------------
app = Flask(__name__)

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="tr">
<head>
    <meta charset="UTF-8">
    <title>Kafe Menü</title>
    <style>
        body {
            font-family: 'Segoe UI', sans-serif;
            background: #fdf6e3;
            margin: 0; padding: 0;
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
        }
        .menu-container {
            background: white;
            padding: 30px;
            border-radius: 20px;
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
            width: 350px;
            text-align: center;
        }
        h1 {
            margin: 0 0 10px;
            color: #b58900;
        }
        h2 {
            margin: 10px 0 20px;
            color: #657b83;
        }
        ul {
            list-style: none;
            padding: 0;
            margin: 0;
        }
        li {
            background: #eee8d5;
            margin: 8px 0;
            padding: 10px;
            border-radius: 10px;
            font-size: 18px;
            display: flex;
            justify-content: space-between;
            color: #333;
            transition: 0.2s;
        }
        li:hover {
            background: #f4e4b8;
            transform: scale(1.02);
        }
        .price {
            font-weight: bold;
            color: #6c71c4;
        }
    </style>
</head>
<body>
    <div class="menu-container">
        <h1>Kafe Menü</h1>
        <h2>Masa: {{ masa }}</h2>
        <ul>
            {% for item in items %}
            <li>{{ item[0] }} <span class="price">{{ item[1] }} TL</span></li>
            {% endfor %}
        </ul>
    </div>
</body>
</html>
"""

def get_menu():
    conn = sqlite3.connect("menu.db")
    c = conn.cursor()
    c.execute("SELECT name, price FROM menu")
    data = c.fetchall()
    conn.close()
    return data

@app.route("/menu")
def menu():
    masa = request.args.get("masa", "Bilinmiyor")
    items = get_menu()
    return render_template_string(HTML_TEMPLATE, masa=masa, items=items)

# ---------------------------
# 5. Tarayıcı otomatik aç
# ---------------------------
def open_browser():
    webbrowser.open(url)

if __name__ == "__main__":
    threading.Timer(1, open_browser).start()
    app.run(debug=True)
