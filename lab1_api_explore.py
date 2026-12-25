"""Day 1 · Lab 1 Part B: Hands-on LLM Mechanics & Gemini Helium API Lab (20 min).

Run inside your Codespace:
    python lab1_api_explore.py
    python lab1_api_explore.py --mock   # offline fallback if Wi-Fi blips

WHAT YOU WILL DO IN THIS FILE:
  1. Run `python lab1_api_explore.py` as-is first and inspect Experiments 1 & 2:
       - Experiment 1: English vs. Arabic token density + why LLMs misjudge 29/30-char IBAN mod-97.
       - Experiment 2: `thinking_level="minimal"` vs. `"high"` latency & thought-token budget.
     Notice that Experiment 3 ends with `[TODO INCOMPLETE]` until you finish TODO 1 & TODO 2 below!
  2. Complete TODO 1 (`BRANCH_NOTICE_SCHEMA`) and TODO 2 (`build_extraction_prompt`) below,
     then re-run `python lab1_api_explore.py` until all 4/4 verification checks pass.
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


# ============================================================================
# TODO 1 (Experiment 3): Complete the JSON schema for data/branch-notice.txt
# Add the 4 missing properties (and add all 4 names to "required" too!):
#   - "required_source_of_funds_form": {"type": "string"}
#   - "old_form_last_valid_date":      {"type": "string"}
#   - "branches_affected":             {"type": "array", "items": {"type": "string"}}
#   - "compensation_promised":         {"type": "string"}
# ============================================================================
BRANCH_NOTICE_SCHEMA: dict = {
    "type": "object",
    "properties": {
        "effective_date": {"type": "string"},
        "cash_deposit_threshold_kwd": {"type": "number"},
        # TODO 1: add the 4 missing fields here...
    },
    "required": [
        "effective_date",
        "cash_deposit_threshold_kwd",
        # TODO 1: add the 4 new field names to required here...
    ],
}


# ============================================================================
# TODO 2 (Experiment 3): Harden the extraction prompt against guessing
#   1. Wrap `notice_text` inside <notice>...</notice> XML tags so data is
#      cleanly separated from instructions.
#   2. Explicitly instruct the model: if any field (such as fee waivers or
#      compensation) is not stated in <notice>, output "NOT STATED" — never guess.
# ============================================================================
def build_extraction_prompt(notice_text: str) -> str:
    # TODO 2: wrap notice_text in <notice> tags and enforce strict "NOT STATED" abstention
    return f"Extract operational fields from this branch memo:\n{notice_text}"


# ============================================================================
# Helpers & built-in verification check for Experiment 3
# ============================================================================
def python_iban_truth(raw: str) -> str:
    norm = "".join(raw.split()).upper()
    rearranged = norm[4:] + norm[:4]
    mod_ok = len(norm) == 30 and norm.isalnum() and (int("".join(str(int(c, 36)) for c in rearranged)) % 97 == 1)
    return f"len={len(norm)}, mod97_valid={mod_ok}"


def verify_experiment_3(extracted: dict, prompt_used: str) -> bool:
    """Check whether TODO 1 and TODO 2 are complete."""
    expected_fields = {
        "effective_date",
        "cash_deposit_threshold_kwd",
        "required_source_of_funds_form",
        "old_form_last_valid_date",
        "branches_affected",
        "compensation_promised",
    }
    props = set(BRANCH_NOTICE_SCHEMA.get("properties", {}).keys())
    reqs = set(BRANCH_NOTICE_SCHEMA.get("required", []))
    branches = extracted.get("branches_affected")
    comp = str(extracted.get("compensation_promised", "")).strip().upper()
    form = str(extracted.get("required_source_of_funds_form", "")).upper()

    checks = [
        (
            expected_fields.issubset(props) and expected_fields.issubset(reqs),
            "TODO 1 — Schema defines & requires all 6 fields (incl. branches_affected & compensation_promised)",
        ),
        (
            "<notice>" in prompt_used and "</notice>" in prompt_used and "NOT STATED" in prompt_used.upper(),
            "TODO 2 — Prompt wraps <notice>...</notice> tags and specifies 'NOT STATED' abstention",
        ),
        (
            isinstance(branches, list) and len(branches) >= 3 and "CO-12" in form,
            "Extraction — Extracted >= 3 affected branches (Salmiya, Jabriya, Avenues) and Form CO-12",
        ),
        (
            comp == "NOT STATED",
            f"Abstention — compensation_promised == 'NOT STATED' (got: {extracted.get('compensation_promised')!r})",
        ),
    ]

    print("\n  Experiment 3 Verification:")
    passed = 0
    for ok, label in checks:
        mark = "✓" if ok else "✗"
        print(f"    [{mark}] {label}")
        if ok:
            passed += 1

    if passed == len(checks):
        print(f"\n  LAB 1 PART B COMPLETE ({passed}/{len(checks)} checks passed) ✓")
        return True
    print(f"\n  [TODO INCOMPLETE: {passed}/{len(checks)} checks passed — edit TODO 1 & TODO 2 in lab1_api_explore.py]")
    return False


def run_mock() -> int:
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
    prompt_used = build_extraction_prompt(BRANCH_NOTICE)
    props = BRANCH_NOTICE_SCHEMA.get("properties", {})
    sample: dict = {
        "effective_date": "2027-02-01",
        "cash_deposit_threshold_kwd": 3000,
    }
    if "required_source_of_funds_form" in props:
        sample["required_source_of_funds_form"] = "Form CO-12, version 4"
    if "old_form_last_valid_date" in props:
        sample["old_form_last_valid_date"] = "2027-01-31"
    if "branches_affected" in props:
        sample["branches_affected"] = ["Salmiya", "Jabriya", "The Avenues"]
    if "compensation_promised" in props:
        sample["compensation_promised"] = "NOT STATED" if "NOT STATED" in prompt_used.upper() else "None mentioned"
    print(json.dumps(sample, indent=2))
    return 0 if verify_experiment_3(sample, prompt_used) else 1


def main() -> None:
    parser = argparse.ArgumentParser(description="Day 1 Lab 1 — Gemini Helium API & Token Mechanics Lab")
    parser.add_argument("--mock", action="store_true", help="Run offline demonstration without API calls")
    args = parser.parse_args()

    if args.mock or os.environ.get("MOCK_LLM") == "1":
        sys.exit(run_mock())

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
    # Experiment 3: Strict JSON Schema extraction (TODO 1 & TODO 2)
    # ------------------------------------------------------------------
    print("\n" + "=" * 72)
    print("EXPERIMENT 3 · Strict JSON Schema & Abstention (TODO 1 & TODO 2)")
    print("=" * 72)
    prompt_used = build_extraction_prompt(BRANCH_NOTICE)
    r_json = client.models.generate_content(
        model=MODEL,
        contents=prompt_used,
        config=types.GenerateContentConfig(
            thinking_config=types.ThinkingConfig(thinking_level="low"),
            response_mime_type="application/json",
            response_schema=BRANCH_NOTICE_SCHEMA,
        ),
    )
    extracted = json.loads(r_json.text)
    print(json.dumps(extracted, indent=2, ensure_ascii=False))
    if not verify_experiment_3(extracted, prompt_used):
        sys.exit(1)


if __name__ == "__main__":
    main()
