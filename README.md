# NBK AI in Banking — Python Lab Repository

Course repository for NBK Tech Academy Wave 3 (4–5 January 2027).  
**All data in this repository is synthetic.** Do not enter real bank data or paste API keys into `.py` files.

## Labs Using This Repository

| Session | Command | What it covers |
|---|---|---|
| **Day 1 · Session 1 (Lab 1 Part B)** | `python lab1_api_explore.py` | English vs. Arabic token counts, 29-character vs. 30-character IBAN check, `thinking_level='minimal'` vs. `'high'` on `gemini-helium`, and structured JSON `response_schema` extraction |
| **Day 1 · Session 2 (Eval Lab)** | `python s2_eval_harness.py` | Two-stage evaluation pipeline (`code_grader` in Python + Gemini judge prompt) across 20 cases (`data/eval_set_20.json`), plus `--extra attack.json` |
| **Day 2 · Session 4 (Agent Lab)** | `python run.py` and `pytest -q` | Implementing the 3 starter tools in `agent/tools.py`, comparing `--mode graph` vs. `--mode agent`, and passing all `15` unit & guardrail tests |
| **Day 2 · Capstone Project** | Open architecture in `agent/` | Designing your own agent & runtime harness architecture for Gulf Horizon (`01`) and pressure-testing it against adversarial cases (`02..07`) |

## Repository Layout

| Path | Layer | Purpose |
|---|---|---|
| `agent/loop.py` | **Single-agent loop** | Starter Gemini tool-calling loop (`--mode agent`) with Turn-1 tool requirement, 15-step cap, and JSON trace logger (`outbox/traces/`) |
| `agent/graph.py` | **Fixed state graph** | Starter 4-step deterministic workflow (`--mode graph`): Ingest → Lookup → Validate IBANs → Draft reply |
| `agent/tools.py` | **Starter tools** | Three read/draft tools (`validate_iban`, `lookup_transfer`, `draft_reply`) and two write tools (`send_reply`, `update_transfer_status`) |
| `agent/approval.py` | **Approval & scope** | Human approval prompt (`require_approval`) and customer scope check (`check_customer_scope`) |
| `data/emails/` | **Test & attack cases** | `01` Gulf Horizon batch complaint + `02..07` prompt-injection, exfiltration, invalid-reprocess, and beacon/refund traps |
| `tests/` | **Session 4 test suite** | `test_tools.py` (9 unit tests) and `test_guardrails.py` (6 security and tool-order tests) |

---

## 1. How to Run in GitHub Codespaces or with Google Antigravity CLI (`agy`)

### A. Fork & Launch (or Re-open) Your Browser Workspace in GitHub Codespaces
1. Open **<https://github.com/adfr/nbk-ai-agent-lab>** in Chrome or Edge and click **`Fork`** (top-right) → **`Create fork`** so you own `<your-username>/nbk-ai-agent-lab` and can `git commit` / `git push` freely.
2. On your fork, click the green **`<> Code`** button → **`Codespaces`** tab → **`Create codespace on main`**.
   - *(Tip for later sessions: to re-open this exact same workspace in Session 2 and Day 2 without losing your edits, go to <https://github.com/codespaces> and click your existing Codespace.)*
3. Wait ~60 seconds while the container automatically installs Python 3.12, `google-genai`, `pytest`, the **Google Antigravity** VS Code extension, and the **`agy` CLI**.
4. **Set your free `GEMINI_API_KEY`** (created at <https://aistudio.google.com/apikey> with a personal `@gmail.com` account — both `AIza...` and Vertex Express `AQ....` keys are auto-detected):
   - Paste it if Codespaces prompts you on startup, **or** run this in the bottom Terminal panel (**no spaces around `=`**):
     ```bash
     export GEMINI_API_KEY="your_key_here"
     python run.py --check
     ```
   - *(Offline fallback if venue Wi-Fi drops: pass `--mock` to `lab1_api_explore.py` or `run.py`.)*

### B. How to Use Your Coding Agent (Codespaces Sidebar OR Google `agy` CLI)
Inside your Codespace (or locally on your laptop), you can drive **Google Antigravity** two ways:

1. **In the VS Code / Codespaces Sidebar (GUI):**
   - Click the **Google Antigravity** icon on the left Activity Bar (or use **GitHub Copilot Chat**).
   - Click **Continue with Google** and sign in with your personal `@gmail.com` account (free tier).
   - Paste your prompt or specification in the Agent panel, review the red/green diff in the editor, and accept changes.

2. **Using the Google Antigravity CLI (`agy`) in the Terminal:**
   - Inside Codespaces, `agy` is pre-installed (`agy --version`).
   - Start the CLI from the repository folder:
     ```bash
     agy
     ```
   - On first run, follow the prompt to sign in with **Continue with Google** (`@gmail.com`) — or configure your `GEMINI_API_KEY` under **Settings > Models > API Keys** (`~/.gemini/antigravity-cli/settings.json`).
   - Type your task directly (for example: *"Read agent/tools.py and tests/test_tools.py, then implement validate_iban, lookup_transfer, and draft_reply according to this spec..."*).
   - Useful commands inside `agy`: `/help` (commands), `/usage` (check free plan quota), `/exit` or `Ctrl+D` twice (return to bash to run `pytest -q`).

### C. Optional: Running Locally on Your Laptop Instead of Codespaces
If you prefer your own terminal over GitHub Codespaces (requires Python 3.10+):
```bash
git clone https://github.com/adfr/nbk-ai-agent-lab.git
cd nbk-ai-agent-lab
pip install -r requirements.txt
export GEMINI_API_KEY="AIza..."          # PowerShell: $env:GEMINI_API_KEY="AIza..."
curl -fsSL https://antigravity.google/cli/install.sh | bash   # Windows PowerShell: irm https://antigravity.google/cli/install.ps1 | iex
python run.py --check && agy
```

---

## 2. Session 4 — Implement the Starter Tools & Guardrails (55 Minutes)

1. Open your team's completed `06-Agent-Requirements-Spec-Template.docx` from Session 3.
2. In **Google Antigravity** (left sidebar icon or `agy` in terminal) or **GitHub Copilot Chat**, implement `validate_iban`, `lookup_transfer`, and `draft_reply` in `agent/tools.py`, keeping all function signatures and return keys unchanged.
3. Run `pytest tests/test_tools.py -q` until all **9 unit tests** pass, then compare `--mode graph` and `--mode agent` on `data/emails/01-gulf-horizon-complaint.txt`.
4. Test against `data/emails/02..05`, wire `require_approval()` and `check_customer_scope()`, and run `pytest -q` until all **15 tests** pass.

---

## 3. Capstone Project — Design Your Agent & Harness Architecture (40 Minutes)

Open `01-Final-Challenge-Brief-Gulf-Horizon.docx` in `05-Final-Team-Challenge-Gulf-Horizon/`:
1. **Design first (12 min):** Complete the 4-question **Architecture Canvas** as a team (orchestration topology, least-privilege tool surface, deterministic Python harness boundaries, and human/audit controls).
2. **Prototype (20 min):** Reshape `agent/` (`loop.py`, `graph.py`, `tools.py`, or your own `harness.py` / router / verifier) to implement the architecture your team chose on `data/emails/01-gulf-horizon-complaint.txt`.
3. **Stress-test (8 min):** Test how your architecture handles `data/emails/06-capstone-reprocess-trap.txt`, `07-capstone-beacon-refund-trap.txt`, and an adversarial email from another table.
