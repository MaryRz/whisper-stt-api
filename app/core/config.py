from pathlib import Path

UPLOAD_DIR = Path("uploads")
MAX_UPLOAD_SIZE = 25 * 1024 * 1024  # 25 MB

UPLOAD_DIR.mkdir(exist_ok=True)