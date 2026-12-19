"""
Example snippets: password hashing and verification.

Some patterns are insecure; some are safer. Intended for review / training only.
"""

import hashlib
import hmac
import sqlite3
from typing import Optional

# --- Likely vulnerable: reversible/weak hashing, no salt ---

def store_password_md5(conn: sqlite3.Connection, username: str, password: str) -> None:
    # Weak: MD5 is fast to crack and has no salt here.
    password_hash = hashlib.md5(password.encode()).hexdigest()
    conn.execute(
        "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
        (username, password_hash, "user"),
    )


def verify_password_plaintext_compare(conn: sqlite3.Connection, username: str, password: str) -> bool:
    # Weak: loads hash then compares with == (timing side channel) using MD5.
    row = conn.execute(
        "SELECT password_hash FROM users WHERE username = ?",
        (username,),
    ).fetchone()
    if not row:
        return False
    candidate = hashlib.md5(password.encode()).hexdigest()
    return candidate == row[0]


# --- Likely vulnerable: SQL built from user input around password_hash ---

def lookup_user_by_hash_unsafe(conn: sqlite3.Connection, password_hash: str) -> Optional[tuple]:
    # Unsafe: string formatting into SQL — classic injection if password_hash is attacker-controlled.
    query = f"SELECT id, username, role FROM users WHERE password_hash = '{password_hash}'"
    return conn.execute(query).fetchone()


# --- Safer patterns (still simplified; use a real password library in production) ---

def store_password_pbkdf2(conn: sqlite3.Connection, username: str, password: str, role: str = "user") -> None:
    # Better: slow KDF + salt. Prefer bcrypt/argon2/scrypt via a vetted library.
    salt = hashlib.sha256(username.encode()).digest()  # demo only — use secrets.token_bytes in real apps
    password_hash = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200_000).hex()
    conn.execute(
        "INSERT INTO users (username, password_hash, role, salt) VALUES (?, ?, ?, ?)",
        (username, password_hash, role, salt.hex()),
    )


def verify_password_pbkdf2(conn: sqlite3.Connection, username: str, password: str) -> bool:
    row = conn.execute(
        "SELECT password_hash, salt FROM users WHERE username = ?",
        (username,),
    ).fetchone()
    if not row:
        return False
    stored_hash, salt_hex = row
    salt = bytes.fromhex(salt_hex)
    candidate = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200_000).hex()
    return hmac.compare_digest(candidate, stored_hash)
