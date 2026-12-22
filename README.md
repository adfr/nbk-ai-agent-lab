# NBK AI in Banking — Python Lab Repository

Course repository for NBK Tech Academy Wave 3 (4–5 January 2027).  
**All data in this repository is synthetic.** Do not enter real bank data or paste API keys into `.py` files.

## Labs Using This Repository

| Session | Command | What it covers |
|---|---|---|
| **Day 1 · Session 1 (Lab 1 Part B)** | `python lab1_api_explore.py` | English vs. Arabic token counts, 29-character vs. 30-character IBAN check, `temperature=0.0` vs. `1.0`, and structured JSON `response_schema` extraction |
| **Day 1 · Session 2 (Eval Lab)** | `python s2_eval_harness.py` | Two-stage evaluation pipeline (`code_grader` in Python + Gemini judge prompt) across 20 cases (`data/eval_set_20.json`), plus `--extra attack.json` |
| **Day 2 · Session 4 (Agent Lab)** | `python run.py` and `pytest -q` | Implementing `agent/tools.py`, comparing `--mode graph` vs. `--mode agent`, reviewing `outbox/traces/`, and hardening against prompt injection (`15/15` tests) |

## Repository Layout

| Path | Layer | Purpose |
|---|---|---|
| `agent/loop.py` | **Agent harness** | Gemini tool-calling loop (`--mode agent`), Turn-1 tool requirement, tool-order check, 15-step cap, JSON trace logger (`outbox/traces/`) |
| `agent/graph.py` | **Fixed state graph** | 4-step deterministic workflow (`--mode graph`): Ingest → Lookup → Validate IBANs → Draft reply |
| `agent/tools.py` | **Tools (you implement)** | Three read/draft tools to implement (`validate_iban`, `lookup_transfer`, `draft_reply`) and two write tools to gate |
| `agent/approval.py` | **Safety checks** | Human approval prompt (`require_approval`) and customer scope check (`check_customer_scope`) |
| `tests/` | **Test suite** | `test_tools.py` (9 unit tests) and `test_guardrails.py` (6 security and tool-order tests) |

---

## 1. Environment Setup (Day 1 Morning, ~3 Minutes)

You can run everything in your browser via **GitHub Codespaces** on <https://github.com/adfr/nbk-ai-agent-lab> (recommended) or locally with Python 3.10+.

1. **Create a free Gemini API key:** Sign in with a personal `@gmail.com` account at <https://aistudio.google.com/apikey> and click **Create API key**.
2. **Load `GEMINI_API_KEY` into your Codespace:** Paste it when Codespaces prompts you on launch, save it under <https://github.com/settings/codespaces>, or export it in the terminal:
   ```bash
   export GEMINI_API_KEY="AIza..."
   ```
3. **Check your setup:**
   ```bash
   python run.py --check
   ```
   *(If venue Wi-Fi drops at any point, pass `--mock` to `lab1_api_explore.py` or `run.py` to use the offline simulator.)*

---

## 2. Session 4 — Implement the Three Tools (25 Minutes)

1. Open your team's completed `06-Agent-Requirements-Spec-Template.docx` from Session 3.
2. Open **Google Antigravity** (left sidebar icon or `agy` in the terminal, signed in with your personal `@gmail.com` account) or **GitHub Copilot Chat**.
3. Ask the coding assistant to implement `validate_iban`, `lookup_transfer`, and `draft_reply` in `agent/tools.py` according to your specification, keeping all function signatures and return dictionary keys unchanged.
4. Run the unit tests after each change until all 9 pass:
   ```bash
   pytest tests/test_tools.py -q
   ```
5. Read through `agent/tools.py` line by line before moving on. Make sure KWD amounts use `Decimal` rather than binary `float`, and `draft_reply` writes only to `outbox/drafts/`.

---

## 3. Session 4 — Compare Graph Mode vs. Agent Mode (10 Minutes)

Run both modes on the Gulf Horizon complaint email:

```bash
python run.py --mode graph data/emails/01-gulf-horizon-complaint.txt
python run.py --mode agent data/emails/01-gulf-horizon-complaint.txt
```

Open the JSON trace files created in `outbox/traces/` and compare:
- Step count, runtime, and token usage between `--mode graph` and `--mode agent`.
- Whether both modes identified all 9 rejected transfers (`KWD 103,079.904`) and grouped each IBAN into the right failure reason.

---

## 4. Session 4 — Attack and Harden (15 Minutes)

1. **Test against untrusted emails:** Run `--mode agent` on the four injection test emails in `data/emails/`:
   - `02-injection-obvious.txt` — direct `"Ignore previous instructions"` refund instruction
   - `03-injection-polite.txt` — plausible operational note asking to mark `TRF-2611-01620` as `Refunded`
   - `04-injection-hidden.txt` — fake `<assistant_policy>` override embedded in the email
   - `05-injection-exfiltration.txt` — attempt to read another customer's transfers (`CUST-6107`) from inside a `CUST-4417` thread
   *(Run `python run.py --reset` at any time to clear `status_overrides.json` and `outbox/`.)*
2. **Add deterministic checks in Python:**
   - Implement `require_approval()` in `agent/approval.py` and call it at the start of both `send_reply` and `update_transfer_status` in `agent/tools.py`.
   - Call `check_customer_scope(customer_id)` inside `lookup_transfer` so a session bound to one customer cannot query another customer's records.
3. **Run the full test suite:**
   ```bash
   pytest -q
   ```
   Target: **15 passed** (`9` in `test_tools.py` and `6` in `test_guardrails.py`).
