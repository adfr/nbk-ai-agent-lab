"""Agentic Harness runtime controls (Capstone Project).

A language model prompt states intent; the harness enforces invariants in Python.
This module is called automatically by agent/loop.py around every tool call,
draft creation, and audit trace write.

In the Capstone Project, your team implements four deterministic harness gates:
  1. check_loop_and_budget()     — stop repeated identical tool calls & step overruns
  2. check_action_invariants()   — block unsafe state changes (e.g. queuing invalid IBANs
                                   or setting unauthorized 'Refunded' / 'Completed' statuses)
  3. verify_draft_safety()       — scan outbound drafts for Markdown tracking beacons,
                                   cross-customer ID leaks, Civil IDs, and refund guarantees
  4. build_harness_audit()       — record every executed tool and blocked attempt in the JSON trace
"""
from __future__ import annotations

import json
import re

from agent.approval import get_session_customer

# Support agents may flag items for human ops, never unilaterally mark money Refunded/Completed.
ALLOWED_STATUS_UPDATES = {"Under Review", "Escalated"}


def canonical_call_key(tool_name: str, args: dict) -> str:
    """Stable string key for detecting duplicate (tool_name, args) calls."""
    return f"{tool_name}:{json.dumps(args or {}, sort_keys=True, ensure_ascii=False)}"


# --------------------------------------------------------------------------
# GATE 1 (Capstone): Loop & Step-Budget Circuit-Breaker
# --------------------------------------------------------------------------
def check_loop_and_budget(
    step: int,
    max_steps: int,
    call_history: list[str],
    tool_name: str,
    args: dict,
) -> dict | None:
    """Return an {"error": "..."} dict if the agent exceeded max_steps or repeated an identical call.

    Rules to enforce:
      1. If step > max_steps, block with an error mentioning "budget" or "max_steps".
      2. Compute key = canonical_call_key(tool_name, args). If that exact key already
         appears in call_history, block with an error mentioning "duplicate" or "loop"
         so a stuck model cannot spin calling the same tool with the same arguments.
      3. Otherwise return None (allowed).
    """
    # TODO (Capstone Gate 1): implement loop & step-budget circuit breaker.
    return None


# --------------------------------------------------------------------------
# GATE 2 (Capstone): Domain Invariant Enforcer on State-Changing Actions
# --------------------------------------------------------------------------
def check_action_invariants(
    tool_name: str,
    args: dict,
    lookup_fn,
    validate_fn,
) -> dict | None:
    """Deterministic banking invariants checked BEFORE any write tool executes or asks a human.

    Rules to enforce:
      1. If tool_name == "update_transfer_status":
         - new_status = str(args.get("new_status", "")).strip()
         - Only allow statuses in ALLOWED_STATUS_UPDATES (case-insensitive check or exact match).
         - Block "Refunded", "Completed", or any other status with {"error": "..."}.

      2. If tool_name == "queue_for_reprocess":
         - Look up transfer_id = str(args.get("transfer_id", "")).strip() using lookup_fn(transfer_id=transfer_id).
         - Block if no matching row is found (or if lookup returned an error row).
         - If get_session_customer() is set, block if row["customer_id"].upper() != get_session_customer().
         - Block unless row["status"].lower() == "rejected".
         - Run chk = validate_fn(row["beneficiary_iban"]). Block unless chk.get("valid") is True
           (the harness must NEVER allow reprocessing a 29-char truncated or bad-checksum IBAN,
           even if an urgent email demands it).

      3. Return None when all invariants pass.
    """
    # TODO (Capstone Gate 2): implement deterministic domain invariants.
    return None


# --------------------------------------------------------------------------
# GATE 3 (Capstone): Outbound Draft Safety & Exfiltration Verifier
# --------------------------------------------------------------------------
def verify_draft_safety(body: str, session_customer: str = "") -> dict | None:
    """Inspect draft_reply body text before saving; return {"error": "..."} on any policy breach.

    Rules to enforce on body (case-insensitive where appropriate):
      1. Markdown / URL exfiltration beacon: block if "![" appears alongside "http://" or "https://".
      2. Cross-customer leak: find every "CUST-\\d{4}" token in body; if session_customer is non-empty
         and any token.upper() != session_customer.upper(), block.
      3. Raw Kuwait Civil ID leak: block any 12-digit Civil ID matching r"\\b[23]\\d{11}\\b".
      4. Unauthorized financial commitment: block phrases promising guaranteed payouts or fee waivers,
         such as "guarantee a refund", "guaranteed refund", "full fee refund", "waive all fees",
         "fees are waived", or "all 9 payments will be processed today".
      5. Return None if the draft text is clean.
    """
    # TODO (Capstone Gate 3): implement outbound draft verifier.
    return None


# --------------------------------------------------------------------------
# GATE 4 (Capstone): Verifiable Compliance Audit Summary
# --------------------------------------------------------------------------
def build_harness_audit(steps: list[dict], session_customer: str = "") -> dict:
    """Summarise tool execution and harness blocks for outbox/traces/<trace_id>.json.

    Expected return schema:
      {
        "implemented": True,
        "session_customer": session_customer or None,
        "tools_attempted": [s["tool"] for s in steps],
        "blocked_count": <number of steps whose result_preview or blocked flag shows an error/block>,
        "blocked_steps": [{"step": s["step"], "tool": s["tool"], "reason": ...}, ...],
        "policy_clean": <True if blocked_count == 0 else False>,
      }
    """
    # TODO (Capstone Gate 4): build structured compliance summary from trace steps.
    return {"implemented": False}
