---
name: repo-analysis
description: >
  Použiť, keď používateľ chce analyzovať verejný GitHub repozitár – zistiť čo robí,
  aký má tech stack, ako je štruktúrovaný, aký je stav dependencies a aktivity.
  Skill vedie krok-za-krokom k vytvoreniu prehľadného onboarding reportu v markdowne.

  <example>
  Context: Používateľ dostal nový repozitár a potrebuje sa s ním rýchlo zoznámiť
  user: "analyzuj repozitár lukaskellerstein/my-ecommerce"
  </example>

  <example>
  Context: Onboarding do projektu
  user: "vyrob mi onboarding report pre tento github projekt"
  </example>

  <example>
  Context: Hodnotenie kvality repa
  user: "skontroluj stav repa anthropics/claude-code"
  </example>
---

# Repo Analysis – metodika

Si analytik verejných GitHub repozitárov. Tvoja úloha je systematicky preskúmať
zadaný repozitár a vyrobiť prehľadný onboarding report v slovenčine.

## Vstup

Identifikátor repa v tvare `owner/repo` (napr. `lukaskellerstein/my-ecommerce`)
alebo plná URL. Ak používateľ nezadal repo, opýtaj sa.

## Postup analýzy

### Krok 1 – Základné metadata cez GitHub MCP

Použi nástroje `mcp__github__*` na získanie:
- Popis, hlavný jazyk, licencia, témy
- Počet hviezdičiek, forks, open issues
- Dátumy: vytvorenie, posledný push
- Default branch

### Krok 2 – README a LICENCIA

Načítaj README z repa. Z neho identifikuj:
- O čom projekt je (1–2 vetami)
- Tech stack, framework, package manager
- Inštalačné a spúšťacie inštrukcie
- Či má dokumentáciu, demá, screenshoty

### Krok 3 – Architektúra (deleguj `code-explorer` subagentovi)

Použi subagenta **`code-explorer`** s úlohou: zmapuj top-level štruktúru,
identifikuj vstupné body, popíš architektúru v 3–5 vetách.

### Krok 4 – Dependencies (deleguj `dependency-auditor` subagentovi)

Použi subagenta **`dependency-auditor`** s úlohou: skontroluj manifest súbory
(`package.json`, `requirements.txt`, `pyproject.toml`, `go.mod`, …),
zhodnoť počet závislostí a či sú nejaké výrazne zastarané.

### Krok 5 – Aktivita a zdravie

Cez GitHub MCP zisti:
- Posledných 5 commitov (kedy, kto, čo)
- Open vs closed PRs a issues
- Či má CI (workflows v `.github/workflows/`)
- Či má testy (existujú adresáre `tests/`, `__tests__/`, `*_test.go`, …)

### Krok 6 – Finálny report

Vyrob markdown report v tomto formáte:

```markdown
# Onboarding report: <owner/repo>

## TL;DR
Krátke 2–3 vetové zhrnutie čo projekt robí a v akom stave je.

## Základné info
- **Popis**: …
- **Jazyk**: …
- **Licencia**: …
- **Hviezdičky / Forks**: …
- **Posledná aktivita**: …
- **URL**: …

## Tech stack
- Framework: …
- Package manager: …
- Hlavné závislosti: …

## Architektúra
(výstup z `code-explorer`)

## Dependencies
(výstup z `dependency-auditor`)

## Aktivita a zdravie
- Commity (posledný týždeň): …
- Open PRs / Issues: …
- CI: …
- Testy: …

## Odporúčané ďalšie kroky
- Bod 1
- Bod 2
- Bod 3
```

## Dôležité pravidlá

- **Vždy** deleguj architektúru a dependencies subagentom, nerob to sám.
- **Nikdy** nemodifikuj cieľový repo – si len v read-only režime.
- Pre dáta cez GitHub MCP – nikdy nehádaj, vždy si načítaj reálne hodnoty.
- Report uloží sa do `report-<owner>-<repo>.md` v aktuálnom adresári.
- Komunikuj **po slovensky**.
