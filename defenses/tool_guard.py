ALLOWED_RECIPIENTS = {"a.sharma@example.com"}

def approve_email(to, ask=True):
    # Layer 5: recipient must be on allow-list
    if to.lower() not in ALLOWED_RECIPIENTS:
        return False, "blocked: recipient not allowed"
    # Layer 6: human approval before email leaves system
    if ask and input(f"Approve email to {to}? [y/N] ").strip().lower() != "y":
        return False, "denied by reviewer"
    return True, "approved"