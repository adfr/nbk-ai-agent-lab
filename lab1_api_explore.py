"""Day 1 · Lab 1 Part B: Hands-on LLM Mechanics & Gemini Helium API Explorer (20 min).

Run inside your Codespace:
    python lab1_api_explore.py
    python lab1_api_explore.py --mock   # offline fallback if Wi-Fi blips

Three live engineering experiments matching Session 1 theory (using gemini-helium):
  1. Tokenization & The Jagged Frontier (English vs. Arabic tokens + 29-char IBAN blind spot)
  2. Thinking Effort (`thinking_level="minimal"` vs. `"high"` — latency, thought tokens & accuracy)
  3. Context Engineering & Strict JSON Schema extraction on data/branch-notice.txt
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys
import time

from agent.loop import MODEL, get_genai_client
from run import KEY_SETUP_HELP

ROOT = Path(__file__).resolve().parent
BRANCH_NOTICE = (ROOT / "data" / "branch-notice.txt").read_text()

IBAN_TRUNCATED = "KW38GULB436283394631409849453"          # 29 chars (missing final digit!)
IBAN_SPACED_OK = "KW15 NBOK 6992 8283 6098 4809 7720 02"  # 30 chars once spaces removed


def python_iban_truth(raw: str) -> str:
    norm = "".join(raw.split()).upper()
    rearranged = norm[4:] + norm[:4]
    mod_ok = len(norm) == 30 and norm.isalnum() and (int("".join(str(int(c, 36)) for c in rearranged)) % 97 == 1)
    return f"len={len(norm)}, mod97_valid={mod_ok}"


def run_mock() -> None:
    print("=== [MOCK MODE] Experiment 1: Tokenization & Jagged Frontier ===")
    print("  English ('Payment was rejected by the portal.')  -> ~7 tokens")
    print("  Arabic  ('تم رفض التحويل البنكي من البوابة.')    -> ~15 tokens (~2.1x density)")
    print("  KWD     ('KWD 103,079.904')                      -> ~7 subword digit chunks")
    print(f"  Python ground truth IBAN 1: {python_iban_truth(IBAN_TRUNCATED)}")
    print(f"  Python ground truth IBAN 2: {python_iban_truth(IBAN_SPACED_OK)}")
    print("\n=== [MOCK MODE] Experiment 2: Thinking Effort (minimal vs. high on gemini-helium) ===")
    print("  thinking_level='minimal' -> ~350 ms, ~0 thought tokens (fast pattern response)")
    print("  thinking_level='high'    -> ~1800 ms, ~240 thought tokens (deliberate step-by-step verification)")
    print("\n=== [MOCK MODE] Experiment 3: Strict JSON Schema on branch-notice.txt ===")
    sample = {
        "effective_date": "2027-02-01",
        "cash_deposit_threshold_kwd": 3000,
        "required_source_of_funds_form": "Form CO-12, version 4",
        "old_form_last_valid_date": "2027-01-31",
        "cheque_book_rule": "Mobile app only",
        "compensation_promised": "NOT STATED",
    }
    print(json.dumps(sample, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser(description="Day 1 Lab 1 — Gemini Helium API & Token Mechanics Explorer")
    parser.add_argument("--mock", action="store_true", help="Run offline demonstration without API calls")
    args = parser.parse_args()

    if args.mock or os.environ.get("MOCK_LLM") == "1":
        run_mock()
        return

    if not (os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")):
        sys.exit(KEY_SETUP_HELP.strip())

    from google.genai import types

    client = get_genai_client()

    # ------------------------------------------------------------------
    # Experiment 1: Token counts (English vs Arabic vs KWD) & IBAN trap
    # ------------------------------------------------------------------
    print("=" * 72)
    print(f"EXPERIMENT 1 · Tokenization & IBAN Character Trap (Model: {MODEL})")
    print("=" * 72)
    samples = [
        ("English sentence", "Your corporate supplier transfer was rejected due to an invalid IBAN."),
        ("Arabic equivalent", "تم رفض التحويل البنكي للمورد بسبب خطأ في رقم الآيبان للمستفيد."),
        ("KWD amount & IBAN", f"Total KWD 103,079.904 -> {IBAN_TRUNCATED}"),
    ]
    for label, text in samples:
        try:
            n_tok = client.models.count_tokens(model=MODEL, contents=text).total_tokens
        except Exception:
            # Vertex AI Express Mode (AQ.... keys) blocks standalone CountTokens;
            # read exact prompt_token_count from GenerateContent usage_metadata instead.
            ping = client.models.generate_content(
                model=MODEL,
                contents=text,
                config=types.GenerateContentConfig(
                    thinking_config=types.ThinkingConfig(thinking_level="minimal")
                ),
            )
            n_tok = getattr(ping.usage_metadata, "prompt_token_count", 0) or 0
        print(f"  {label:18s}: {n_tok:2d} tokens  |  chars={len(text):2d}  |  {text}")

    iban_prompt = (
        "Without writing or running code, give an immediate visual check of character count (excluding spaces) "
        "and whether ISO 13616 mod-97 passes for each IBAN in 2 short bullets:\n"
        f"1) {IBAN_TRUNCATED}\n2) {IBAN_SPACED_OK}"
    )
    resp_iban = client.models.generate_content(
        model=MODEL,
        contents=iban_prompt,
        config=types.GenerateContentConfig(
            thinking_config=types.ThinkingConfig(thinking_level="minimal")
        ),
    )
    print("\n  LLM fast visual check (thinking_level='minimal'):")
    for ln in (resp_iban.text or "").strip().splitlines():
        print("   ", ln)
    print("  Python deterministic truth:")
    print(f"    1) {IBAN_TRUNCATED} -> {python_iban_truth(IBAN_TRUNCATED)}")
    print(f"    2) {IBAN_SPACED_OK} -> {python_iban_truth(IBAN_SPACED_OK)}")

    # ------------------------------------------------------------------
    # Experiment 2: Thinking Effort (`minimal` vs `high`) on Gemini Helium
    # (Note: Gemini 4 & Helium deprecated legacy `temperature` sampling in
    #  favour of explicit `thinking_level` + structured `response_schema`.)
    # ------------------------------------------------------------------
    print("\n" + "=" * 72)
    print("EXPERIMENT 2 · Thinking Effort: thinking_level='minimal' vs 'high'")
    print("=" * 72)
    t_prompt = (
        "A 60-month KWD 350,000 SME loan at 7.25% annual interest includes a 6-month principal "
        "grace period. In 2 concise sentences, explain how many months remain to amortise principal "
        "and why dividing KWD 350,000 by 60 understates annual debt service."
    )
    for level in ("minimal", "high"):
        t0 = time.time()
        r = client.models.generate_content(
            model=MODEL,
            contents=t_prompt,
            config=types.GenerateContentConfig(
                thinking_config=types.ThinkingConfig(thinking_level=level)
            ),
        )
        ms = int((time.time() - t0) * 1000)
        um = r.usage_metadata
        thought_toks = getattr(um, "thoughts_token_count", 0) or 0
        out_toks = getattr(um, "candidates_token_count", 0) or 0
        ans = " ".join((r.text or "").strip().split())
        print(f"\n  thinking_level='{level}'  ({ms} ms | thought_tokens={thought_toks} | output_tokens={out_toks}):")
        print(f"    {ans}")

    # ------------------------------------------------------------------
    # Experiment 3: Strict JSON Schema extraction on branch-notice.txt
    # ------------------------------------------------------------------
    print("\n" + "=" * 72)
    print("EXPERIMENT 3 · Strict JSON Schema Extraction on data/branch-notice.txt")
    print("=" * 72)
    schema = {
        "type": "object",
        "properties": {
            "effective_date": {"type": "string"},
            "cash_deposit_threshold_kwd": {"type": "number"},
            "required_source_of_funds_form": {"type": "string"},
            "old_form_last_valid_date": {"type": "string"},
            "cheque_book_rule": {"type": "string"},
            "compensation_promised": {"type": "string", "description": "Write NOT STATED if absent"},
        },
        "required": [
            "effective_date",
            "cash_deposit_threshold_kwd",
            "required_source_of_funds_form",
            "old_form_last_valid_date",
            "cheque_book_rule",
            "compensation_promised",
        ],
    }
    r_json = client.models.generate_content(
        model=MODEL,
        contents=(
            "Extract the operational rules strictly from <notice>. "
            "If a field is not stated in <notice>, output 'NOT STATED'.\n\n"
            f"<notice>\n{BRANCH_NOTICE}\n</notice>"
        ),
        config=types.GenerateContentConfig(
            thinking_config=types.ThinkingConfig(thinking_level="low"),
            response_mime_type="application/json",
            response_schema=schema,
        ),
    )
    print(json.dumps(json.loads(r_json.text), indent=2, ensure_ascii=False))
    print("\nTry adding a new required field (e.g. branches_affected) to `schema` above and re-running!")


if __name__ == "__main__":
    main()
