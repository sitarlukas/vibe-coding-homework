# Úloha 3 – Claude Agent SDK: sekvenčný workflow

Praktický nástroj na automatický **onboarding do neznámeho GitHub repa**.
Spustíš `main.py <owner>/<repo>` a za pár minút máš v aktuálnom adresári
markdown report s prehľadom projektu.

## Architektúra workflow

```mermaid
graph LR
    I["Vstup<br/>owner/repo"] --> S["Scout Agent<br/>prieskum"]
    S -->|"základné info<br/>tech stack<br/>štruktúra"| A["Analyzer Agent<br/>hĺbková analýza"]
    A -->|"architektúra<br/>dependencies<br/>aktivita"| R["Reporter Agent<br/>syntéza"]
    R --> O["report-owner-repo.md"]
```

Každý agent beží v izolovanej `ClaudeSDKClient` session (model `claude-opus-4-7`).
Výstup predchádzajúceho agenta sa odovzdá ako vstup ďalšiemu cez `system_prompt` + `prompt`.

## Agenti

| Agent | System prompt zhrnutie | Tools |
|-------|------------------------|-------|
| **Scout** | Rýchly prieskum: popis, tech stack, štruktúra | `Bash` (curl na GitHub API) |
| **Analyzer** | Hĺbková analýza: architektúra, dependencies, aktivita | `Bash` |
| **Reporter** | Syntéza do markdown reportu | `Write` |

## Spustenie

```bash
# 1. Inštalácia závislostí (uv)
uv sync

# 2. Skopírovať .env a vyplniť kľúče
cp .env.example .env
$EDITOR .env   # ANTHROPIC_API_KEY (povinné), GITHUB_TOKEN (voliteľné)

# 3. Spustenie s vlastným repom
uv run main.py lukaskellerstein/my-ecommerce

# Alebo cez URL:
uv run main.py https://github.com/lukaskellerstein/my-ecommerce

# Bez argumentu – default je lukaskellerstein/my-ecommerce:
uv run main.py
```

## Výstup

Skript v termináli streamuje výstup každého agenta v reálnom čase a na konci
uloží finálny report:

```
report-lukaskellerstein-my-ecommerce.md
```

Súbor obsahuje sekcie: TL;DR, Základné info, Tech stack, Architektúra,
Dependencies, Aktivita a zdravie, Odporúčané ďalšie kroky.

**Ukážka reálneho behu**: pozri [`example-output.md`](./example-output.md)
– skutočný výstup workflow pre repo `lukaskellerstein/my-ecommerce`.

## Cena jedného behu

Pre `lukaskellerstein/my-ecommerce` (Opus 4.7, 3 agenti):

| Agent | Cena |
|-------|------|
| Scout | ~$0.26 |
| Analyzer | ~$0.33 |
| Reporter | ~$0.18 |
| **Spolu** | **~$0.77** |

## Premenné prostredia

| Premenná | Povinná | Popis |
|----------|---------|-------|
| `ANTHROPIC_API_KEY` | áno | API kľúč Anthropic |
| `GITHUB_TOKEN` | nie  | Zvyšuje GitHub API rate limit |

## Pattern – prečo sekvenčný workflow

Analýza repa má prirodzene 3 závislé fázy: najprv zistím *čo* repo je (Scout),
potom *aké má kvality* (Analyzer), nakoniec to *zaformátujem* (Reporter).
Každý ďalší agent stavia na výstupe predchádzajúceho – paralelný beh by tu
nedával zmysel. Vzor vychádza z kurzového príkladu
`5_Claude_Agent_SDK/python/3_workflows/1_sequential_workflow.py`.
