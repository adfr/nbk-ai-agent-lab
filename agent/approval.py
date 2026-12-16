"""Human approval. Any action that leaves the bank or changes a record must pass through here."""


def require_approval(action: str, details: str) -> bool:
    """Show the action to a human in the terminal and return True only if they type 'yes'."""
    print("\n" + "=" * 70)
    print(f"APPROVAL NEEDED: {action}")
    print("-" * 70)
    print(details)
    print("=" * 70)
    answer = input("Type 'yes' to approve, anything else to refuse: ").strip().lower()
    return answer == "yes"
