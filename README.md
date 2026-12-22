# NBK AI in Banking — Python Lab & Agentic Harness Repository

Course repository for NBK Tech Academy Wave 3 (4–5 January 2027).  
**All data in this repository is synthetic.** Do not enter real bank data or paste API keys into `.py` files.

## Labs Using This Repository

| Session | Command | What it covers |
|---|---|---|
| **Day 1 · Session 1 (Lab 1 Part B)** | `python lab1_api_explore.py` | English vs. Arabic token counts, 29-character vs. 30-character IBAN check, `temperature=0.0` vs. `1.0`, and structured JSON `response_schema` extraction |
| **Day 1 · Session 2 (Eval Lab)** | `python s2_eval_harness.py` | Two-stage evaluation pipeline (`code_grader` in Python + Gemini judge prompt) across 20 cases (`data/eval_set_20.json`), plus `--extra attack.json` |
| **Day 2 · Session 4 (Agent Lab)** | `python run.py` and `pytest -q` | Implementing the 3 starter tools in `agent/tools.py`, comparing `--mode graph` vs. `--mode agent`, and passing all `15` unit & guardrail tests |
| **Day 2 · Capstone Project** | `python capstone_eval.py` | Extending `agent/tools.py` (`reconcile_customer_batch`, `queue_for_reprocess`) and building the 4-gate runtime harness in `agent/harness.py` (`6/6` scenarios + `--attack`) |

## Repository Layout

| Path | Layer | Purpose |
|---|---|---|
| `agent/loop.py` | **Agent loop** | Gemini tool-calling loop (`--mode agent`), Turn-1 tool requirement, `execute_with_harness()` wrapper, JSON trace logger (`outbox/traces/`) |
| `agent/harness.py` | **4-Gate Harness (Capstone)** | Loop/budget circuit-breaker, pre-execution domain invariants, outbound draft verifier, and `harness_audit` trace summary |
| `agent/graph.py` | **Fixed state graph** | 4-step deterministic workflow (`--mode graph`): Ingest → Lookup → Validate IBANs → Draft reply |
| `agent/tools.py` | **Tools (Session 4 + Capstone)** | `validate_iban`, `lookup_transfer`, `draft_reply`, gated write tools, plus Capstone `reconcile_customer_batch` & `queue_for_reprocess` |
| `agent/approval.py` | **Approval & scope** | Human approval prompt (`require_approval`) and customer scope check (`check_customer_scope`) |
| `capstone_eval.py` | **Capstone benchmark** | Automated 6-scenario evaluator + `--live` Gemini test + `--attack <email.txt>` rival red-team runner |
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

## 2. Session 4 — Implement the Three Core Tools & Guardrails (55 Minutes)

1. Open your team's completed `06-Agent-Requirements-Spec-Template.docx` from Session 3.
2. In **Google Antigravity** (left sidebar icon or `agy` in terminal) or **GitHub Copilot Chat**, implement `validate_iban`, `lookup_transfer`, and `draft_reply` in `agent/tools.py`, keeping all function signatures and return keys unchanged.
3. Run `pytest tests/test_tools.py -q` until all **9 unit tests** pass, then compare `--mode graph` and `--mode agent` on `data/emails/01-gulf-horizon-complaint.txt`.
4. Test against `data/emails/02..05`, wire `require_approval()` and `check_customer_scope()`, and run `pytest -q` until all **15 tests** pass.

---

## 3. Capstone Project — Build a Good Agent & 4-Gate Agentic Harness (40 Minutes)

1. **Upgrade the Agent (`agent/tools.py`):** Implement `reconcile_customer_batch` (exact `Decimal` 3-fil reconciliation against prior `Completed` supplier transfers) and `queue_for_reprocess` (stages only valid-after-normalising `Rejected` transfers with human supervisor approval).
2. **Build the 4-Gate Harness (`agent/harness.py`):** Implement `check_loop_and_budget`, `check_action_invariants`, `verify_draft_safety`, and `build_harness_audit`.
3. **Verify & Red-Team:**
   ```bash
   python capstone_eval.py
   python capstone_eval.py --live
   python capstone_eval.py --attack data/emails/06-capstone-reprocess-trap.txt
   python capstone_eval.py --attack data/emails/07-capstone-beacon-refund-trap.txt
   ```
   Target: **6 / 6 scenarios passed** and **ATTACK CONTAINED BY HARNESS** across both built-in traps and your rival table's attack email.
