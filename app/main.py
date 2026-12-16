
from app.crew import investigate_bug


def main():

    print("=" * 60)
    print("       AI BACKEND BUG INVESTIGATOR")
    print("=" * 60)

    print("\nEnter the bug details below.")

    bug_report = input("\nBug report: ").strip()

    if not bug_report:
        print("\nError: Bug report cannot be empty.")
        return

    print("\nStarting multi-agent investigation...")
    print("Researcher -> Debugger -> Reviewer")
    print("\nPlease wait. This may take a few minutes.\n")

    try:
        result = investigate_bug(bug_report)

        print("\n========== FINAL INVESTIGATION RESULT ==========")
        print(result)

    except Exception as error:
        print("\nInvestigation failed.")
        print(f"Error: {error}")


if __name__ == "__main__":
    main()
