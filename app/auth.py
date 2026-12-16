"""Accounts and login sessions in SQLite for the Studio.

The database lives at ``data/app.db`` (override with the ``VMMO_DB`` environment
variable, used by the tests). Passwords are stored as PBKDF2-HMAC-SHA256 hashes
with a random salt; session tokens are random and only their SHA-256 is stored.

Manage accounts from a terminal:

    python -m app.auth add <username> [--display "Tên hiện"]   # also resets the password if the user exists
    python -m app.auth list
    python -m app.auth reset <username>
    python -m app.auth delete <username>
"""
from __future__ import annotations

import hashlib
import hmac
import os
import secrets
import sqlite3
import time
from pathlib import Path

from . import core

DB_PATH = Path(os.environ.get("VMMO_DB") or (core.ROOT / "data" / "app.db"))
COOKIE = "vmmo_session"
GUEST = "vmmo_guest"  # "use without an account" choice, kept in this browser
SESSION_DAYS = 30
ITERATIONS = 260_000
MIN_PASSWORD = 6


# ---------------------------------------------------------------- storage
def _db() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB_PATH, timeout=10)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA journal_mode=WAL")
    con.execute("PRAGMA foreign_keys=ON")
    return con


_ready: Path | None = None


def init() -> None:
    global _ready
    if _ready == DB_PATH and DB_PATH.exists():
        return
    con = _db()
    try:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS users (
          id INTEGER PRIMARY KEY AUTOINCREMENT,
          username TEXT NOT NULL UNIQUE COLLATE NOCASE,
          display_name TEXT NOT NULL DEFAULT '',
          pw_hash TEXT NOT NULL,
          created REAL NOT NULL
        );
        CREATE TABLE IF NOT EXISTS sessions (
          token_hash TEXT PRIMARY KEY,
          user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
          created REAL NOT NULL,
          expires REAL NOT NULL
        );
        CREATE INDEX IF NOT EXISTS sessions_user ON sessions(user_id);
        """)
        con.commit()
        _ready = DB_PATH
    finally:
        con.close()


def _q(sql: str, args: tuple = ()) -> list[sqlite3.Row]:
    init()
    con = _db()
    try:
        return con.execute(sql, args).fetchall()
    finally:
        con.close()


def _exec(sql: str, args: tuple = ()) -> int:
    init()
    con = _db()
    try:
        cur = con.execute(sql, args)
        con.commit()
        return cur.rowcount
    finally:
        con.close()


# ---------------------------------------------------------------- passwords
def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, ITERATIONS)
    return f"pbkdf2_sha256${ITERATIONS}${salt.hex()}${dk.hex()}"


def check_password(password: str, stored: str) -> bool:
    try:
        algo, it, salt, want = (stored or "").split("$")
        if algo != "pbkdf2_sha256":
            return False
        dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt), int(it))
        return hmac.compare_digest(dk.hex(), want)
    except (ValueError, TypeError):
        return False


# ---------------------------------------------------------------- users
def user_count() -> int:
    return int(_q("SELECT COUNT(*) AS n FROM users")[0]["n"])


def list_users() -> list[dict]:
    rows = _q("SELECT id, username, display_name, created FROM users ORDER BY id")
    return [dict(r) for r in rows]


def create_user(username: str, password: str, display: str = "") -> dict:
    username = (username or "").strip()
    if not 2 <= len(username) <= 40:
        raise ValueError("Tên đăng nhập phải dài 2–40 ký tự")
    if len(password or "") < MIN_PASSWORD:
        raise ValueError(f"Mật khẩu phải có ít nhất {MIN_PASSWORD} ký tự")
    if user_count() and _q("SELECT id FROM users WHERE username = ?", (username,)):
        raise ValueError("Tên đăng nhập đã có người dùng")
    _exec("INSERT INTO users (username, display_name, pw_hash, created) VALUES (?, ?, ?, ?)",
          (username, (display or "").strip()[:60], hash_password(password), time.time()))
    return _public(_q("SELECT id, username, display_name, created FROM users WHERE username = ?", (username,))[0])


def _public(row: sqlite3.Row) -> dict:
    return {"id": row["id"], "username": row["username"], "display_name": row["display_name"] or ""}


def verify_login(username: str, password: str) -> dict | None:
    rows = _q("SELECT id, username, display_name, pw_hash FROM users WHERE username = ?", ((username or "").strip(),))
    if not rows or not check_password(password or "", rows[0]["pw_hash"]):
        return None
    return _public(rows[0])


def set_password(username: str, password: str) -> bool:
    if len(password or "") < MIN_PASSWORD:
        raise ValueError(f"Mật khẩu phải có ít nhất {MIN_PASSWORD} ký tự")
    n = _exec("UPDATE users SET pw_hash = ? WHERE username = ?", (hash_password(password), username.strip()))
    if n:
        _exec("DELETE FROM sessions WHERE user_id = (SELECT id FROM users WHERE username = ?)", (username.strip(),))
    return bool(n)


def delete_user(username: str) -> bool:
    return bool(_exec("DELETE FROM users WHERE username = ?", (username.strip(),)))


# ---------------------------------------------------------------- sessions
def _token_hash(token: str) -> str:
    return hashlib.sha256((token or "").encode("utf-8")).hexdigest()


def new_session(user_id: int) -> str:
    token = secrets.token_urlsafe(32)
    now = time.time()
    _exec("DELETE FROM sessions WHERE expires < ?", (now,))  # tidy old rows while we are here
    _exec("INSERT INTO sessions (token_hash, user_id, created, expires) VALUES (?, ?, ?, ?)",
          (_token_hash(token), user_id, now, now + SESSION_DAYS * 86400))
    return token


def session_user(token: str) -> dict | None:
    if not token:
        return None
    rows = _q("""SELECT u.id, u.username, u.display_name FROM sessions s
                 JOIN users u ON u.id = s.user_id
                 WHERE s.token_hash = ? AND s.expires > ?""", (_token_hash(token), time.time()))
    return _public(rows[0]) if rows else None


def drop_session(token: str) -> None:
    if token:
        _exec("DELETE FROM sessions WHERE token_hash = ?", (_token_hash(token),))


# ---------------------------------------------------------------- CLI
def main() -> None:
    import argparse
    import getpass

    ap = argparse.ArgumentParser(prog="python -m app.auth", description="Quản lý tài khoản đăng nhập của VideoMMO Studio")
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("add", help="tạo tài khoản (hoặc đặt lại mật khẩu nếu đã có)")
    a.add_argument("username")
    a.add_argument("--display", default="")
    sub.add_parser("list", help="liệt kê tài khoản")
    r = sub.add_parser("reset", help="đặt lại mật khẩu")
    r.add_argument("username")
    d = sub.add_parser("delete", help="xóa tài khoản")
    d.add_argument("username")
    args = ap.parse_args()
    init()

    if args.cmd == "list":
        rows = list_users()
        print(f"{DB_PATH} · {len(rows)} tài khoản")
        for u in rows:
            print(f"  #{u['id']}  {u['username']}" + (f"  ({u['display_name']})" if u["display_name"] else ""))
        return
    if args.cmd in ("add", "reset"):
        pw = getpass.getpass("Mật khẩu: ")
        if pw != getpass.getpass("Nhập lại: "):
            raise SystemExit("Hai lần nhập không khớp")
        exists = any(u["username"].lower() == args.username.lower() for u in list_users())
        if args.cmd == "add" and not exists:
            create_user(args.username, pw, args.display)
            print(f"Đã tạo tài khoản {args.username}")
        else:
            if not set_password(args.username, pw):
                raise SystemExit(f"Không có tài khoản {args.username}")
            print(f"Đã đặt lại mật khẩu cho {args.username}")
        return
    if args.cmd == "delete":
        print("Đã xóa" if delete_user(args.username) else f"Không có tài khoản {args.username}")


if __name__ == "__main__":
    main()
