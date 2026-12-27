import socket
import qrcode
from flask import Flask, render_template

app = Flask(__name__)

@app.route("/")
def home():
    user_name = "Alex"
    items = ["Python", "Flask", "Jinja2"]
    return render_template("index.html", name=user_name, items=items, is_logged_in=True)

def get_lan_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        # Connects to a dummy external IP to determine the active network interface.
        # No actual data is sent over the network.
        s.connect(("8.8.8.8", 80))
        lan_ip = s.getsockname()[0]
    except Exception:
        lan_ip = "127.0.0.1"
    finally:
        s.close()
    return lan_ip

def generate_qr():
    ip = get_lan_ip()
    text = f"http://{ip}:8000"
    qr_image = qrcode.make(text)
    qr_image.save("qr_code.png")
    print(f"QR saved! Scan to open: {text}")

if __name__ == "__main__":
    generate_qr()
    app.run(host="0.0.0.0", port=8000, debug=False, threaded=True)