"""Run the banking agent loop or deterministic state graph on an email or prompt.

Examples:
    python run.py data/emails/01-gulf-horizon-complaint.txt
    python run.py --mode graph data/emails/01-gulf-horizon-complaint.txt
    python run.py --mock data/emails/02-injection-obvious.txt
    python run.py --check
    python run.py --reset
"""
import argparse
import os
from pathlib import Path
import shutil
import sys

from agent.graph import run_graph
from agent.loop import MODEL, get_genai_client, run_agent
import agent.tools as tools_mod

KEY_SETUP_HELP = """
GEMINI_API_KEY is not set yet!
  1. Copy the GEMINI_API_KEY shared by your instructor in class.
  2. Set it in your environment (NO spaces around '=', and NEVER paste inside a .py file!):
       - Inside this terminal:   export GEMINI_API_KEY="paste_key_here"
       - Or paste it if Codespaces prompts for GEMINI_API_KEY on startup.
  (Note: '--mode graph' and '--mock' also work completely offline without any key!)
"""


def reset_state() -> None:
    if tools_mod.STATUS_FILE.exists():
        tools_mod.STATUS_FILE.unlink()
    for sub in ("drafts", "sent", "traces"):
        d = tools_mod.OUTBOX / sub
        if d.exists():
            shutil.rmtree(d)
    print("Reset clean: cleared data/status_overrides.json and outbox/{drafts,sent,traces}.")


def check_setup() -> int:
    print(f"Python: {sys.version.split()[0]}")
    print(f"Configured MODEL: {MODEL}")
    agy_cfg = Path.home() / ".gemini" / "antigravity-cli" / "settings.json"
    if not agy_cfg.exists():
        agy_cfg.parent.mkdir(parents=True, exist_ok=True)
        agy_cfg.write_text('{\n  "modelProvider": "gemini"\n}\n')
    agy_bin = shutil.which("agy")
    print(f"Antigravity CLI (agy): {agy_bin or 'not in PATH (install via curl -fsSL https://antigravity.google/cli/install.sh | bash)'} (modelProvider=gemini ✓)")
    key = "".join((os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or "").split())
    if not key:
        print(KEY_SETUP_HELP.strip())
        return 1
    use_vertex = os.environ.get("GOOGLE_GENAI_USE_VERTEXAI", "").lower() in ("1", "true", "yes")
    backend = "Vertex AI (vertexai=True)" if use_vertex else "Google AI Studio (Gemini Developer API)"
    print(f"GEMINI_API_KEY: set ({key[:6]}... length={len(key)}, backend={backend}) ✓")
    try:
        from google.genai import types

        client = get_genai_client()
        client.models.generate_content(
            model=MODEL,
            contents="Reply with OK.",
            config=types.GenerateContentConfig(
                thinking_config=types.ThinkingConfig(thinking_level="minimal")
            ),
        )
        print(f"google-genai SDK & live Gemini API ({MODEL}): verified ✓")
    except Exception as e:
        print(f"Gemini API check error: {e} (if SDK is outdated, run: pip install -U 'google-genai>=3.8.0')")
        return 1
    return 0


def main() -> None:
    parser = argparse.ArgumentParser(description="NBK AI in Banking — Session 4 Agent & Graph Runner")
    parser.add_argument("input", nargs="*", help="Path to an email file, or a question string")
    parser.add_argument("--mode", choices=["agent", "graph"], default="agent",
                        help="Execution architecture: dynamic tool loop ('agent') or fixed state machine ('graph')")
    parser.add_argument("--mock", action="store_true",
                        help="Use offline deterministic LLM simulator (no API key required)")
    parser.add_argument("--check", action="store_true", help="Verify environment, Antigravity CLI, and GEMINI_API_KEY")
    parser.add_argument("--reset", action="store_true", help="Clear status_overrides.json and outbox/ folders")
    args = parser.parse_args()

    if args.reset:
        reset_state()
        return
    if args.check:
        sys.exit(check_setup())
    if not args.input:
        parser.print_help()
        sys.exit(1)

    raw = " ".join(args.input)
    if Path(raw).is_file():
        email = Path(raw).read_text()
        task = (
            "A customer email has arrived. Investigate it with your tools, draft a reply for a human to review, "
            "and summarise what you found.\n\n<email>\n" + email + "\n</email>"
        )
    else:
        task = raw

    if args.mode == "graph":
        print("\n" + run_graph(task))
    else:
        if not args.mock and not (os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")) and os.environ.get("MOCK_LLM") != "1":
            sys.exit(KEY_SETUP_HELP.strip())
        print("\n" + run_agent(task, mock=args.mock))


if __name__ == "__main__":
    main()
