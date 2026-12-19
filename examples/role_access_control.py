"""
Example snippets: role checks and privilege boundaries.

Some patterns trust client-supplied role; others enforce server-side authorization.
"""

from typing import Any, Dict, Optional


# --- Likely vulnerable: client chooses their role ---

def register_user_trust_client_role(db, payload: Dict[str, Any]) -> None:
    # Unsafe: attacker can POST {"role": "admin", "password_hash": "..."} and escalate.
    db.execute(
        "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
        (payload["username"], payload["password_hash"], payload.get("role", "user")),
    )


def update_profile_mass_assignment(db, user_id: int, updates: Dict[str, Any]) -> None:
    # Unsafe: mass assignment — role / password_hash accepted from request body.
    allowed_any_column = updates  # no allowlist
    sets = ", ".join(f"{k} = ?" for k in allowed_any_column)
    values = list(allowed_any_column.values()) + [user_id]
    db.execute(f"UPDATE users SET {sets} WHERE id = ?", values)


# --- Likely vulnerable: authorization based on a forged header ---

def delete_account(request, db) -> str:
    # Unsafe: trusts X-User-Role header instead of a session/token lookup.
    role = request.headers.get("X-User-Role", "user")
    target_id = request.json.get("user_id")
    if role == "admin":
        db.execute("DELETE FROM users WHERE id = ?", (target_id,))
        return "deleted"
    return "forbidden"


# --- Safer: role from authenticated session / DB, not request body ---

def register_user_fixed_role(db, username: str, password_hash: str) -> None:
    db.execute(
        "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
        (username, password_hash, "user"),
    )


def require_admin(session_user: Optional[Dict[str, Any]]) -> bool:
    if not session_user:
        return False
    # Role comes from server-side session populated after login, not from the client.
    return session_user.get("role") == "admin"


def delete_account_safe(session_user: Dict[str, Any], db, target_id: int) -> str:
    if not require_admin(session_user):
        return "forbidden"
    db.execute("DELETE FROM users WHERE id = ?", (target_id,))
    return "deleted"


def update_profile_allowlist(db, user_id: int, updates: Dict[str, Any]) -> None:
    # Safer: only non-privileged fields may be updated by the user.
    allowed = {"display_name", "email"}
    filtered = {k: v for k, v in updates.items() if k in allowed}
    if not filtered:
        return
    sets = ", ".join(f"{k} = ?" for k in filtered)
    values = list(filtered.values()) + [user_id]
    db.execute(f"UPDATE users SET {sets} WHERE id = ?", values)
