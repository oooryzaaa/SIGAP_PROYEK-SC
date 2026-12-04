"""F-05 (laporan kepatuhan, berfungsi), F-06/F-07 (mockup), persetujuan PDP, dan audit log.

F-08 (pengaduan publik) adalah mockup di sisi peramban, tanpa endpoint.
"""

import sqlite3
import uuid
from typing import Any, Dict, Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from pydantic import BaseModel

from auth import require_admin, require_user
from db import UPLOAD_DIR, db_lock, get_conn
from logic import now_iso

PROOF_MAX_BYTES = 8 * 1024 * 1024
CONSENT_VERSION = "poc-1"
REPORTER_TYPES = ("horeka", "rw", "bank_sampah")

router = APIRouter(prefix="/api/layanan", tags=["layanan"])


def image_ext(content: bytes) -> Optional[str]:
    """Jenis gambar dari byte awal, bukan dari nama berkas."""
    if content.startswith(b"\xff\xd8\xff"):
        return "jpg"
    if content.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if content.startswith(b"RIFF") and content[8:12] == b"WEBP":
        return "webp"
    if content[4:8] == b"ftyp" and content[8:12] in (b"heic", b"heix", b"hevc", b"mif1", b"msf1"):
        return "heic"
    return None


def _run(work):
    with db_lock():
        conn = get_conn()
        try:
            result = work(conn)
            conn.commit()
            return result
        finally:
            conn.close()


def init_layanan() -> None:
    _run(lambda conn: conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            reporter_type TEXT NOT NULL CHECK(reporter_type IN ('horeka', 'rw', 'bank_sampah')),
            reporter_name TEXT NOT NULL,
            kelurahan TEXT NOT NULL,
            sorted_kg REAL NOT NULL,
            proof_path TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'menunggu' CHECK(status IN ('menunggu', 'disetujui', 'ditolak')),
            verifier TEXT,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS consents (
            user_id INTEGER PRIMARY KEY,
            version TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS audit_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            actor TEXT NOT NULL,
            action TEXT NOT NULL,
            detail TEXT NOT NULL
        );
        """
    ))


def audit(conn: sqlite3.Connection, actor: str, action: str, detail: str = "") -> None:
    """Memakai koneksi pemanggil: db_lock tidak reentrant."""
    conn.execute(
        "INSERT INTO audit_log(created_at, actor, action, detail) VALUES (?, ?, ?, ?)",
        (now_iso(), actor, action, detail),
    )


def _has_consent(conn: sqlite3.Connection, user_id: int) -> bool:
    return conn.execute(
        "SELECT 1 FROM consents WHERE user_id = ? AND version = ?", (user_id, CONSENT_VERSION)
    ).fetchone() is not None


@router.get("/consent")
def get_consent(user: Dict[str, Any] = Depends(require_user)):
    return {"agreed": _run(lambda c: _has_consent(c, user["id"]))}


@router.post("/consent")
def give_consent(user: Dict[str, Any] = Depends(require_user)):
    def work(conn):
        conn.execute(
            "INSERT OR REPLACE INTO consents(user_id, version, created_at) VALUES (?, ?, ?)",
            (user["id"], CONSENT_VERSION, now_iso()),
        )
        audit(conn, user["name"], "setuju pemrosesan data", CONSENT_VERSION)
        return {"agreed": True}

    return _run(work)


@router.delete("/consent")
def withdraw_consent(user: Dict[str, Any] = Depends(require_user)):
    def work(conn):
        conn.execute("DELETE FROM consents WHERE user_id = ?", (user["id"],))
        audit(conn, user["name"], "tarik persetujuan", CONSENT_VERSION)
        return {"agreed": False}

    return _run(work)


@router.post("/reports")
async def create_report(
    reporter_type: str = Form(...),
    reporter_name: str = Form(...),
    kelurahan: str = Form(...),
    sorted_kg: float = Form(...),
    proof: Optional[UploadFile] = File(None),
    user: Dict[str, Any] = Depends(require_user),
):
    name, area = reporter_name.strip(), kelurahan.strip()
    if reporter_type not in REPORTER_TYPES:
        raise HTTPException(400, "Jenis pelapor tidak dikenal.")
    if not 3 <= len(name) <= 80 or not 1 <= len(area) <= 60:
        raise HTTPException(400, "Isi nama pelapor (3 sampai 80 huruf) dan kelurahan.")
    if not 0 < sorted_kg <= 5000:
        raise HTTPException(400, "Berat terpilah harus lebih dari 0 dan paling banyak 5.000 kg.")
    if proof is None or not proof.filename:
        raise HTTPException(400, "Laporan tanpa bukti foto atau resi ditolak.")
    if not _run(lambda c: _has_consent(c, user["id"])):
        raise HTTPException(403, "Setujui dulu pemrosesan data di bagian Privasi.")
    content = await proof.read(PROOF_MAX_BYTES + 1)
    if len(content) > PROOF_MAX_BYTES:
        raise HTTPException(413, "Bukti maksimal 8 MB.")
    ext = image_ext(content)
    if ext is None:
        raise HTTPException(415, "Bukti harus berupa foto JPG, PNG, WEBP, atau HEIC.")
    fname = f"{uuid.uuid4().hex}.{ext}"
    (UPLOAD_DIR / fname).write_bytes(content)

    def work(conn):
        cur = conn.execute(
            "INSERT INTO reports(user_id, reporter_type, reporter_name, kelurahan, sorted_kg, proof_path, created_at)"
            " VALUES (?, ?, ?, ?, ?, ?, ?)",
            (user["id"], reporter_type, name, area, round(sorted_kg, 2), f"/uploads/{fname}", now_iso()),
        )
        audit(conn, user["name"], "kirim laporan", f"laporan {cur.lastrowid}")
        return {"id": cur.lastrowid, "status": "menunggu"}

    return _run(work)


@router.get("/reports")
def list_reports(user: Dict[str, Any] = Depends(require_user)):
    """Verifikator DLH (admin) melihat semua; akun lain hanya laporannya sendiri."""
    where, args = ("", ()) if user["role"] == "admin" else (" WHERE user_id = ?", (user["id"],))
    sql = f"SELECT * FROM reports{where} ORDER BY id DESC LIMIT 50"
    return _run(lambda c: {"items": [dict(r) for r in c.execute(sql, args)]})


class Verdict(BaseModel):
    status: str


@router.post("/reports/{report_id}/verify")
def verify_report(report_id: int, body: Verdict, user: Dict[str, Any] = Depends(require_admin)):
    if body.status not in ("disetujui", "ditolak"):
        raise HTTPException(400, "Status harus disetujui atau ditolak.")

    def work(conn):
        cur = conn.execute(
            "UPDATE reports SET status = ?, verifier = ? WHERE id = ? AND status = 'menunggu'",
            (body.status, user["name"], report_id),
        )
        if not cur.rowcount:
            raise HTTPException(404, "Laporan tidak ditemukan atau sudah diverifikasi.")
        audit(conn, user["name"], f"laporan {body.status}", f"laporan {report_id}")
        return {"id": report_id, "status": body.status}

    return _run(work)


@router.get("/rekap", dependencies=[Depends(require_user)])
def rekap():
    """Mockup F-06 dan F-07 dari data prototipe 30 hari. Aturan poin masih contoh."""

    def work(conn):
        kpi = conn.execute(
            "SELECT s.kelurahan, ROUND(SUM(e.weight_kg) / 1000.0, 2) AS total_ton,"
            " ROUND(100.0 * SUM(CASE WHEN e.category != 'residu' THEN e.weight_kg ELSE 0 END) / SUM(e.weight_kg), 1) AS terpilah_pct"
            " FROM entries e JOIN sites s ON s.id = e.site_id"
            " WHERE s.type != 'TPA' AND e.status IN ('valid', 'ditandai')"
            " AND e.sim_date > date('now', 'localtime', '-30 day')"
            " GROUP BY s.kelurahan ORDER BY total_ton DESC"
        ).fetchall()
        points = conn.execute(
            "SELECT reporter_name, reporter_type, kelurahan, CAST(SUM(sorted_kg) AS INTEGER) AS poin FROM reports"
            " WHERE status = 'disetujui' GROUP BY reporter_name, reporter_type, kelurahan ORDER BY poin DESC LIMIT 20"
        ).fetchall()
        return {"mockup": True, "kpi": [dict(r) for r in kpi], "poin": [dict(r) for r in points]}

    return _run(work)


@router.get("/audit", dependencies=[Depends(require_admin)])
def get_audit():
    return _run(lambda c: {"items": [dict(r) for r in c.execute("SELECT * FROM audit_log ORDER BY id DESC LIMIT 50")]})
