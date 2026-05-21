# Vibe Coding – Domáce úlohy

Tri domáce úlohy z kurzu **Vibe Coding**. Všetky tri sa točia okolo jednej praktickej domény – **analýzy verejného GitHub repozitára** – a postupne stupňujú komplexitu od jednoduchého volania LLM API až po orchestráciu viacerých agentov cez SDK.

## Prehľad úloh

```mermaid
graph LR
    U1["Úloha 1<br/>LLM + 1 tool<br/>(Anthropic API)"]
    U2["Úloha 2<br/>Claude Code setup<br/>MCP + Skill + Subagent + Hook"]
    U3["Úloha 3<br/>Claude Agent SDK<br/>sekvenčný workflow"]
    U1 --> U2 --> U3
```

| Úloha | Adresár | Technika |
|-------|---------|----------|
| 1 | [`ukol1-llm-tool/`](./ukol1-llm-tool/) | Python skript: Anthropic API zavolá tool `get_github_repo_stats`, dostane späť dáta a vyrobí zhrnutie repa. |
| 2 | [`ukol2-claude-code-setup/`](./ukol2-claude-code-setup/) | Konfigurácia Claude Code: GitHub MCP server, skill `repo-analysis`, subagenti `dependency-auditor` + `code-explorer`, `PreToolUse` hook. |
| 3 | [`ukol3-agent-sdk/`](./ukol3-agent-sdk/) | Claude Agent SDK – sekvenčný workflow s 3 agentmi (Scout → Analyzer → Reporter), výstup je markdown report. |

## Spoločná téma – GitHub Repo Analyzátor

Vývojár dostane neznámy GitHub repozitár (napr. nový projekt v tíme). Namiesto pol dňa ručného študovania ho nechá analyzovať týmto nástrojom a dostane prehľadný **onboarding report**: čo repo robí, aký má tech stack, ako je štruktúrované, aký je stav dependencies, aktivity a kvality.

Pre testovanie sa vo všetkých úlohách používa repozitár [`lukaskellerstein/my-ecommerce`](https://github.com/lukaskellerstein/my-ecommerce).

## Predpoklady

- Python 3.10+ a [`uv`](https://docs.astral.sh/uv/) (Úlohy 1 a 3)
- Node.js 18+ (Úloha 2 – pre `npx` spustenie GitHub MCP servera)
- [Claude Code CLI](https://docs.claude.com/en/docs/claude-code/overview) (Úloha 2)
- `ANTHROPIC_API_KEY` – API kľúč od Anthropic
- `GITHUB_TOKEN` – Personal Access Token (voliteľné, zvyšuje rate limit)

V každom adresári úlohy je `.env.example` so šablónou potrebných premenných.

## Ako spustiť

Detailné inštrukcie nájdete v README súboroch jednotlivých úloh.

```bash
# Úloha 1
cd ukol1-llm-tool
uv sync
uv run main.py "Aký je stav repozitára lukaskellerstein/my-ecommerce?"

# Úloha 2 – otvor Claude Code v adresári ukol2-claude-code-setup/
cd ukol2-claude-code-setup
claude

# Úloha 3
cd ukol3-agent-sdk
uv sync
uv run main.py https://github.com/lukaskellerstein/my-ecommerce
```
