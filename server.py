import hashlib
import socket
import sys
import threading
from datetime import datetime
from pathlib import Path
import qrcode
from flask import Flask, render_template, send_file
from file_manager import get_settings


def get_templates_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS) / "templates"
    return Path(__file__).resolve().parent / "templates"


app = Flask(__name__, template_folder=str(get_templates_dir()))
files_map = {}
files_lock = threading.Lock()
server_status = False


@app.route("/")
def home():
    files = get_files()
    return render_template("index.html", files=files)


@app.route("/download/<file_id>")
def download(file_id):
    with files_lock:
        fileDir = files_map.get(file_id)
    if not fileDir:
        return "File not found", 404
    file = Path(fileDir)
    if file.is_file():
        return send_file(
            fileDir,
            as_attachment=True,           # Forces the device to download instead of displaying in-browser
            download_name=str(file.name), # Optional: renames the file on the user's device
        )
    return "File not found", 404


def get_files():
    settings = get_settings()
    output_dir = settings.get("downloadFolder") or "./downloads"
    print(output_dir)
    files = []
    new_files_map = {}

    def scan_folder(current_path):
        folder = Path(current_path)
        if not folder.exists() or not folder.is_dir():
            return

        for item in folder.iterdir():
            if item.is_dir():
                scan_folder(current_path=item)
            elif item.is_file():
                fileID = hashlib.md5(str(item.resolve()).encode()).hexdigest()[:10]
                fileDir = str(item.resolve())
                timestamp = item.stat().st_birthtime
                date = datetime.fromtimestamp(timestamp).strftime("%Y-%m-%d")
                file = {
                    "id": fileID,
                    "dir": fileDir,
                    "name": item.stem,
                    "type": item.suffix.lower(),
                    "date": date,
                    "remark": "",
                }
                new_files_map[fileID] = fileDir
                files.append(file)

    scan_folder(current_path=output_dir)

    with files_lock:
        files_map.update(new_files_map)
    if not files:
        return []

    files = sorted(files, key=lambda x: x["date"], reverse=True)

    latest_date = files[0]["date"]
    for file in files:
        if file["date"] == latest_date:
            file["remark"] = "NEW"
        else:
            break

    return files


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
    print(f"Scan Qr to open {text}")
    return qr_image


def run_server():
    global server_status
    if not server_status:
        server_status = True
        app.run(host="0.0.0.0", port=8000, debug=False, use_reloader=False, threaded=True)


if __name__ == "__main__":
    run_server()