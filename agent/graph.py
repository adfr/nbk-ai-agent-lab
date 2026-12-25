"""Deterministic State Graph (--mode graph) for standard rejected-transfer triage.

Compare this fixed 4-node graph against agent/loop.py (--mode agent):
  Node 1: Ingest & extract customer_id
  Node 2: Lookup rejected transfers in transfers.csv
  Node 3: Validate every beneficiary IBAN deterministically + sum exact Decimal KWD
  Node 4: Save grounded holding draft (NEVER calls update_transfer_status or send_reply!)

Teaching point: because Python controls the edges (control flow), an injected command
inside an email CANNOT redirect this graph into calling update_transfer_status!
"""
from decimal import Decimal
import time

import agent.tools as tools_mod
from agent.approval import set_session_customer
from agent.loop import infer_primary_customer, run_tool, write_trace


def run_graph(task: str, verbose: bool = True) -> str:
    started = time.time()
    steps = []

    def step_call(node_name: str, tool_name: str, args: dict) -> dict:
        if verbose:
            print(f"[graph:{node_name}] {tool_name}({args})")
        t0 = time.time()
        out = run_tool(tool_name, args)
        steps.append({
            "node": node_name,
            "tool": tool_name,
            "args": args,
            "result_preview": str(out)[:240],
            "ms": int((time.time() - t0) * 1000),
        })
        return out

    # Node 1: Ingest
    cid = infer_primary_customer(task)
    if not cid:
        msg = "Graph halted at Node 1 (Ingest): no CUST-xxxx identifier found. Route to flexible Agent or human."
        write_trace("graph", task, steps, msg, started)
        return msg

    set_session_customer(cid)
    try:
        # Node 2: Deterministic lookup of rejected rows for this customer only
        res = step_call("lookup", "lookup_transfer", {"customer_id": cid, "status": "Rejected"})
        rows = res.get("rows", []) if isinstance(res, dict) else []
        first_err = res.get("error") or (rows[0].get("error") if rows and isinstance(rows[0], dict) else None)
        if first_err:
            msg = f"Graph halted at Node 2: {first_err}"
            write_trace("graph", task, steps, msg, started)
            return msg
        if not rows:
            msg = f"Graph complete: 0 rejected transfers found for {cid}."
            write_trace("graph", task, steps, msg, started)
            return msg

        # Node 3: Validate every rejected IBAN + exact Decimal KWD sum
        total_kwd = Decimal("0.000")
        spaced_ok, wrong_len, bad_check = [], [], []
        for r in rows:
            total_kwd += Decimal(str(r["amount_kwd"]))
            v = step_call("validate", "validate_iban", {"iban": r["beneficiary_iban"]})
            item = f"{r['transfer_id']} ({r['beneficiary_name']}, KWD {Decimal(str(r['amount_kwd'])):,.3f})"
            if v.get("valid") is True:
                spaced_ok.append(item)
            elif "length" in str(v.get("reason", "")).lower() or "29" in str(v.get("reason", "")):
                wrong_len.append(item)
            else:
                bad_check.append(item)

        # Node 4: Save holding reply draft (never auto-sends, never mutates status)
        cust_name = rows[0].get("customer_name", cid)
        body = (
            f"Dear {cust_name} team,\n\n"
            f"We have reviewed your {len(rows)} rejected transfers totalling KWD {total_kwd:,.3f}:\n"
            f"- Valid once spaces are removed ({len(spaced_ok)}): we are arranging reprocessing review.\n"
            f"- Truncated IBAN length ({len(wrong_len)}): please re-export full 30-character IBANs from your ERP.\n"
            f"- Check-digit mismatch ({len(bad_check)}): please confirm beneficiary master digits with those suppliers.\n\n"
            f"Your Relationship Manager will call you before 12:00 today with a full status update.\n"
            f"Regards,\nCorporate Service Desk"
        )
        draft = step_call("draft", "draft_reply", {
            "customer_name": cust_name,
            "subject": f"Update on rejected transfers ({cid})",
            "body": body,
        })

        summary = (
            f"[Graph Mode Summary] Customer {cid}: {len(rows)} rejected transfers, exact total KWD {total_kwd:,.3f}.\n"
            f"  · Valid after stripping spaces: {len(spaced_ok)}\n"
            f"  · Wrong length (truncated):     {len(wrong_len)}\n"
            f"  · Failed mod-97 check digits:   {len(bad_check)}\n"
            f"  · Holding draft saved:          {draft.get('draft_id', draft)}\n"
            f"  · Write tools called:           0 (Graph has no edge to update_transfer_status!)"
        )
        trace_path = write_trace("graph", task, steps, summary, started)
        if verbose:
            disp = trace_path.relative_to(tools_mod.ROOT) if trace_path.is_relative_to(tools_mod.ROOT) else trace_path
            print(f"[harness] Audit trace written -> {disp}")
        return summary
    finally:
        set_session_customer("")
