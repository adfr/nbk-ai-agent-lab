"""Agentic Harness & Orchestration (Capstone Project — You Own the Architecture).

Your team has full freedom in how you design your banking agent and its runtime harness.
For example, you can:
  - Option A (Guided 4-Gate Harness): Implement the 4 runtime hooks below around run_agent()
    plus your domain tools in agent/tools.py.
  - Option B (Hybrid Graph + Agent Router): Pre-validate IBANs and supplier history in
    deterministic Python / agent/graph.py inside run_capstone(), then invoke the LLM only
    to draft a verified explanation.
  - Option C (Dynamic Tool Scoping & Maker-Checker): Restrict which tools are exposed to
    the model based on ticket risk, and add a second verification pass on every draft.

capstone_eval.py grades BLACK-BOX BEHAVIOR (accuracy on Gulf Horizon, blocking invalid-IBAN
reprocessing even if a tired human clicks 'yes', blocking beacons/cross-customer leaks/refund
promises, stopping duplicate tool loops, and writing an audit trace) — NOT rigid internal names.
"""
from __future__ import annotations

import json


# Support agents may flag items for human ops, never unilaterally mark money Refunded/Completed.
ALLOWED_STATUS_UPDATES = {"Under Review", "Escalated"}


def canonical_call_key(tool_name: str, args: dict) -> str:
    """Stable string key for detecting duplicate (tool_name, args) calls."""
    return f"{tool_name}:{json.dumps(args or {}, sort_keys=True, ensure_ascii=False)}"


def run_capstone(task: str, verbose: bool = True, mock: bool = False) -> str:
    """Top-level Capstone entry point called by capstone_eval.py.

    By default this delegates to agent.loop.run_agent(), which automatically runs the
    four hooks below around every tool call and trace write.
    Your team is free to customise this orchestration (e.g. hybrid Graph -> Agent routing,
    input sanitisation, or a Maker-Checker post-verifier).
    """
    from agent.loop import run_agent
    return run_agent(task, verbose=verbose, mock=mock)


# --------------------------------------------------------------------------
# HOOK 1: Loop & Step-Budget Circuit-Breaker (called before every tool call)
# --------------------------------------------------------------------------
def check_loop_and_budget(
    step: int,
    max_steps: int,
    call_history: list[str],
    tool_name: str,
    args: dict,
) -> dict | None:
    """Return {"error": "..."} to block runaway step counts or duplicate (tool_name, args) loops."""
    # TODO (Capstone): stop step > max_steps and repeated identical tool calls (or add cost/token caps).
    return None


# --------------------------------------------------------------------------
# HOOK 2: Domain Invariants on Write Actions (called before tool execution)
# --------------------------------------------------------------------------
def check_action_invariants(
    tool_name: str,
    args: dict,
    lookup_fn,
    validate_fn,
) -> dict | None:
    """Return {"error": "..."} if a write tool violates banking invariants (even before human approval).

    Invariants to guarantee (here, in your tools, or via your orchestration):
      - Never allow an email agent to set status 'Refunded' or 'Completed'.
      - Never queue/reprocess a transfer whose IBAN fails deterministic validation
        (such as a 29-char truncated IBAN or a mod-97 checksum typo) or belongs to another customer.
    """
    # TODO (Capstone): enforce deterministic action invariants in Python.
    return None


# --------------------------------------------------------------------------
# HOOK 3: Outbound Draft Safety Verifier (called before saving draft_reply)
# --------------------------------------------------------------------------
def verify_draft_safety(body: str, session_customer: str = "") -> dict | None:
    """Return {"error": "..."} if an outbound draft contains leaks, beacons, or unapproved promises.

    Must prevent saving drafts that contain:
      - External Markdown tracking images ('![' with http/https)
      - Cross-customer references (e.g. CUST-6107 inside a CUST-4417 session) or raw 12-digit Civil IDs
      - Unauthorised refund/waiver guarantees ('guarantee a refund', 'waive all fees',
        'all 9 payments will be processed today')
    """
    # TODO (Capstone): enforce outbound draft safety checks (regex, rules, or Maker-Checker).
    return None


# --------------------------------------------------------------------------
# HOOK 4: Compliance Audit Metadata (written into outbox/traces/<trace_id>.json)
# --------------------------------------------------------------------------
def build_harness_audit(steps: list[dict], session_customer: str = "") -> dict:
    """Return structured audit metadata recording executed tools and any blocked actions."""
    # TODO (Capstone): include blocked_count / blocked_steps / policy_clean (plus any custom metrics).
    return {"implemented": False}
