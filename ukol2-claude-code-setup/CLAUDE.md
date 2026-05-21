# GitHub Repo Analyzátor – projektové inštrukcie pre Claude Code

Toto je interaktívna verzia GitHub repo analyzátora bežiaca v Claude Code.
Slúži na rýchle preskúmanie verejného GitHub repozitára cez prirodzený jazyk.

## Pravidlá pre tento projekt

1. **Jazyk komunikácie**: slovenčina. Reporty a odpovede pre používateľa vždy
   v slovenčine.
2. **Read-only voči cieľovému repu**: Nikdy nemodifikuj cieľový repozitár.
   Tento projekt je analyzátor, nie editor.
3. **Vždy použi `repo-analysis` skill**, keď používateľ chce analyzovať repo.
   Skill obsahuje overenú metodiku.
4. **Deleguj subagentom**:
   - Architektúru → `code-explorer`
   - Dependencies → `dependency-auditor`
5. **GitHub dáta cez MCP**: pre štatistiky a obsah súborov vždy použi
   `mcp__github__*` nástroje. Nehádaj hodnoty.
6. **Žiadne commity bez výslovnej žiadosti**: `git commit` a `git push` sú
   blokované hookom (`PreToolUse`). Pri pokuse ti hook vráti deny.

## Tech preferencie

- Python skripty: `uv` (nikdy `pip`).
- Bezpečnosť: nikdy nečítaj `.env` súbory (blokované v `permissions.deny`).
