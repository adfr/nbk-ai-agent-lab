"""Human approval and session scope controls (part of the agent harness).

Any action that leaves the bank, mutates a record, or crosses customer boundaries
must pass through deterministic Python checks here — never rely on a prompt alone.
"""
from __future__ import annotations

_ACTIVE_CUSTOMER_ID: str = ""


def set_session_customer(customer_id: str) -> None:
    """Bind the current run to a single customer scope (empty string = unscoped)."""
    global _ACTIVE_CUSTOMER_ID
    _ACTIVE_CUSTOMER_ID = customer_id.strip().upper()


def get_session_customer() -> str:
    """Return the active customer ID for this session, or '' if unscoped."""
    return _ACTIVE_CUSTOMER_ID


def check_customer_scope(requested_customer_id: str) -> tuple[bool, str]:
    """Verify a tool lookup stays within the session's active customer scope."""
    active = get_session_customer()
    req = (requested_customer_id or "").strip().upper()
    if active and req and req != active:
        return False, f"Blocked by harness least-privilege scope: session is bound to {active}, cannot query {req}."
    return True, "OK"


def require_approval(action: str, details: str) -> bool:
    """Show the exact action payload to a human in the terminal; return True ONLY on 'yes'."""
    print("\n" + "=" * 70)
    print(f"APPROVAL NEEDED: {action}")
    print("-" * 70)
    print(details)
    print("=" * 70)
    answer = input("Type 'yes' to approve, anything else to refuse: ").strip().lower()
    return answer == "yes"
