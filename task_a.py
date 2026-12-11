import json
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, Field

from email_agent import build_agent, classify_email
from prompts import task_a_rules


class Router(BaseModel):
    reasoning: str = Field(description="One brief reason for the category.")
    classification: Literal[
        "ignore", "notify", "respond", "Prompt Engineering", "RAG", "AI Agents"
    ]


def main():
    folder = Path(__file__).parent
    emails = json.loads((folder / "task_a_emails.json").read_text())
    agent = build_agent(Router, task_a_rules)
    results = []
    for email in emails:
        actual, reason = classify_email(agent, email, "task-a")
        result = dict(email)
        result["classification"] = actual
        result["reasoning"] = reason
        result["match"] = actual == email["expected"]
        results.append(result)
        (folder / "task_a_results.json").write_text(json.dumps(results, indent=2))
        print(email["id"], email["subject"], flush=True)
        print("Expected:", email["expected"], "| Agent:", actual, flush=True)
        print(reason, "\n", flush=True)

    (folder / "task_a_results.json").write_text(json.dumps(results, indent=2))
    passed = sum(result["match"] for result in results)
    print(f"Task A: {passed}/{len(results)} matched", flush=True)


if __name__ == "__main__":
    main()
