"""Buat akun dari terminal: python scripts/create_user.py "Nama" email@domain admin
Kata sandi diketik interaktif, atau diambil dari env SIGAP_PASSWORD."""

import getpass
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from fastapi import HTTPException  # noqa: E402

from auth import create_user  # noqa: E402
from db import init_db  # noqa: E402


def main() -> None:
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    name, email = sys.argv[1], sys.argv[2]
    role = sys.argv[3] if len(sys.argv) > 3 else "petugas"
    password = os.environ.get("SIGAP_PASSWORD") or getpass.getpass("Kata sandi: ")
    init_db()
    try:
        user = create_user(name, email, password, role)
    except HTTPException as exc:
        sys.exit(exc.detail)
    print(f"Akun dibuat: {user['email']} ({user['role']})")


if __name__ == "__main__":
    main()
