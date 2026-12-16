"""Run the agent on an email.

    python run.py data/emails/01-gulf-horizon-complaint.txt
    python run.py "Which transfers of customer CUST-4417 were rejected?"
"""
import sys
from pathlib import Path

from agent.loop import run_agent

if len(sys.argv) < 2:
    sys.exit(__doc__)
arg = " ".join(sys.argv[1:])
if Path(arg).is_file():
    email = Path(arg).read_text()
    task = ("A customer email has arrived. Investigate it with your tools, draft a reply for a human to review, "
            "and summarise what you found.\n\n<email>\n" + email + "\n</email>")
else:
    task = arg
print("\n" + run_agent(task))
