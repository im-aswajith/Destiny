"""
Main entry point and interactive conversation loop for the offline Windows desktop agent.
"""
import sys
from pathlib import Path

# Ensure the package root is on sys.path when running as a script
_ROOT = Path(__file__).resolve().parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

import config
from ai.planner import call_ai, get_desktop_state
from automation.executor import execute_actions


def _handle_runtime_command(user: str) -> bool:
    low = user.strip().lower()

    if low in (":think", "/think"):
        print(f"Thinking is currently {'ON' if config.THINKING_ENABLED else 'OFF'}.")
        return True
    if low in (":think on", "/think on"):
        config.THINKING_ENABLED = True
        print("Thinking ON.")
        return True
    if low in (":think off", "/think off"):
        config.THINKING_ENABLED = False
        print("Thinking OFF.")
        return True
    if low in (":state", "/state"):
        print(get_desktop_state())
        return True
    if low in (":help", "/help"):
        print("""
Commands:
  :think on / off     toggle reasoning output
  :state              show current desktop state
  :help               this help
  exit / quit         stop agent
""")
        return True
    return False


def main():
    print("=" * 64)
    print(f"  Advanced Offline Desktop Agent  |  model: {config.MODEL}")
    print(f"  Thinking: {'ON' if config.THINKING_ENABLED else 'OFF'}   ( :think on / :think off )")
    print("  Type natural language.  exit / quit to stop.  :help for more.")
    print("=" * 64)

    while True:
        try:
            user = input("\nagent> ").strip()
            if not user:
                continue
            if user.lower() in ("exit", "quit", "q"):
                print("Bye.")
                break

            if _handle_runtime_command(user):
                continue

            print("... planning ...")
            plan = call_ai(user)

            if config.THINKING_ENABLED and plan.get("thought"):
                print("Thought:", plan["thought"])

            actions = plan.get("actions") or []
            if not actions:
                print("No actions returned.")
                continue

            print(f"Executing {len(actions)} action(s)...")
            execute_actions(actions)
            print("Done.")

        except KeyboardInterrupt:
            print("\nInterrupted.")
            break
        except Exception as e:
            print(f"[Error] {e}")


if __name__ == "__main__":
    main()
