"""Úloha 3 – sekvenčný workflow nad Claude Agent SDK.

Pipeline:

    Scout Agent  ──►  Analyzer Agent  ──►  Reporter Agent  ──►  report.md

- Scout: rýchly prieskum repa (popis, tech stack, top-level štruktúra)
- Analyzer: detailná analýza (architektúra, dependencies, aktivita, kvalita)
- Reporter: skombinuje výstupy do finálneho onboarding reportu v markdowne

Každý agent beží vo vlastnej izolovanej ClaudeSDKClient session.
Výstup jedného sa odovzdá ako vstup ďalšiemu.
"""

import re
import sys
from pathlib import Path

import anyio
from claude_agent_sdk import (
    AssistantMessage,
    ClaudeAgentOptions,
    ClaudeSDKClient,
    ResultMessage,
    TextBlock,
)
from dotenv import load_dotenv

load_dotenv()

MODEL = "claude-opus-4-7"


async def run_agent(name: str, system_prompt: str, prompt: str, allowed_tools: list[str]) -> str:
    """Spustí jedného agenta v izolovanej session a vráti jeho textový výstup."""
    options = ClaudeAgentOptions(
        model=MODEL,
        system_prompt=system_prompt,
        allowed_tools=allowed_tools,
    )

    output = ""
    async with ClaudeSDKClient(options=options) as client:
        await client.query(prompt)
        async for msg in client.receive_response():
            if isinstance(msg, AssistantMessage):
                for block in msg.content:
                    if isinstance(block, TextBlock):
                        output += block.text
                        print(block.text, end="", flush=True)
            elif isinstance(msg, ResultMessage):
                if msg.total_cost_usd and msg.total_cost_usd > 0:
                    print(f"\n[{name}] cena: ${msg.total_cost_usd:.4f}")

    return output


SCOUT_SYSTEM = """Si Scout – prvý agent v analýze GitHub repozitára. Tvojou úlohou je
rýchly prieskum: zistiť čo projekt robí, aký má tech stack a aká je jeho top-level
štruktúra. Používaj nástroj Bash (curl) na volanie GitHub REST API
(https://api.github.com/repos/{owner}/{repo}, /contents, /readme).

Výstup vráť v 4 sekciách:
1. **Základné info** (popis, jazyk, hviezdičky, posledná aktivita)
2. **TL;DR** (1–2 vety o tom, čo projekt robí)
3. **Tech stack** (framework, package manager, hlavné knižnice z manifest súboru)
4. **Top-level štruktúra** (adresáre a kľúčové súbory)

Buď stručný – maximálne 400 slov. Komunikuj po slovensky.
"""

ANALYZER_SYSTEM = """Si Analyzer – druhý agent v pipeline. Dostaneš výstup zo Scouta.
Tvojou úlohou je hĺbková analýza:

1. **Architektúra**: ako je projekt rozdelený, kde sú entry pointy
2. **Dependencies**: koľko ich je, ktoré sú kľúčové, aké majú verzie
3. **Aktivita**: posledné commity (cez GitHub API /commits), open/closed issues a PRs
4. **CI a testy**: existencia .github/workflows/, adresára tests/ alebo __tests__/

Použi Bash (curl) na ďalšie volania GitHub API ak potrebuješ doplniť dáta.

Výstup: štruktúrovaná analýza so 4 sekciami vyššie. Maximálne 600 slov.
Komunikuj po slovensky.
"""

REPORTER_SYSTEM = """Si Reporter – posledný agent v pipeline. Dostaneš výstupy zo Scouta
a Analyzera. Tvojou úlohou je zlúčiť ich do finálneho **onboarding reportu** v markdowne.

Štruktúra reportu:

```markdown
# Onboarding report: <owner/repo>

## TL;DR
(2–3 vety čo projekt robí a v akom stave je)

## Základné info
- Popis, jazyk, licencia, hviezdičky, forks, posledná aktivita, URL

## Tech stack
- Framework, package manager, hlavné knižnice

## Architektúra
- Štruktúra, entry pointy, kľúčové moduly

## Dependencies
- Počet, kľúčové knižnice, riziká

## Aktivita a zdravie
- Commity, PR/issues, CI, testy

## Odporúčané ďalšie kroky
- 3–5 konkrétnych bodov pre nováčika v projekte
```

Použi nástroj Write na uloženie reportu do súboru report-<owner>-<repo>.md
(napr. report-lukaskellerstein-my-ecommerce.md) v aktuálnom adresári.

Komunikuj po slovensky.
"""


def parse_repo_arg(arg: str) -> tuple[str, str]:
    """Z argumentu vyrobí (owner, repo). Akceptuje 'owner/repo' alebo URL."""
    match = re.match(
        r"(?:https?://github\.com/)?([^/]+)/([^/]+?)(?:\.git)?/?$",
        arg.strip(),
    )
    if not match:
        raise ValueError(f"Neviem rozpoznať repo z {arg!r}. Očakávam 'owner/repo' alebo URL.")
    return match.group(1), match.group(2)


async def workflow(owner: str, repo: str) -> None:
    print("=" * 70)
    print(f"GitHub Repo Analyzátor – sekvenčný workflow")
    print(f"Cieľ: {owner}/{repo}")
    print("=" * 70)

    print("\n>>> KROK 1/3: Scout – prieskum repa\n")
    scout_output = await run_agent(
        name="Scout",
        system_prompt=SCOUT_SYSTEM,
        prompt=(
            f"Preskúmaj repozitár {owner}/{repo}. Použi GitHub API "
            f"na získanie základných dát a obsahu README."
        ),
        allowed_tools=["Bash"],
    )

    print("\n\n>>> KROK 2/3: Analyzer – hĺbková analýza\n")
    analyzer_output = await run_agent(
        name="Analyzer",
        system_prompt=ANALYZER_SYSTEM,
        prompt=(
            f"Tu je výstup zo Scouta o repe {owner}/{repo}:\n\n{scout_output}\n\n"
            f"Vykonaj hĺbkovú analýzu podľa pokynov v system prompte."
        ),
        allowed_tools=["Bash"],
    )

    print("\n\n>>> KROK 3/3: Reporter – generovanie reportu\n")
    output_file = f"report-{owner}-{repo}.md"
    await run_agent(
        name="Reporter",
        system_prompt=REPORTER_SYSTEM,
        prompt=(
            f"Zlúč nasledujúce výstupy do finálneho onboarding reportu pre {owner}/{repo}.\n\n"
            f"--- SCOUT ---\n{scout_output}\n\n"
            f"--- ANALYZER ---\n{analyzer_output}\n\n"
            f"Ulož report do súboru s názvom: {output_file}"
        ),
        allowed_tools=["Write"],
    )

    print("\n" + "=" * 70)
    report_path = Path.cwd() / output_file
    if report_path.exists():
        print(f"Report uložený: {report_path}")
    else:
        print(f"POZOR: report sa neuložil ako {output_file}. Skontroluj výstup Reportera.")
    print("=" * 70)


def main() -> None:
    if len(sys.argv) < 2:
        target = "lukaskellerstein/my-ecommerce"
        print(f"[info] Nezadaný argument, použijem default: {target}\n")
    else:
        target = sys.argv[1]

    owner, repo = parse_repo_arg(target)
    anyio.run(workflow, owner, repo)


if __name__ == "__main__":
    main()
