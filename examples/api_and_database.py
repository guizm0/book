"""
Example snippets: API calls and database access that mix safe and unsafe patterns.
"""

import json
import os
import urllib.request
from typing import Any, Dict, List, Optional


# --- Likely vulnerable: secrets in code / URL, no TLS pin, logs credentials ---

API_KEY = "sk_live_example_hardcoded_key"
DB_PASSWORD = "SuperSecret123!"


def fetch_user_from_api_unsafe(user_id: str) -> Dict[str, Any]:
    # Unsafe: secret in query string; may end up in logs/proxies.
    url = f"http://api.internal.example/v1/users/{user_id}?api_key={API_KEY}"
    with urllib.request.urlopen(url) as resp:  # also HTTP, not HTTPS
        return json.loads(resp.read().decode())


def authenticate_remote_unsafe(username: str, password: str) -> Dict[str, Any]:
    body = json.dumps({"username": username, "password": password, "role": "admin"}).encode()
    print(f"Authenticating {username} with password={password}")  # Unsafe: logs secret
    req = urllib.request.Request(
        "https://auth.example/login",
        data=body,
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {API_KEY}"},
    )
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode())


# --- Likely vulnerable: dynamic SQL + role filter from user input ---

def search_users_unsafe(db, role: str, name: str) -> List[tuple]:
    # Unsafe: both role and name interpolated.
    sql = f"SELECT id, username, password_hash, role FROM users WHERE role = '{role}' AND username LIKE '%{name}%'"
    return db.execute(sql).fetchall()


def get_records_for_tenant_unsafe(db, tenant_id: str, requester_role: str) -> List[tuple]:
    # Unsafe: "admin" short-circuit based on client-provided role string.
    if requester_role == "admin":
        return db.execute("SELECT * FROM records").fetchall()
    return db.execute(
        f"SELECT * FROM records WHERE tenant_id = '{tenant_id}'"
    ).fetchall()


# --- Safer patterns ---

def fetch_user_from_api_safe(user_id: str) -> Dict[str, Any]:
    api_key = os.environ["API_KEY"]
    req = urllib.request.Request(
        f"https://api.example/v1/users/{user_id}",
        headers={"Authorization": f"Bearer {api_key}"},
    )
    with urllib.request.urlopen(req) as resp:
        return json.loads(resp.read().decode())


def search_users_safe(db, role: str, name: str) -> List[tuple]:
    # Safer: parameterized query; still do not SELECT password_hash for listing APIs.
    return db.execute(
        "SELECT id, username, role FROM users WHERE role = ? AND username LIKE ?",
        (role, f"%{name}%"),
    ).fetchall()


def get_records_for_tenant_safe(
    db,
    tenant_id: str,
    session_user: Dict[str, Any],
) -> List[tuple]:
    # Safer: role and tenant come from authenticated session.
    if session_user.get("role") == "admin":
        return db.execute("SELECT id, tenant_id, payload FROM records").fetchall()
    if session_user.get("tenant_id") != tenant_id:
        return []
    return db.execute(
        "SELECT id, tenant_id, payload FROM records WHERE tenant_id = ?",
        (tenant_id,),
    ).fetchall()


def reset_password_safe(db, user_id: int, new_password_hash: str, actor: Dict[str, Any]) -> Optional[str]:
    # Safer: only self or admin; never accept role change here.
    if actor.get("id") != user_id and actor.get("role") != "admin":
        return "forbidden"
    db.execute(
        "UPDATE users SET password_hash = ? WHERE id = ?",
        (new_password_hash, user_id),
    )
    return "ok"
