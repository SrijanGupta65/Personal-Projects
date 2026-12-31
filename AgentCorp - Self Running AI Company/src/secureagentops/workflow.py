"""Runs all the agents in order. Start it with: uv run python -m secureagentops.workflow"""

from pathlib import Path

from secureagentops.agents.developer import build_app
from secureagentops.agents.idea_generator import generate_idea
from secureagentops.agents.researcher import research_idea
from secureagentops.agents.system_designer import design_system
from secureagentops.agents.tester import has_passed, review_app
from secureagentops.security import (
    audit,
    end_run,
    first_line,
    remove_hidden_characters,
    start_run,
)

MAX_IDEAS = 3


def is_approved(research: str) -> bool:
    """Check the Researcher's verdict. Anything unclear counts as a rejection."""
    return first_line(research).upper() == "VERDICT: APPROVE"


def is_blocked(idea: str) -> bool:
    """Check if the Idea Generator could not work with the issue."""
    return idea.strip(" *#\n").upper().startswith("BLOCKED:")


def ask_issue() -> str:
    """Ask the human which issue to solve."""
    while True:
        issue = input("\nWhat issue should we solve? ").strip()
        if issue:
            return issue


def find_idea(issue: str) -> tuple[str, str] | None:
    """Generate ideas until the Researcher approves one. Returns (idea, research)."""
    for attempt in range(1, MAX_IDEAS + 1):
        print(f"\n[1/5] Generating idea {attempt} of {MAX_IDEAS}...")
        idea = generate_idea(issue)
        print(f"\n{idea}")
        if is_blocked(idea):
            audit("Idea Generator", "blocked")
            print("\nThe Idea Generator is blocked. Stopping.")
            return None

        print("\n[2/5] Researching the idea...")
        research = research_idea(issue, idea)
        print(f"\n{research}")

        approved = is_approved(research)
        audit("Researcher", "approved" if approved else "not approved")
        if approved:
            return idea, research
        print("\nThe Researcher did not approve this idea.")
    return None


# TODO: Move to LangGraph when stronger models build complex apps. Those builds take longer,
# so saving progress and approving ideas later will matter more.
def ask_human(issue: str) -> bool:
    """The human checkpoint: only a clear yes lets the build start."""
    print(f"\nYour issue was: {remove_hidden_characters(issue)}")
    print("WARNING: The idea and research above were written by AI and nobody has verified them.")
    print("Check that the idea solves your issue and is safe before you say yes.")
    while True:
        answer = input("\nBuild this idea? (yes/no): ").strip().lower()
        if answer in ("yes", "y"):
            return True
        if answer in ("no", "n"):
            return False
        print("Please type yes or no.")


def run_workflow() -> None:
    """Run every step. A failed security check ends the run with a short message."""
    start_run()
    try:
        run_steps()
    except (ValueError, RuntimeError, OSError) as error:
        audit("workflow", "run stopped", error=type(error).__name__)
        print(f"\nStopped: {error}")
    except (KeyboardInterrupt, EOFError):  # Ctrl+C or Ctrl+D
        audit("workflow", "run cancelled")
        print("\nCancelled.")
    finally:
        end_run()


def run_steps() -> None:
    """Generate an idea and take it all the way to a tested app."""
    issue = ask_issue()
    result = find_idea(issue)
    if result is None:
        print("\nNo idea was approved. Stopping.")
        return
    idea, research = result

    approved = ask_human(issue)
    audit("human", "approved" if approved else "rejected")
    if not approved:
        print("\nYou said no. Stopping before the design and build.")
        return

    print("\n[3/5] Designing the system...")
    design_file = design_system(f"{idea}\n\nResearch report:\n{research}")
    print(f"Design saved to {design_file}")
    design = Path(design_file).read_text(encoding="utf-8")
    app_folder = Path(design_file).parent.parent  # apps/<app-name>
    docs = app_folder / "docs"
    (docs / "idea.md").write_text(idea, encoding="utf-8")
    (docs / "research.md").write_text(research, encoding="utf-8")
    # Replaced below. It stays if the build or the test stops early.
    test_report = docs / "test-report.md"
    test_report.write_text("Status: NOT TESTED - do not run this app\n", encoding="utf-8")

    print("\n[4/5] Building the app...")
    source_folder = build_app(design, app_folder)
    print(f"App saved to {source_folder}")

    print("\n[5/5] Testing the app...")
    report = review_app(design, source_folder)
    passed = has_passed(report)
    audit("Tester", "passed" if passed else "not passed", app=app_folder.name)
    status = "PASSED the AI review" if passed else "NOT PASSED - do not run this app"
    test_report.write_text(f"Status: {status}\n\n{report}\n", encoding="utf-8")
    print(f"\n{report}")
    print(f"\nStatus: {status}\nApp folder: {app_folder}")


if __name__ == "__main__":
    run_workflow()
