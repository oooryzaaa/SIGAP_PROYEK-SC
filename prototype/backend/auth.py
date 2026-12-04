"""Autentikasi sesi: password di-hash dengan scrypt, token sesi disimpan sebagai SHA-256."""

import hashlib
import hmac
import re
import secrets
import time
from typing import Any, Dict, Optional

from fastapi import APIRouter, Cookie, Depends, HTTPException, Request, Response
from pydantic import BaseModel

from db import db_lock, get_conn
from logic import now_iso

COOKIE = "sigap_session"
SESSION_SECONDS = 7 * 24 * 3600
MAX_FAILS = 5
FAIL_WINDOW = 300
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

_fails: Dict[str, list] = {}

router = APIRouter(prefix="/api/auth", tags=["auth"])


def hash_password(password: str, salt: Optional[bytes] = None) -> str:
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.scrypt(password.encode("utf-8"), salt=salt, n=2**14, r=8, p=1)
    return f"{salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    salt_hex, _ = stored.split("$", 1)
    return hmac.compare_digest(hash_password(password, bytes.fromhex(salt_hex)), stored)


def _token_hash(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def create_user(name: str, email: str, password: str, role: str = "petugas") -> Dict[str, Any]:
    name = name.strip()
    email = email.strip().lower()
    if len(name) < 3:
        raise HTTPException(400, "Nama minimal 3 huruf.")
    if not EMAIL_RE.match(email):
        raise HTTPException(400, "Format email tidak valid.")
    if len(password) < 8:
        raise HTTPException(400, "Kata sandi minimal 8 karakter.")
    if role not in ("admin", "petugas"):
        raise HTTPException(400, "Peran tidak dikenal.")

    password_hash = hash_password(password)
    with db_lock():
        conn = get_conn()
        try:
            if conn.execute("SELECT 1 FROM users WHERE email = ?", (email,)).fetchone():
                raise HTTPException(409, "Email sudah terdaftar.")
            cur = conn.execute(
                "INSERT INTO users(name, email, password_hash, role, created_at) VALUES (?, ?, ?, ?, ?)",
                (name, email, password_hash, role, now_iso()),
            )
            conn.commit()
            return {"id": cur.lastrowid, "name": name, "email": email, "role": role}
        finally:
            conn.close()


def _start_session(response: Response, user_id: int) -> None:
    token = secrets.token_urlsafe(32)
    with db_lock():
        conn = get_conn()
        try:
            conn.execute("DELETE FROM sessions WHERE expires_at < ?", (int(time.time()),))
            conn.execute(
                "INSERT INTO sessions(token_hash, user_id, expires_at) VALUES (?, ?, ?)",
                (_token_hash(token), user_id, int(time.time()) + SESSION_SECONDS),
            )
            conn.commit()
        finally:
            conn.close()
    response.set_cookie(COOKIE, token, max_age=SESSION_SECONDS, httponly=True, samesite="lax", path="/")


def user_from_token(token: Optional[str]) -> Optional[Dict[str, Any]]:
    if not token:
        return None
    with db_lock():
        conn = get_conn()
        try:
            row = conn.execute(
                """
                SELECT u.id, u.name, u.email, u.role FROM sessions s
                JOIN users u ON u.id = s.user_id
                WHERE s.token_hash = ? AND s.expires_at >= ?
                """,
                (_token_hash(token), int(time.time())),
            ).fetchone()
            return dict(row) if row else None
        finally:
            conn.close()


def require_user(sigap_session: Optional[str] = Cookie(None)) -> Dict[str, Any]:
    user = user_from_token(sigap_session)
    if not user:
        raise HTTPException(401, "Silakan masuk terlebih dahulu.")
    return user


def require_admin(user: Dict[str, Any] = Depends(require_user)) -> Dict[str, Any]:
    if user["role"] != "admin":
        raise HTTPException(403, "Hanya admin DLH yang boleh melakukan aksi ini.")
    return user


class RegisterBody(BaseModel):
    name: str
    email: str
    password: str


class LoginBody(BaseModel):
    email: str
    password: str


@router.post("/register")
def register(body: RegisterBody, response: Response):
    # Pendaftaran publik selalu berperan petugas. Admin dibuat lewat scripts/create_user.py.
    user = create_user(body.name, body.email, body.password, "petugas")
    _start_session(response, user["id"])
    return user


@router.post("/login")
def login(body: LoginBody, request: Request, response: Response):
    email = body.email.strip().lower()
    key = f"{request.client.host if request.client else '-'}|{email}"
    recent = [t for t in _fails.get(key, []) if time.time() - t < FAIL_WINDOW]
    if len(recent) >= MAX_FAILS:
        raise HTTPException(429, "Terlalu banyak percobaan. Coba lagi 5 menit lagi.")

    with db_lock():
        conn = get_conn()
        try:
            row = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        finally:
            conn.close()

    if not row or not verify_password(body.password, row["password_hash"]):
        _fails[key] = recent + [time.time()]
        raise HTTPException(401, "Email atau kata sandi salah.")

    _fails.pop(key, None)
    _start_session(response, row["id"])
    return {"id": row["id"], "name": row["name"], "email": row["email"], "role": row["role"]}


@router.get("/me")
def me(user: Dict[str, Any] = Depends(require_user)):
    return user


@router.post("/logout")
def logout(response: Response, sigap_session: Optional[str] = Cookie(None)):
    if sigap_session:
        with db_lock():
            conn = get_conn()
            try:
                conn.execute("DELETE FROM sessions WHERE token_hash = ?", (_token_hash(sigap_session),))
                conn.commit()
            finally:
                conn.close()
    response.delete_cookie(COOKIE, path="/")
    return {"ok": True}
