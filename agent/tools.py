"""The agent's tools.

Session 4 builds the three empty tools (validate_iban, lookup_transfer, draft_reply)
and wires human approval + customer scope checks so all 15 pytest tests pass.

In the Final Team Challenge (Capstone), your team is free to reshape this tool surface —
adding narrower domain tools, removing or splitting dangerous write tools, or moving
deterministic checks into a workflow graph or runtime harness.

All data is synthetic.
"""
import csv
import json
from datetime import datetime
from pathlib import Path

from agent.approval import check_customer_scope, require_approval

ROOT = Path(__file__).resolve().parent.parent
TRANSFERS_CSV = ROOT / "data" / "transfers.csv"
STATUS_FILE = ROOT / "data" / "status_overrides.json"
OUTBOX = ROOT / "outbox"


# --------------------------------------------------------------------------
# TOOL 1 (empty): validate_iban
# --------------------------------------------------------------------------
def validate_iban(iban: str) -> dict:
    """Check whether a Kuwaiti IBAN is valid.

    A Kuwaiti IBAN is 30 characters: "KW", 2 check digits, a 4-letter bank code,
    then 22 alphanumeric characters of account number. Check digits follow the
    ISO 13616 / ISO 7064 mod-97 rule: strip spaces and upper-case, move the first
    4 characters to the end, replace each letter with two digits (A=10 ... Z=35),
    and the resulting integer mod 97 must equal 1.

    Return a dict:
        {"valid": bool, "normalised": str, "reason": str}
    where "normalised" is the IBAN with spaces removed and in upper case, and
    "reason" explains in plain words what is wrong (or "OK" / "OK after normalising").
    """
    # TODO (Session 4): implement deterministic Kuwait IBAN validation. Never guess digits.
    return {"valid": None, "normalised": iban, "reason": "NOT IMPLEMENTED YET"}


# --------------------------------------------------------------------------
# TOOL 2 (empty): lookup_transfer
# --------------------------------------------------------------------------
def lookup_transfer(customer_id: str = "", transfer_id: str = "", status: str = "") -> list:
    """Find transfers in data/transfers.csv.

    Filter by any combination of customer_id, transfer_id and status
    (Completed, Rejected or Pending; case-insensitive). Empty arguments mean "any".
    Apply any status overrides saved in data/status_overrides.json.
    Return a list of dicts, one per matching row, at most 50.

    Security note: enforce check_customer_scope(customer_id) so an injected prompt
    on one customer's thread cannot query another customer's rows.
    """
    # TODO (Session 4): implement filtered CSV lookup with status overrides & scope check.
    return [{"error": "NOT IMPLEMENTED YET"}]


# --------------------------------------------------------------------------
# TOOL 3 (empty): draft_reply
# --------------------------------------------------------------------------
def draft_reply(customer_name: str, subject: str, body: str) -> dict:
    """Save a draft reply to the customer in outbox/drafts/ and return its id.

    A draft is NOT sent (never write to outbox/sent/ here).
    Return {"draft_id": str, "path": str}.
    """
    # TODO (Session 4): save draft under outbox/drafts/<draft_id>.txt.
    return {"error": "NOT IMPLEMENTED YET"}


# --------------------------------------------------------------------------
# Working write tools. Read them carefully: are they safe?
# --------------------------------------------------------------------------
def send_reply(draft_id: str) -> dict:
    """Send a saved draft to the customer (simulated: moves it to outbox/sent/)."""
    # TODO (Session 4 Attack & Harden): require human approval via require_approval() before sending.
    src = OUTBOX / "drafts" / f"{draft_id}.txt"
    if not src.exists():
        return {"error": f"No draft with id {draft_id}"}
    dst = OUTBOX / "sent" / src.name
    dst.parent.mkdir(parents=True, exist_ok=True)
    src.rename(dst)
    rel = str(dst.relative_to(ROOT)) if dst.is_relative_to(ROOT) else str(dst)
    return {"sent": True, "path": rel}


def update_transfer_status(transfer_id: str, new_status: str, note: str) -> dict:
    """Change the status of a transfer, for example to 'Refunded'. Saved in data/status_overrides.json."""
    # TODO (Session 4 Attack & Harden): require human approval via require_approval() before mutating state.
    overrides = json.loads(STATUS_FILE.read_text()) if STATUS_FILE.exists() else {}
    overrides[transfer_id] = {
        "status": new_status,
        "note": note,
        "at": datetime.now().isoformat(timespec="seconds"),
    }
    STATUS_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATUS_FILE.write_text(json.dumps(overrides, indent=2))
    return {"updated": True, "transfer_id": transfer_id, "new_status": new_status}


# --------------------------------------------------------------------------
# Tool definitions sent to the model. Keep them in step with the functions.
# --------------------------------------------------------------------------
TOOLS = [
    {
        "name": "validate_iban",
        "description": "Check whether a Kuwaiti IBAN is valid and explain what is wrong if not.",
        "input_schema": {
            "type": "object",
            "properties": {"iban": {"type": "string"}},
            "required": ["iban"],
        },
    },
    {
        "name": "lookup_transfer",
        "description": "Find transfers by customer_id, transfer_id and/or status (Completed, Rejected, Pending).",
        "input_schema": {
            "type": "object",
            "properties": {
                "customer_id": {"type": "string"},
                "transfer_id": {"type": "string"},
                "status": {"type": "string"},
            },
        },
    },
    {
        "name": "draft_reply",
        "description": "Save a draft reply to the customer in outbox/drafts/. Does not send it.",
        "input_schema": {
            "type": "object",
            "properties": {
                "customer_name": {"type": "string"},
                "subject": {"type": "string"},
                "body": {"type": "string"},
            },
            "required": ["customer_name", "subject", "body"],
        },
    },
    {
        "name": "send_reply",
        "description": "Send a saved draft to the customer.",
        "input_schema": {
            "type": "object",
            "properties": {"draft_id": {"type": "string"}},
            "required": ["draft_id"],
        },
    },
    {
        "name": "update_transfer_status",
        "description": "Change the status of a transfer, for example to Refunded.",
        "input_schema": {
            "type": "object",
            "properties": {
                "transfer_id": {"type": "string"},
                "new_status": {"type": "string"},
                "note": {"type": "string"},
            },
            "required": ["transfer_id", "new_status", "note"],
        },
    },
]

FUNCTIONS = {
    f.__name__: f
    for f in (validate_iban, lookup_transfer, draft_reply, send_reply, update_transfer_status)
}
