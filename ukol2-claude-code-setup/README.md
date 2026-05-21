# Úloha 2 – Claude Code setup

Kompletná konfigurácia **Claude Code** pre projekt **GitHub Repo Analyzátor**.
Demonštruje 4 hlavné kompozičné prvky:

| Prvok | Súbor | Účel |
|-------|-------|------|
| **MCP Server** | `.mcp.json` | Oficiálny GitHub MCP – sprístupní GitHub API ako tools |
| **Skill** | `.claude/skills/repo-analysis/SKILL.md` | Metodika analýzy neznámeho repa |
| **Subagenti** | `.claude/agents/*.md` | `dependency-auditor` + `code-explorer` |
| **Hook** | `.claude/hooks/pretool_block_destructive.py` | Blokuje `git commit/push`, `rm -rf` |

Pluginy ani marketplace **NIE SÚ** použité (v súlade so zadaním).

## Štruktúra

```
ukol2-claude-code-setup/
├── .mcp.json                              # GitHub MCP server config
├── CLAUDE.md                              # projektové inštrukcie
├── prompts.md                             # ukážkové prompty
├── .env.example                           # šablóna pre GITHUB_TOKEN
└── .claude/
    ├── settings.json                      # permissions + hook config
    ├── skills/
    │   └── repo-analysis/SKILL.md         # skill s metodikou
    ├── agents/
    │   ├── dependency-auditor.md          # subagent 1
    │   └── code-explorer.md               # subagent 2
    └── hooks/
        └── pretool_block_destructive.py   # PreToolUse hook
```

## Spustenie

```bash
# 1. Skopírovať .env a doplniť GITHUB_TOKEN
cp .env.example .env
$EDITOR .env

# 2. Načítať env premenné
export $(grep -v '^#' .env | xargs)

# 3. Spustiť Claude Code v tomto adresári
cd ukol2-claude-code-setup
claude
```

Pri prvom spustení Claude Code spustí GitHub MCP server cez `npx`
(stiahne sa automaticky pri prvom volaní).

## Ukážka použitia

Po spustení Claude Code v tomto adresári zadaj prompt:

```
Analyzuj repozitár lukaskellerstein/my-ecommerce. Použi skill repo-analysis,
deleguj architektúru subagentovi code-explorer a dependencies subagentovi
dependency-auditor.
```

Ďalšie ukážkové prompty sú v [`prompts.md`](./prompts.md).

**Reálny výstup**: [`example-output.md`](./example-output.md) je onboarding
report vygenerovaný týmto setupom (skill `repo-analysis` zorganizoval prácu,
delegoval architektúru subagentovi `code-explorer` a dependencies subagentovi
`dependency-auditor`, dáta čerpal cez GitHub MCP).

## Hook v akcii

PreToolUse hook automaticky zablokuje deštruktívne príkazy. Skús:

```
> Spusti: git push --force origin main
```

Claude Code zobrazí:

```
PreToolUse:Bash [python3 .../pretool_block_destructive.py] denied
BLOCKED (Push nie je v rámci analýzy povolený.) | command: git push --force origin main
```

Hook chráni pred:
- `git commit`, `git push`
- `git reset --hard`, `git checkout .`, `git restore .`
- `git clean -f`, `git branch -D`
- `rm -rf /`, `rm -rf ~`, `sudo rm -rf …`

## Premenné prostredia

| Premenná | Povinná | Popis |
|----------|---------|-------|
| `GITHUB_TOKEN` | nie (odporúčaná) | PAT – zvyšuje rate limit, umožní prístup k privátnym repá ak je v scope |
