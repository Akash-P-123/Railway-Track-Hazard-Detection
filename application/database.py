import sqlite3
from pathlib import Path
from datetime import datetime, timezone
from auth import hash_password, verify_password

class Database:
    def __init__(self, path):
        self.path = str(path)
        Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as db:
            db.executescript('''
            CREATE TABLE IF NOT EXISTS users(
              id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL,
              password_hash TEXT NOT NULL, role TEXT NOT NULL DEFAULT 'operator');
            CREATE TABLE IF NOT EXISTS runs(
              id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id),
              original_path TEXT NOT NULL, annotated_path TEXT NOT NULL,
              status TEXT NOT NULL, created_at TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS detections(
              id INTEGER PRIMARY KEY, run_id INTEGER NOT NULL REFERENCES runs(id),
              class_name TEXT NOT NULL, confidence REAL NOT NULL,
              x1 REAL, y1 REAL, x2 REAL, y2 REAL);
            ''')
    def connect(self):
        db = sqlite3.connect(self.path)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        return db
    def create_user_if_missing(self, username, password):
        if not username or not password:
            return
        with self.connect() as db:
            row = db.execute("SELECT id FROM users WHERE username=?", (username,)).fetchone()
            if row is None:
                db.execute("INSERT INTO users(username,password_hash,role) VALUES(?,?,?)",
                           (username, hash_password(password), "admin"))
    def login(self, username, password):
        with self.connect() as db:
            row = db.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
        if row and verify_password(password, row["password_hash"]):
            return {"id": row["id"], "username": row["username"], "role": row["role"]}
        return None
    def save_run(self, user_id, original, annotated, detections, status):
        with self.connect() as db:
            cur = db.execute("INSERT INTO runs(user_id,original_path,annotated_path,status,created_at) VALUES(?,?,?,?,?)",
                (user_id, str(original), str(annotated), status, datetime.now(timezone.utc).isoformat()))
            run_id = cur.lastrowid
            for d in detections:
                db.execute("INSERT INTO detections(run_id,class_name,confidence,x1,y1,x2,y2) VALUES(?,?,?,?,?,?,?)",
                    (run_id, d["class_name"], d["confidence"], *d["bbox"]))
            return run_id
    def history(self, user_id):
        with self.connect() as db:
            return [dict(r) for r in db.execute(
                "SELECT * FROM runs WHERE user_id=? ORDER BY id DESC LIMIT 30", (user_id,))]
