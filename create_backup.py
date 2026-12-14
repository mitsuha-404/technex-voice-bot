import os
import zipfile
from datetime import datetime

root = os.getcwd()
parent = os.path.dirname(root)
timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M")
output = os.path.join(parent, f"voice bot backup corrected {timestamp}.zip")

skip_dirs = {".git", ".venv", ".venv312", ".speech-env", "node_modules", "__pycache__"}
skip_files = {"voice_chatbot.db", ".env", "check_backup.py"}

with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as z:
    for current, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in skip_dirs]
        for file in files:
            if file in skip_files or file.endswith(".pyc"):
                continue
            full = os.path.join(current, file)
            relative = os.path.relpath(full, parent)
            z.write(full, relative)

print("Backup created:", output)
print("Size:", round(os.path.getsize(output) / (1024 * 1024), 2), "MB")
