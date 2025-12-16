import os
from config import settings

def save_file(upload):
    folder = settings.UPLOAD_DIR
    os.makedirs(folder, exist_ok=True)

    path = os.path.join(folder, upload.filename)

    with open(path, "wb") as f:
        f.write(upload.file.read())

    return path

def read_file_bytes(path):
    with open(path, "rb") as f:
        return f.read()
