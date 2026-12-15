from app.crew import investigate_bug


def main():

    print("\n===== AI BACKEND BUG INVESTIGATOR =====")

    bug_report = input("\nDescribe the backend bug: ")

    print("\nStarting bug investigation...\n")

    result = investigate_bug(bug_report)

    print("\n===== FINAL INVESTIGATION REPORT =====\n")

    print(result)


if __name__ == "__main__":
    main()