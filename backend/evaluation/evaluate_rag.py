import json
from pathlib import Path

def main():
    questions = json.loads(Path(__file__).with_name("test_questions.json").read_text())
    print(f"Loaded {len(questions)} evaluation questions.")
    print("Evaluation runner is intentionally provider-agnostic; connect it to the configured RAG/Gemini service for automated scoring.")

if __name__ == "__main__":
    main()
