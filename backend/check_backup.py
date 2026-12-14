import sqlite3

path = r"C:\Users\Vedanti\OneDrive\Desktop\voice bot\voice_chatbot_backup.db"
conn = sqlite3.connect(path)

print("Integrity:", conn.execute("PRAGMA integrity_check").fetchone()[0])
print("Tables:", conn.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='table'").fetchone()[0])

conn.close()
