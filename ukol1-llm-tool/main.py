"""Úloha 1 – Python skript s LLM API a toolom.

LLM (Anthropic Claude) dostane otázku o GitHub repozitári. Rozhodne sa
zavolať tool `get_github_repo_stats`, ktorý zavolá GitHub REST API.
Výsledok sa vráti späť LLM, ktorý ho zinterpretuje a vyrobí
prehľadné zhrnutie pre používateľa.
"""

import json
import os
import sys

import anthropic
import requests
from dotenv import load_dotenv

load_dotenv()

MODEL = "claude-opus-4-7"

client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])


def get_github_repo_stats(owner: str, repo: str) -> dict:
    """Načíta základné štatistiky GitHub repozitára cez REST API."""
    headers = {"Accept": "application/vnd.github+json"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"

    response = requests.get(
        f"https://api.github.com/repos/{owner}/{repo}",
        headers=headers,
        timeout=10,
    )
    if response.status_code != 200:
        return {
            "error": f"GitHub API returned {response.status_code}",
            "message": response.json().get("message", "unknown error"),
        }

    data = response.json()
    return {
        "full_name": data.get("full_name"),
        "description": data.get("description"),
        "language": data.get("language"),
        "stars": data.get("stargazers_count"),
        "forks": data.get("forks_count"),
        "open_issues": data.get("open_issues_count"),
        "default_branch": data.get("default_branch"),
        "created_at": data.get("created_at"),
        "updated_at": data.get("updated_at"),
        "pushed_at": data.get("pushed_at"),
        "license": (data.get("license") or {}).get("spdx_id"),
        "topics": data.get("topics", []),
        "homepage": data.get("homepage"),
        "archived": data.get("archived"),
    }


TOOLS = [
    {
        "name": "get_github_repo_stats",
        "description": (
            "Načíta základné štatistiky verejného GitHub repozitára: popis, hlavný jazyk, "
            "počet hviezdičiek, forks, open issues, licenciu, témy a dátumy aktivity."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "owner": {
                    "type": "string",
                    "description": "GitHub používateľ alebo organizácia, napr. 'lukaskellerstein'.",
                },
                "repo": {
                    "type": "string",
                    "description": "Názov repozitára, napr. 'my-ecommerce'.",
                },
            },
            "required": ["owner", "repo"],
        },
    }
]


def run(user_question: str) -> str:
    """Spustí konverzáciu LLM s podporou tool-use."""
    messages = [{"role": "user", "content": user_question}]

    response = client.messages.create(
        model=MODEL,
        max_tokens=1024,
        system=(
            "Si pomocný asistent, ktorý odpovedá na otázky o GitHub repozitároch. "
            "Ak potrebuješ aktuálne dáta, použi dostupný nástroj. "
            "Odpovedaj po slovensky, stručne a prehľadne."
        ),
        tools=TOOLS,
        messages=messages,
    )

    while response.stop_reason == "tool_use":
        tool_use = next(b for b in response.content if b.type == "tool_use")
        print(f"[tool-use] {tool_use.name}({tool_use.input})")

        if tool_use.name == "get_github_repo_stats":
            result = get_github_repo_stats(**tool_use.input)
        else:
            result = {"error": f"unknown tool: {tool_use.name}"}

        print(f"[tool-result] {json.dumps(result, ensure_ascii=False)[:200]}...")

        messages.append({"role": "assistant", "content": response.content})
        messages.append(
            {
                "role": "user",
                "content": [
                    {
                        "type": "tool_result",
                        "tool_use_id": tool_use.id,
                        "content": json.dumps(result),
                    }
                ],
            }
        )

        response = client.messages.create(
            model=MODEL,
            max_tokens=1024,
            system="Si pomocný asistent. Odpovedaj po slovensky, stručne a prehľadne.",
            tools=TOOLS,
            messages=messages,
        )

    final_text = "".join(b.text for b in response.content if b.type == "text")
    return final_text


def main() -> None:
    if len(sys.argv) < 2:
        question = "Aký je stav repozitára lukaskellerstein/my-ecommerce?"
        print(f"[info] Nezadaná otázka, použijem default: {question!r}\n")
    else:
        question = " ".join(sys.argv[1:])

    answer = run(question)
    print("\n--- Odpoveď ---")
    print(answer)


if __name__ == "__main__":
    main()
