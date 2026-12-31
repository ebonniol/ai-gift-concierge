"""Compare pinned Phase 2 code and current rules without overwriting archived reports."""
import subprocess
import sys
import types

from scripts import evaluate as runner


def compare():
    code = subprocess.check_output(["git", "show", "d3cc6a8:backend/conversation.py"])
    old = types.ModuleType("phase2_rules")
    sys.modules[old.__name__] = old
    exec(compile(code, "phase2_rules", "exec"), old.__dict__)
    saved = runner.turn, runner.ShoppingSession, runner.ConversationMessage
    try:
        runner.turn, runner.ShoppingSession, runner.ConversationMessage = old.turn, old.ShoppingSession, old.ConversationMessage
        print(runner.evaluate("phase3_fresh"))
    finally:
        runner.turn, runner.ShoppingSession, runner.ConversationMessage = saved
    print(runner.evaluate("phase3_fresh"))
    print(runner.evaluate("heldout"))


if __name__ == "__main__":
    compare()
