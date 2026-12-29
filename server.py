import socket
import qrcode
from pathlib import Path
from datetime import datetime
import hashlib
from flask import Flask, render_template
from file_manager import get_settings


app = Flask(__name__)

@app.route("/")
def home():
    files = get_files()
    return render_template("index.html",files = files)




def get_files():
    settings = get_settings()        
    output_dir = settings.get("downloadFolder", "./downloads")
    print(output_dir)
    files = []
    
    def scan_folder(current_path,id):
        folder =  Path(current_path)
        

        for item in folder.iterdir():
            if item.is_dir():
                scan_folder(current_path=item)
            elif item.is_file():
                timestamp = item.stat().st_birthtime 
                date = datetime.fromtimestamp(timestamp).strftime("%Y-%m-%d")
                file = {
                    "id" : hashlib.md5(str(item.resolve()).encode()).hexdigest()[:10],
                    "dir": str(item.resolve()),
                    "name" : item.name,
                    "type" : item.suffix.lower(),
                    "date" : date,
                    "remark": ''

                }
                
                files.append(file)
    scan_folder(current_path=output_dir )

    if not files:
        return []   
    
    files = sorted(files, key=lambda x: x["date"], reverse=True)
    
    latest_date =files[0]["date"]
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
    qr_image.save("qr_code.png")
    print(f"QR saved! Scan to open: {text}")


def run_server():
    generate_qr()
    app.run(host="0.0.0.0", port=8000, debug=False, threaded=True)

if __name__ == "__main__":
    run_server()
    