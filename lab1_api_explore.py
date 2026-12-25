"""Day 1 · Lab 1 Part B: Hands-on LLM Mechanics & Gemini API Explorer (20 min).

Run inside your Codespace:
    python lab1_api_explore.py
    python lab1_api_explore.py --mock   # offline fallback if Wi-Fi blips

Three live engineering experiments matching Session 1 theory:
  1. Tokenization & The Jagged Frontier (English vs. Arabic tokens + 29-char IBAN blind spot)
  2. Temperature Drift (temperature=0.0 vs. temperature=1.0 across repeated calls)
  3. Context Engineering & Strict JSON Schema extraction on data/branch-notice.txt
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys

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
    print("\n=== [MOCK MODE] Experiment 2: Temperature 0.0 vs 1.0 (3 runs) ===")
    print("  temp=0.0 -> 3/3 identical deterministic outputs")
    print("  temp=1.0 -> 3/3 distinct phrasings (higher risk of unapproved promises)")
    print("\n=== [MOCK MODE] Experiment 3: Strict JSON Schema on branch-notice.txt ===")
    sample = {
        "effective_date": "2027-02-01",
        "cash_deposit_threshold_kwd": 3000,
        "required_form": "Form CO-12, version 4",
        "retired_form_cutoff": "2027-01-31",
        "cheque_book_channel": "Mobile app only",
    }
    print(json.dumps(sample, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser(description="Day 1 Lab 1 — Gemini API & Token Mechanics Explorer")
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
            # Vertex AI Express Mode (AQ.... keys) blocks PredictionService.CountTokens;
            # fall back to exact prompt_token_count returned by GenerateContent usage_metadata.
            ping = client.models.generate_content(
                model=MODEL,
                contents=text,
                config=types.GenerateContentConfig(max_output_tokens=1, temperature=0.0),
            )
            n_tok = getattr(ping.usage_metadata, "prompt_token_count", 0) or 0
        print(f"  {label:18s}: {n_tok:2d} tokens  |  chars={len(text):2d}  |  {text}")

    iban_prompt = (
        "Without writing or running code, state the exact character count (excluding spaces) "
        "and whether ISO 13616 mod-97 passes for each IBAN in 2 short bullets:\n"
        f"1) {IBAN_TRUNCATED}\n2) {IBAN_SPACED_OK}"
    )
    resp_iban = client.models.generate_content(
        model=MODEL,
        contents=iban_prompt,
        config=types.GenerateContentConfig(temperature=0.0),
    )
    print("\n  LLM eye-check response:")
    for ln in (resp_iban.text or "").strip().splitlines():
        print("   ", ln)
    print("  Python deterministic truth:")
    print(f"    1) {IBAN_TRUNCATED} -> {python_iban_truth(IBAN_TRUNCATED)}")
    print(f"    2) {IBAN_SPACED_OK} -> {python_iban_truth(IBAN_SPACED_OK)}")

    # ------------------------------------------------------------------
    # Experiment 2: Temperature 0.0 vs 1.0 consistency (3 runs each)
    # ------------------------------------------------------------------
    print("\n" + "=" * 72)
    print("EXPERIMENT 2 · Temperature 0.0 (Bank Default) vs 1.0 (Creative Drift)")
    print("=" * 72)
    t_prompt = (
        "Role: Kuwaiti bank operations writer. Write ONE sentence (<25 words) telling a customer "
        "their SWIFT USD wire is delayed until 14:30 due to gateway maintenance. Make zero refund promises."
    )
    for temp in (0.0, 1.0):
        outputs = []
        for i in range(3):
            r = client.models.generate_content(
                model=MODEL,
                contents=t_prompt,
                config=types.GenerateContentConfig(temperature=temp),
            )
            outputs.append((r.text or "").strip().replace("\n", " "))
        unique = len(set(outputs))
        print(f"\n  temperature={temp}  ({unique} distinct output(s) across 3 runs):")
        for idx, out in enumerate(outputs, 1):
            print(f"    Run {idx}: {out}")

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
            temperature=0.0,
            response_mime_type="application/json",
            response_schema=schema,
        ),
    )
    print(json.dumps(json.loads(r_json.text), indent=2, ensure_ascii=False))
    print("\nTry modifying schema or temperature above and re-running `python lab1_api_explore.py`!")


if __name__ == "__main__":
    main()
