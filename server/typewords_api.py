#!/usr/bin/env python3
"""TypeWords account & cloud data API.

Pure Python standard library (http.server + sqlite3). No third-party deps.

Endpoints (all JSON unless noted):
  GET    /api/health
  POST   /api/auth/register          {username, password}
  POST   /api/auth/login             {username, password}
  POST   /api/auth/logout            (Bearer)
  GET    /api/auth/me                (Bearer)
  POST   /api/auth/password          {old_password, new_password} (Bearer)
  GET    /api/data/meta?types=a,b    (Bearer)
  GET    /api/data/rows?types=a,b    (Bearer)
  POST   /api/data                   {rows: [{type, data, data_version, updated_at}]} (Bearer)
  GET    /api/data/<type>            (Bearer)
  PUT    /api/data/<type>            {data, data_version, updated_at} (Bearer)
  GET    /api/files                  (Bearer)
  DELETE /api/files                  (Bearer, deletes all files of current user)
  PUT    /api/files/<id>             raw bytes (Bearer)
  GET    /api/files/<id>             raw bytes (Bearer)
  DELETE /api/files/<id>             (Bearer)
"""

from __future__ import annotations

import argparse
import hashlib
import hmac
import json
import logging
import os
import re
import secrets
import sqlite3
import threading
import time
import unicodedata
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

LOG = logging.getLogger("typewords-api")

ALLOWED_TYPES = ("dict", "setting", "practice_word", "practice_article")
USERNAME_RE = re.compile(r"^[^\s\x00-\x1f\x7f]{2,32}$")
FILE_ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,80}$")
SESSION_TTL_DAYS = 30
MAX_JSON_BODY = 32 * 1024 * 1024
MAX_FILE_BODY = 50 * 1024 * 1024
SCRYPT_N = 2**14
SCRYPT_R = 8
SCRYPT_P = 1
SCRYPT_DKLEN = 32
LOGIN_MAX_FAILURES = 10
LOGIN_WINDOW_SECONDS = 300


class ApiError(Exception):
    def __init__(self, status: int, code: str, message: str):
        super().__init__(message)
        self.status = status
        self.code = code
        self.message = message


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def normalize_timestamp(value: object) -> str:
    if isinstance(value, str):
        text = value.strip()
        if text:
            try:
                parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
                if parsed.tzinfo is None:
                    parsed = parsed.replace(tzinfo=timezone.utc)
                return parsed.astimezone(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")
            except ValueError:
                pass
    return now_iso()


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt,
        n=SCRYPT_N,
        r=SCRYPT_R,
        p=SCRYPT_P,
        dklen=SCRYPT_DKLEN,
    )
    return f"scrypt${SCRYPT_N}${SCRYPT_R}${SCRYPT_P}${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        scheme, n_s, r_s, p_s, salt_hex, hash_hex = stored.split("$")
        if scheme != "scrypt":
            return False
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(hash_hex)
        digest = hashlib.scrypt(
            password.encode("utf-8"),
            salt=salt,
            n=int(n_s),
            r=int(r_s),
            p=int(p_s),
            dklen=len(expected),
        )
        return hmac.compare_digest(digest, expected)
    except Exception:
        return False


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def validate_username(raw: object) -> str:
    if not isinstance(raw, str):
        raise ApiError(400, "invalid_username", "用户名格式不正确")
    username = unicodedata.normalize("NFKC", raw).strip()
    if not USERNAME_RE.match(username):
        raise ApiError(400, "invalid_username", "用户名需为 2-32 位且不能包含空白或控制字符")
    return username


def validate_password(raw: object) -> str:
    if not isinstance(raw, str) or not (6 <= len(raw) <= 128):
        raise ApiError(400, "invalid_password", "密码长度需为 6-128 位")
    return raw


def validate_type(value: object) -> str:
    if not isinstance(value, str) or value not in ALLOWED_TYPES:
        raise ApiError(400, "invalid_type", "数据类型无效")
    return value


def validate_file_id(value: str) -> str:
    file_id = unquote(value)
    if not FILE_ID_RE.match(file_id):
        raise ApiError(400, "invalid_file_id", "文件 ID 无效")
    return file_id


class Database:
    def __init__(self, data_dir: Path):
        self.data_dir = data_dir
        self.db_path = data_dir / "typewords.db"
        self.files_dir = data_dir / "files"
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.files_dir.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path, timeout=15)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        conn.execute("PRAGMA busy_timeout = 10000")
        return conn

    def _init_schema(self) -> None:
        conn = self.connect()
        try:
            conn.execute("PRAGMA journal_mode = WAL")
            conn.execute("PRAGMA synchronous = NORMAL")
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL,
                    username_lower TEXT NOT NULL UNIQUE,
                    password_hash TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS sessions (
                    token_hash TEXT PRIMARY KEY,
                    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                    created_at TEXT NOT NULL,
                    expires_at TEXT NOT NULL,
                    last_used_at TEXT
                );
                CREATE INDEX IF NOT EXISTS idx_sessions_user ON sessions(user_id);

                CREATE TABLE IF NOT EXISTS user_data (
                    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                    type TEXT NOT NULL,
                    data TEXT NOT NULL,
                    data_version INTEGER,
                    updated_at TEXT NOT NULL,
                    PRIMARY KEY (user_id, type)
                );

                CREATE TABLE IF NOT EXISTS user_files (
                    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                    file_id TEXT NOT NULL,
                    size INTEGER NOT NULL,
                    mime TEXT,
                    updated_at TEXT NOT NULL,
                    PRIMARY KEY (user_id, file_id)
                );
                """
            )
            conn.commit()
        finally:
            conn.close()

    def user_file_path(self, user_id: int, file_id: str) -> Path:
        folder = self.files_dir / str(user_id)
        folder.mkdir(parents=True, exist_ok=True)
        return folder / file_id


class LoginRateLimiter:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._failures: dict[tuple[str, str], list[float]] = {}

    def _prune(self, key: tuple[str, str], now: float) -> list[float]:
        items = [t for t in self._failures.get(key, []) if now - t < LOGIN_WINDOW_SECONDS]
        if items:
            self._failures[key] = items
        else:
            self._failures.pop(key, None)
        return items

    def check(self, ip: str, username: str) -> None:
        key = (ip, username.lower())
        now = time.time()
        with self._lock:
            items = self._prune(key, now)
            if len(items) >= LOGIN_MAX_FAILURES:
                raise ApiError(429, "too_many_attempts", "登录失败次数过多，请稍后再试")

    def fail(self, ip: str, username: str) -> None:
        key = (ip, username.lower())
        now = time.time()
        with self._lock:
            items = self._prune(key, now)
            items.append(now)
            self._failures[key] = items

    def success(self, ip: str, username: str) -> None:
        key = (ip, username.lower())
        with self._lock:
            self._failures.pop(key, None)


class App:
    def __init__(self, data_dir: Path):
        self.db = Database(data_dir)
        self.rate_limiter = LoginRateLimiter()

    def create_session(self, conn: sqlite3.Connection, user_id: int) -> tuple[str, str]:
        token = secrets.token_urlsafe(32)
        now = datetime.now(timezone.utc)
        expires = now + timedelta(days=SESSION_TTL_DAYS)
        conn.execute(
            "INSERT INTO sessions(token_hash, user_id, created_at, expires_at, last_used_at) VALUES (?, ?, ?, ?, ?)",
            (
                hash_token(token),
                user_id,
                now.isoformat(timespec="seconds"),
                expires.isoformat(timespec="seconds"),
                now.isoformat(timespec="seconds"),
            ),
        )
        return token, expires.isoformat(timespec="seconds").replace("+00:00", "Z")

    def auth(self, conn: sqlite3.Connection, authorization: str | None) -> sqlite3.Row:
        if not authorization or not authorization.lower().startswith("bearer "):
            raise ApiError(401, "unauthorized", "未登录或登录已过期")
        token = authorization[7:].strip()
        if not token:
            raise ApiError(401, "unauthorized", "未登录或登录已过期")
        row = conn.execute(
            """
            SELECT s.token_hash, s.expires_at, u.id AS user_id, u.username
            FROM sessions s JOIN users u ON u.id = s.user_id
            WHERE s.token_hash = ?
            """,
            (hash_token(token),),
        ).fetchone()
        if not row:
            raise ApiError(401, "unauthorized", "未登录或登录已过期")
        expires_at = datetime.fromisoformat(row["expires_at"])
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)
        now = datetime.now(timezone.utc)
        if expires_at <= now:
            conn.execute("DELETE FROM sessions WHERE token_hash = ?", (row["token_hash"],))
            conn.commit()
            raise ApiError(401, "unauthorized", "登录已过期，请重新登录")
        return row

    # ---------- auth ----------

    def register(self, body: dict) -> dict:
        username = validate_username(body.get("username"))
        password = validate_password(body.get("password"))
        conn = self.db.connect()
        try:
            now = now_iso()
            try:
                cur = conn.execute(
                    "INSERT INTO users(username, username_lower, password_hash, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
                    (username, username.lower(), hash_password(password), now, now),
                )
            except sqlite3.IntegrityError:
                raise ApiError(409, "username_taken", "用户名已被占用")
            user_id = int(cur.lastrowid)
            token, expires_at = self.create_session(conn, user_id)
            conn.commit()
            return {"token": token, "user": {"id": user_id, "username": username}, "expires_at": expires_at}
        finally:
            conn.close()

    def login(self, body: dict, ip: str) -> dict:
        raw_username = body.get("username")
        raw_password = body.get("password")
        if not isinstance(raw_username, str) or not isinstance(raw_password, str):
            raise ApiError(400, "invalid_request", "请输入用户名和密码")
        username = unicodedata.normalize("NFKC", raw_username).strip()
        self.rate_limiter.check(ip, username)
        conn = self.db.connect()
        try:
            row = conn.execute(
                "SELECT id, username, password_hash FROM users WHERE username_lower = ?",
                (username.lower(),),
            ).fetchone()
            if not row or not verify_password(raw_password, row["password_hash"]):
                self.rate_limiter.fail(ip, username)
                raise ApiError(401, "invalid_credentials", "用户名或密码错误")
            self.rate_limiter.success(ip, username)
            token, expires_at = self.create_session(conn, int(row["id"]))
            conn.commit()
            return {
                "token": token,
                "user": {"id": int(row["id"]), "username": row["username"]},
                "expires_at": expires_at,
            }
        finally:
            conn.close()

    def logout(self, conn: sqlite3.Connection, session: sqlite3.Row) -> dict:
        conn.execute("DELETE FROM sessions WHERE token_hash = ?", (session["token_hash"],))
        conn.commit()
        return {"ok": True}

    def change_password(self, conn: sqlite3.Connection, session: sqlite3.Row, body: dict) -> dict:
        old_password = body.get("old_password")
        new_password = validate_password(body.get("new_password"))
        if not isinstance(old_password, str):
            raise ApiError(400, "invalid_request", "请输入原密码")
        row = conn.execute("SELECT password_hash FROM users WHERE id = ?", (session["user_id"],)).fetchone()
        if not row or not verify_password(old_password, row["password_hash"]):
            raise ApiError(400, "invalid_old_password", "原密码不正确")
        now = now_iso()
        conn.execute(
            "UPDATE users SET password_hash = ?, updated_at = ? WHERE id = ?",
            (hash_password(new_password), now, session["user_id"]),
        )
        conn.execute("DELETE FROM sessions WHERE user_id = ?", (session["user_id"],))
        token, expires_at = self.create_session(conn, int(session["user_id"]))
        conn.commit()
        return {
            "ok": True,
            "token": token,
            "user": {"id": int(session["user_id"]), "username": session["username"]},
            "expires_at": expires_at,
        }

    # ---------- data ----------

    def get_meta(self, conn: sqlite3.Connection, user_id: int, types: list[str]) -> dict:
        if not types:
            return {"rows": []}
        placeholders = ",".join("?" for _ in types)
        rows = conn.execute(
            f"SELECT type, updated_at, data_version FROM user_data WHERE user_id = ? AND type IN ({placeholders})",
            (user_id, *types),
        ).fetchall()
        return {"rows": [dict(r) for r in rows]}

    def get_rows(self, conn: sqlite3.Connection, user_id: int, types: list[str]) -> dict:
        if not types:
            return {"rows": []}
        placeholders = ",".join("?" for _ in types)
        rows = conn.execute(
            f"SELECT type, data, data_version, updated_at FROM user_data WHERE user_id = ? AND type IN ({placeholders})",
            (user_id, *types),
        ).fetchall()
        result = []
        for r in rows:
            try:
                data = json.loads(r["data"])
            except json.JSONDecodeError:
                data = None
            result.append(
                {
                    "type": r["type"],
                    "data": data,
                    "data_version": r["data_version"],
                    "updated_at": r["updated_at"],
                }
            )
        return {"rows": result}

    def get_one(self, conn: sqlite3.Connection, user_id: int, data_type: str) -> dict:
        row = conn.execute(
            "SELECT type, data, data_version, updated_at FROM user_data WHERE user_id = ? AND type = ?",
            (user_id, data_type),
        ).fetchone()
        if not row:
            raise ApiError(404, "not_found", "数据不存在")
        try:
            data = json.loads(row["data"])
        except json.JSONDecodeError:
            data = None
        return {
            "type": row["type"],
            "data": data,
            "data_version": row["data_version"],
            "updated_at": row["updated_at"],
        }

    def _prepare_data_row(self, item: object) -> tuple[str, str, int | None, str]:
        if not isinstance(item, dict):
            raise ApiError(400, "invalid_request", "数据行格式不正确")
        data_type = validate_type(item.get("type"))
        data = item.get("data")
        try:
            data_json = json.dumps(data, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
        except (TypeError, ValueError):
            raise ApiError(400, "invalid_data", "数据无法序列化")
        data_version = item.get("data_version")
        if data_version is not None:
            if isinstance(data_version, bool) or not isinstance(data_version, (int, float)):
                raise ApiError(400, "invalid_data_version", "数据版本无效")
            data_version = int(data_version)
        updated_at = normalize_timestamp(item.get("updated_at"))
        return data_type, data_json, data_version, updated_at

    def upsert_rows(self, conn: sqlite3.Connection, user_id: int, body: dict) -> dict:
        rows = body.get("rows")
        if not isinstance(rows, list) or not rows:
            raise ApiError(400, "invalid_request", "缺少 rows")
        if len(rows) > 20:
            raise ApiError(400, "invalid_request", "rows 数量过多")
        prepared = [self._prepare_data_row(item) for item in rows]
        for data_type, data_json, data_version, updated_at in prepared:
            conn.execute(
                """
                INSERT INTO user_data(user_id, type, data, data_version, updated_at)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(user_id, type) DO UPDATE SET
                    data = excluded.data,
                    data_version = excluded.data_version,
                    updated_at = excluded.updated_at
                """,
                (user_id, data_type, data_json, data_version, updated_at),
            )
        conn.commit()
        return {"ok": True, "rows": [{"type": t, "updated_at": u} for t, _, _, u in prepared]}

    def upsert_one(self, conn: sqlite3.Connection, user_id: int, data_type: str, body: dict) -> dict:
        row = {
            "type": data_type,
            "data": body.get("data"),
            "data_version": body.get("data_version"),
            "updated_at": body.get("updated_at"),
        }
        return self.upsert_rows(conn, user_id, {"rows": [row]})

    # ---------- files ----------

    def list_files(self, conn: sqlite3.Connection, user_id: int) -> dict:
        rows = conn.execute(
            "SELECT file_id AS id, size, mime, updated_at FROM user_files WHERE user_id = ? ORDER BY updated_at DESC",
            (user_id,),
        ).fetchall()
        return {"files": [dict(r) for r in rows]}

    def put_file(self, conn: sqlite3.Connection, user_id: int, file_id: str, data: bytes, mime: str) -> dict:
        updated_at = now_iso()
        path = self.db.user_file_path(user_id, file_id)
        tmp_path = path.with_name(f".{file_id}.{secrets.token_hex(4)}.tmp")
        tmp_path.write_bytes(data)
        os.replace(tmp_path, path)
        conn.execute(
            """
            INSERT INTO user_files(user_id, file_id, size, mime, updated_at)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(user_id, file_id) DO UPDATE SET
                size = excluded.size,
                mime = excluded.mime,
                updated_at = excluded.updated_at
            """,
            (user_id, file_id, len(data), mime, updated_at),
        )
        conn.commit()
        return {"ok": True, "file": {"id": file_id, "size": len(data), "mime": mime, "updated_at": updated_at}}

    def get_file(self, conn: sqlite3.Connection, user_id: int, file_id: str) -> tuple[bytes, str]:
        row = conn.execute(
            "SELECT size, mime FROM user_files WHERE user_id = ? AND file_id = ?",
            (user_id, file_id),
        ).fetchone()
        if not row:
            raise ApiError(404, "not_found", "文件不存在")
        path = self.db.user_file_path(user_id, file_id)
        if not path.is_file():
            raise ApiError(404, "not_found", "文件不存在")
        return path.read_bytes(), row["mime"] or "application/octet-stream"

    def delete_file(self, conn: sqlite3.Connection, user_id: int, file_id: str) -> dict:
        conn.execute("DELETE FROM user_files WHERE user_id = ? AND file_id = ?", (user_id, file_id))
        conn.commit()
        path = self.db.user_file_path(user_id, file_id)
        try:
            path.unlink()
        except FileNotFoundError:
            pass
        return {"ok": True}

    def delete_all_files(self, conn: sqlite3.Connection, user_id: int) -> dict:
        rows = conn.execute("SELECT file_id FROM user_files WHERE user_id = ?", (user_id,)).fetchall()
        conn.execute("DELETE FROM user_files WHERE user_id = ?", (user_id,))
        conn.commit()
        for row in rows:
            try:
                self.db.user_file_path(user_id, row["file_id"]).unlink()
            except FileNotFoundError:
                pass
        return {"ok": True, "deleted": len(rows)}


class Handler(BaseHTTPRequestHandler):
    server_version = "TypeWordsAPI/1.0"
    protocol_version = "HTTP/1.1"
    app: App  # set on subclass

    def log_message(self, fmt: str, *args) -> None:  # noqa: A003
        LOG.info("%s - %s", self.address_string(), fmt % args)

    # ---------- io helpers ----------

    def _read_body(self, limit: int) -> bytes:
        length_header = self.headers.get("Content-Length")
        transfer_encoding = (self.headers.get("Transfer-Encoding") or "").lower()
        if "chunked" in transfer_encoding:
            chunks: list[bytes] = []
            total = 0
            while True:
                line = self.rfile.readline(64)
                if not line:
                    break
                try:
                    size = int(line.strip().split(b";", 1)[0], 16)
                except ValueError:
                    raise ApiError(400, "invalid_request", "请求体格式错误")
                if size == 0:
                    self.rfile.readline(64)
                    break
                total += size
                if total > limit:
                    raise ApiError(413, "payload_too_large", "请求数据过大")
                chunks.append(self.rfile.read(size))
                self.rfile.read(2)
            return b"".join(chunks)
        if length_header is None:
            return b""
        try:
            length = int(length_header)
        except ValueError:
            raise ApiError(400, "invalid_request", "Content-Length 无效")
        if length < 0:
            raise ApiError(400, "invalid_request", "Content-Length 无效")
        if length > limit:
            raise ApiError(413, "payload_too_large", "请求数据过大")
        data = self.rfile.read(length)
        if len(data) != length:
            raise ApiError(400, "invalid_request", "请求体不完整")
        return data

    def _read_json(self, limit: int = MAX_JSON_BODY) -> dict:
        raw = self._read_body(limit)
        if not raw:
            return {}
        try:
            data = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise ApiError(400, "invalid_json", "JSON 格式错误")
        if not isinstance(data, dict):
            raise ApiError(400, "invalid_json", "请求体必须是 JSON 对象")
        return data

    def _send_json(self, status: int, payload: dict) -> None:
        body = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        if status >= 400:
            # The request body may not have been consumed (auth/size/validation errors);
            # close the connection so leftover bytes cannot be parsed as a new request.
            self.close_connection = True
            self.send_header("Connection", "close")
        self.end_headers()
        self.wfile.write(body)

    def _send_bytes(self, status: int, data: bytes, content_type: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "private, max-age=3600")
        self.end_headers()
        self.wfile.write(data)

    def _client_ip(self) -> str:
        forwarded = self.headers.get("X-Real-IP") or self.headers.get("X-Forwarded-For")
        if forwarded:
            return forwarded.split(",")[0].strip()
        return self.client_address[0] if self.client_address else "unknown"

    # ---------- dispatch ----------

    def _dispatch(self, method: str) -> None:
        parsed = urlparse(self.path)
        path = parsed.path.rstrip("/") or "/"
        query = parse_qs(parsed.query)
        authorization = self.headers.get("Authorization")
        app = self.app

        try:
            if method == "GET" and path == "/api/health":
                return self._send_json(200, {"ok": True, "time": now_iso()})

            if path == "/api/auth/register" and method == "POST":
                body = self._read_json(64 * 1024)
                return self._send_json(201, app.register(body))

            if path == "/api/auth/login" and method == "POST":
                body = self._read_json(64 * 1024)
                return self._send_json(200, app.login(body, self._client_ip()))

            conn = app.db.connect()
            try:
                if path == "/api/auth/logout" and method == "POST":
                    session = app.auth(conn, authorization)
                    return self._send_json(200, app.logout(conn, session))

                if path == "/api/auth/me" and method == "GET":
                    session = app.auth(conn, authorization)
                    return self._send_json(
                        200,
                        {
                            "user": {"id": int(session["user_id"]), "username": session["username"]},
                            "expires_at": session["expires_at"],
                        },
                    )

                if path == "/api/auth/password" and method == "POST":
                    session = app.auth(conn, authorization)
                    body = self._read_json(64 * 1024)
                    return self._send_json(200, app.change_password(conn, session, body))

                if path == "/api/data/meta" and method == "GET":
                    session = app.auth(conn, authorization)
                    types = self._parse_types(query.get("types", [""])[0], allow_empty=True)
                    return self._send_json(200, app.get_meta(conn, int(session["user_id"]), types))

                if path == "/api/data/rows" and method == "GET":
                    session = app.auth(conn, authorization)
                    types = self._parse_types(query.get("types", [""])[0], allow_empty=True)
                    return self._send_json(200, app.get_rows(conn, int(session["user_id"]), types))

                if path == "/api/data" and method == "POST":
                    session = app.auth(conn, authorization)
                    body = self._read_json()
                    return self._send_json(200, app.upsert_rows(conn, int(session["user_id"]), body))

                if path.startswith("/api/data/"):
                    data_type = validate_type(path[len("/api/data/") :])
                    session = app.auth(conn, authorization)
                    if method == "GET":
                        return self._send_json(200, app.get_one(conn, int(session["user_id"]), data_type))
                    if method == "PUT":
                        body = self._read_json()
                        return self._send_json(200, app.upsert_one(conn, int(session["user_id"]), data_type, body))

                if path == "/api/files" and method == "GET":
                    session = app.auth(conn, authorization)
                    return self._send_json(200, app.list_files(conn, int(session["user_id"])))

                if path == "/api/files" and method == "DELETE":
                    session = app.auth(conn, authorization)
                    return self._send_json(200, app.delete_all_files(conn, int(session["user_id"])))

                if path.startswith("/api/files/"):
                    file_id = validate_file_id(path[len("/api/files/") :])
                    session = app.auth(conn, authorization)
                    user_id = int(session["user_id"])
                    if method == "PUT":
                        data = self._read_body(MAX_FILE_BODY)
                        mime = (self.headers.get("Content-Type") or "application/octet-stream").split(";")[0].strip()
                        if not mime or len(mime) > 100:
                            mime = "application/octet-stream"
                        return self._send_json(200, app.put_file(conn, user_id, file_id, data, mime))
                    if method == "GET":
                        data, mime = app.get_file(conn, user_id, file_id)
                        return self._send_bytes(200, data, mime)
                    if method == "DELETE":
                        return self._send_json(200, app.delete_file(conn, user_id, file_id))

                raise ApiError(404, "not_found", "接口不存在")
            finally:
                conn.close()

        except ApiError as exc:
            self._send_json(exc.status, {"error": exc.code, "message": exc.message})
        except (BrokenPipeError, ConnectionResetError):
            LOG.warning("client disconnected: %s %s", method, path)
        except Exception:  # noqa: BLE001
            LOG.exception("unhandled error: %s %s", method, path)
            try:
                self._send_json(500, {"error": "internal_error", "message": "服务器内部错误"})
            except Exception:  # noqa: BLE001
                pass

    def _parse_types(self, raw: str, allow_empty: bool) -> list[str]:
        items = [item.strip() for item in raw.split(",") if item.strip()]
        if not items and not allow_empty:
            raise ApiError(400, "invalid_type", "缺少数据类型")
        for item in items:
            validate_type(item)
        return list(dict.fromkeys(items))

    def do_GET(self) -> None:  # noqa: N802
        self._dispatch("GET")

    def do_POST(self) -> None:  # noqa: N802
        self._dispatch("POST")

    def do_PUT(self) -> None:  # noqa: N802
        self._dispatch("PUT")

    def do_DELETE(self) -> None:  # noqa: N802
        self._dispatch("DELETE")

    def do_OPTIONS(self) -> None:  # noqa: N802
        self.send_response(204)
        self.send_header("Allow", "GET, POST, PUT, DELETE, OPTIONS")
        self.send_header("Content-Length", "0")
        self.end_headers()


def make_server(host: str, port: int, data_dir: Path) -> ThreadingHTTPServer:
    app = App(data_dir)

    class BoundHandler(Handler):
        pass

    BoundHandler.app = app
    server = ThreadingHTTPServer((host, port), BoundHandler)
    server.daemon_threads = True
    return server


def main() -> None:
    parser = argparse.ArgumentParser(description="TypeWords account & cloud data API")
    parser.add_argument("--host", default=os.environ.get("TW_API_HOST", "127.0.0.1"))
    parser.add_argument("--port", type=int, default=int(os.environ.get("TW_API_PORT", "8795")))
    parser.add_argument("--data-dir", default=os.environ.get("TW_API_DATA_DIR", "./data"))
    parser.add_argument("--log-level", default=os.environ.get("TW_API_LOG_LEVEL", "INFO"))
    args = parser.parse_args()

    logging.basicConfig(
        level=getattr(logging, args.log_level.upper(), logging.INFO),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    data_dir = Path(args.data_dir).expanduser().resolve()
    server = make_server(args.host, args.port, data_dir)
    LOG.info("listening on http://%s:%s (data: %s)", args.host, args.port, data_dir)
    try:
        server.serve_forever(poll_interval=0.5)
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
