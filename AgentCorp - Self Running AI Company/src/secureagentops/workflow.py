"""Runs all the agents in order. Start it with: uv run python -m secureagentops.workflow"""

from pathlib import Path

from secureagentops.agents.developer import build_app
from secureagentops.agents.idea_generator import generate_idea
from secureagentops.agents.researcher import research_idea
from secureagentops.agents.system_designer import design_system
from secureagentops.agents.tester import review_app

MAX_IDEAS = 3


def is_approved(research: str) -> bool:
    """Check the Researcher's verdict. Anything unclear counts as a rejection."""
    return research.strip(" *#\n").upper().startswith("VERDICT: APPROVE")


def find_idea() -> tuple[str, str] | None:
    """Generate ideas until the Researcher approves one. Returns (idea, research)."""
    for attempt in range(1, MAX_IDEAS + 1):
        print(f"\n[1/5] Generating idea {attempt} of {MAX_IDEAS}...")
        idea = generate_idea()
        print(f"\n{idea}")

        print("\n[2/5] Researching the idea...")
        research = research_idea(idea)
        print(f"\n{research}")

        if is_approved(research):
            return idea, research
        print("\nThe Researcher did not approve this idea.")
    return None


# TODO: Move to LangGraph when stronger models build complex apps. Those builds take longer,
# so saving progress and approving ideas later will matter more.
def ask_human() -> bool:
    """The human checkpoint: only a clear yes lets the build start."""
    while True:
        answer = input("\nBuild this idea? (yes/no): ").strip().lower()
        if answer in ("yes", "y"):
            return True
        if answer in ("no", "n"):
            return False
        print("Please type yes or no.")


def run_workflow() -> None:
    """Generate an idea and take it all the way to a tested app."""
    result = find_idea()
    if result is None:
        print("\nNo idea was approved. Stopping.")
        return
    idea, research = result

    if not ask_human():
        print("\nYou said no. Stopping before the design and build.")
        return

    print("\n[3/5] Designing the system...")
    design_file = design_system(f"{idea}\n\nResearch report:\n{research}")
    print(f"Design saved to {design_file}")
    design = Path(design_file).read_text(encoding="utf-8")

    print("\n[4/5] Building the app...")
    app_folder = build_app(design)
    print(f"App saved to {app_folder}")

    print("\n[5/5] Testing the app...")
    print(f"\n{review_app(design, app_folder)}")
    print(f"\nDone.\nDesign: {design_file}\nApp: {app_folder}")


if __name__ == "__main__":
    run_workflow()
