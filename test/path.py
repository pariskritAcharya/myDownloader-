from pathlib import Path
from datetime import datetime

folder = Path("E:/codding/musicApp/MyDownloader/downloads")


    

def get_files(folder):
    files = []
    id = 0
    def scan_folder(current_path,id):
        folder =  Path(current_path)
        

        for item in folder.iterdir():
            if item.is_dir():
                scan_folder(current_path=item,id=id)
            elif item.is_file():
                timestamp = item.stat().st_birthtime 
                date = datetime.fromtimestamp(timestamp).strftime("%Y-%m-%d")
                id +=1
                file = {
                    "id" : id,
                    "dir": str(item.resolve()),
                    "name" : item.name,
                    "type" : item.suffix.lower(),
                    "date" : date,
                    "remark": ''

                }
                
                files.append(file)
    scan_folder(current_path=folder,id=id)

    
    latest_date = max(item["date"] for item in files)
    for file in files:
        if file["date"] == latest_date:
            file["remark"] = "NEW"

    files = sorted(files, key=lambda x: x["date"])
    return files

get_files(folder=folder)