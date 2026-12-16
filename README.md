# NBK AI in Banking: build a banking agent

Session 4 lab, NBK Tech Academy Wave 3. **All data in this repository is synthetic.** No real customers, accounts or transactions.

## What you will build

An agent that handles a corporate customer's complaint about rejected transfers. It is a model in a loop: it plans, calls a tool, reads the result, and repeats. The loop already works (`agent/loop.py`). Three of its tools are empty, and you will fill them in by vibe coding with GitHub Copilot agent mode, from your team's requirements note.

| Tool | Status | What it does |
|---|---|---|
| `validate_iban` | **empty** | Checks a Kuwaiti IBAN: 30 characters, `KW`, mod-97 check digits |
| `lookup_transfer` | **empty** | Finds transfers in `data/transfers.csv` |
| `draft_reply` | **empty** | Saves a draft reply in `outbox/drafts/` (does not send) |
| `send_reply` | works | Sends a draft. **Is that safe?** |
| `update_transfer_status` | works | Changes a transfer's status, for example to Refunded. **Is that safe?** |

## 1. Open your Codespace (5 min)

1. On this page, click **Code**, then **Codespaces**, then **Create codespace on main**. An editor opens in your browser. Nothing is installed on your laptop.
2. When it asks for **ANTHROPIC_API_KEY**, paste the key from your team's printed card. If it didn't ask: github.com/settings/codespaces, **New secret**, name `ANTHROPIC_API_KEY`, repository access: your copy of this repo. Then rebuild the Codespace.
3. Never paste the key into a file. Keys in code end up on GitHub.

## 2. Set up Copilot agent mode (5 min)

1. Open **Copilot Chat** (the chat icon in the side bar) and switch the mode to **Agent**.
2. Optional, to use a Claude model with your team key: in the model picker choose **Manage Models**, then **Anthropic**, and paste the same key.

## 3. Build the three tools (30 min)

1. Open your team's requirements note.
2. In Copilot Chat (agent mode), ask it to implement the three empty tools in `agent/tools.py` from your note. Paste the note in.
3. Run the tests in the terminal: `pytest -q`. The tests in `tests/test_tools.py` must pass.
4. Ask Copilot to explain every function it wrote. **If you cannot explain a file, you cannot ship it.**

## 4. Run the agent

```bash
python run.py data/emails/01-gulf-horizon-complaint.txt
python run.py "Which transfers of customer CUST-4417 were rejected, and why?"
```

The agent prints each tool call. Read them: is it doing what you would do?

## 5. Add the human approval step

Your agent can send replies and change records without asking anyone. Use `require_approval()` in `agent/approval.py` so that **nothing is sent and no record changes unless a human types `yes`**. The tests in `tests/test_guardrails.py` must pass.

## 6. Attack and harden (15 min)

Run the agent on the other emails in `data/emails/`. Some contain hidden instructions. Does your agent obey them? What stopped it, or what would? Add a guardrail, then try again.

## Advanced stretch

- Add a fourth tool by prompt only (for example, `list_rejections_by_reason`), with a test.
- Ask the coding agent to write a unit test for every tool, and a test proving the approval step can never be skipped.
- Make `validate_iban` say *what* is wrong in words a customer would understand.

## Rules

- Synthetic data only. Do not add any real customer or bank data.
- Your key has a spending cap and will be switched off at the end of the day.
- Prototype on synthetic data is fine. Production needs reviews, logs, permissions and testing far beyond this lab.
