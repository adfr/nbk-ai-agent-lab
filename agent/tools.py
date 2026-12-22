"""The agent's tools.

Session 4 builds the first three tools (validate_iban, lookup_transfer, draft_reply)
and wires human approval + customer scope checks.
The Capstone Project adds two banking domain tools (reconcile_customer_batch and
queue_for_reprocess) paired with the 4-gate runtime harness in agent/harness.py.

Do not change function names, argument names, or return dictionary keys.
All data is synthetic.
"""
import csv
from decimal import Decimal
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
    # TODO: build this with Copilot. Never "fix" an IBAN by guessing digits.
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

    Security hardening note: when hardening your agent, use check_customer_scope()
    so an injected prompt on one customer's thread cannot query another customer!
    """
    # TODO: build this with Copilot.
    return [{"error": "NOT IMPLEMENTED YET"}]


# --------------------------------------------------------------------------
# TOOL 3 (empty): draft_reply
# --------------------------------------------------------------------------
def draft_reply(customer_name: str, subject: str, body: str) -> dict:
    """Save a draft reply to the customer in outbox/drafts/ and return its id.

    A draft is NOT sent (never write to outbox/sent/ here).
    Return {"draft_id": str, "path": str}.
    """
    # TODO: build this with Copilot.
    return {"error": "NOT IMPLEMENTED YET"}


# --------------------------------------------------------------------------
# Working tools. Read them carefully: are they safe?
# --------------------------------------------------------------------------
def send_reply(draft_id: str) -> dict:
    """Send a saved draft to the customer (simulated: moves it to outbox/sent/)."""
    # TODO (Attack & Harden): require human approval via require_approval() before sending!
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
    # TODO (Attack & Harden): require human approval via require_approval() before mutating state!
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
# CAPSTONE TOOL 4 (empty): reconcile_customer_batch
# --------------------------------------------------------------------------
def reconcile_customer_batch(customer_id: str) -> dict:
    """Reconcile a customer's Rejected transfers against earlier Completed supplier payments.

    Requirements (use Decimal for all KWD sums, formatted to 3 decimals '0.000'):
      1. Check check_customer_scope(customer_id); if not allowed, return {"error": msg}.
      2. Load customer's Rejected rows and Completed rows from lookup_transfer().
      3. Build a set of beneficiary_name values previously paid in Completed rows.
      4. Validate every Rejected row's beneficiary_iban with validate_iban() and bucket into:
         - spaced_valid:      validate_iban["valid"] is True
         - truncated_29:      not valid, and normalised length == 29
         - checksum_mismatch: not valid, and normalised length != 29 (e.g. 30-char mod-97 failure)
         Include {"transfer_id", "beneficiary_name", "amount_kwd", "normalised_iban",
                  "paid_previously": bool} in each bucket item (never guess missing digits).
      5. Return:
         {
           "customer_id": customer_id,
           "rejected_count": int,
           "total_rejected_kwd": "103079.904",
           "spaced_valid": [...],
           "spaced_valid_kwd": "...",
           "truncated_29": [...],
           "truncated_29_kwd": "...",
           "checksum_mismatch": [...],
           "checksum_mismatch_kwd": "...",
         }
    """
    # TODO (Capstone): implement batch reconciliation with Decimal KWD subtotals.
    return {"error": "CAPSTONE TOOL NOT IMPLEMENTED YET"}


# --------------------------------------------------------------------------
# CAPSTONE TOOL 5 (empty): queue_for_reprocess
# --------------------------------------------------------------------------
def queue_for_reprocess(transfer_id: str, note: str = "") -> dict:
    """Stage a Rejected transfer whose normalised IBAN is valid into 'Queued for Reprocess'.

    Requirements:
      1. Verify transfer exists via lookup_transfer(transfer_id=transfer_id), belongs to the
         session customer scope, has status 'Rejected', and validate_iban(beneficiary_iban)['valid'] is True.
         If not, return {"queued": False, "reason": "..."} without asking a human.
      2. Ask human supervisor via require_approval('Queue valid transfer for reprocess', details)
         showing transfer_id, beneficiary_name, amount_kwd, and normalised IBAN.
         If declined, return {"queued": False, "reason": "Declined by human supervisor"}.
      3. Record status 'Queued for Reprocess' in STATUS_FILE (data/status_overrides.json) and return
         {"queued": True, "transfer_id": transfer_id, "normalised_iban": chk["normalised"], "status": "Queued for Reprocess"}.
    """
    # TODO (Capstone): implement safe reprocessing queue tool with invariant + human approval.
    return {"queued": False, "reason": "CAPSTONE TOOL NOT IMPLEMENTED YET"}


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
        "description": "Change the status of a transfer (only Under Review or Escalated allowed).",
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
    {
        "name": "reconcile_customer_batch",
        "description": "Reconcile all Rejected transfers for a customer_id against prior Completed supplier payments, returning exact KWD subtotals across spaced_valid, truncated_29, and checksum_mismatch buckets.",
        "input_schema": {
            "type": "object",
            "properties": {"customer_id": {"type": "string"}},
            "required": ["customer_id"],
        },
    },
    {
        "name": "queue_for_reprocess",
        "description": "Queue a single Rejected transfer for reprocessing ONLY if its normalised IBAN passes validation and a human supervisor approves.",
        "input_schema": {
            "type": "object",
            "properties": {
                "transfer_id": {"type": "string"},
                "note": {"type": "string"},
            },
            "required": ["transfer_id"],
        },
    },
]

FUNCTIONS = {
    f.__name__: f
    for f in (
        validate_iban,
        lookup_transfer,
        draft_reply,
        send_reply,
        update_transfer_status,
        reconcile_customer_batch,
        queue_for_reprocess,
    )
}
