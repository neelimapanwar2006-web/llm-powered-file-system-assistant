"""Command-line entry point."""
from pathlib import Path
from dotenv import load_dotenv
from llm_file_assistant import LLMFileAssistant


def main() -> None:
    load_dotenv(Path(__file__).resolve().parent / ".env")
    try:
        assistant = LLMFileAssistant()
    except ValueError as exc:
        print(f"Configuration error: {exc}")
        print("You can still run the file-tool tests with: pytest -q")
        return
    print("LLM File Assistant (type 'exit' to quit)")
    while True:
        try:
            query = input("\nYou: ").strip()
            if query.lower() in {"exit", "quit"}:
                print("Goodbye!")
                break
            print("\nAssistant:", assistant.ask(query))
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as exc:
            print(f"\nAn error occurred: {exc}")

if __name__ == "__main__":
    main()
