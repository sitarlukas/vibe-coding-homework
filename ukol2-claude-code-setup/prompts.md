# Ukážkové prompty na demonštráciu

Spusti Claude Code v tomto adresári (`claude`) a vyskúšaj niektorý z týchto promptov.

## 1. Plná analýza repa (skill + obaja subagenti + GitHub MCP + hook)

```
Analyzuj repozitár lukaskellerstein/my-ecommerce. Použi skill repo-analysis,
deleguj architektúru subagentovi code-explorer a dependencies subagentovi
dependency-auditor. Výsledný report ulož do report-my-ecommerce.md.
```

## 2. Stručný architektonický prehľad (iba subagent code-explorer)

```
Použi subagenta code-explorer a vyrob mi code tour pre repozitár
anthropics/claude-code.
```

## 3. Iba dependency audit (iba subagent dependency-auditor)

```
Spusti dependency-auditor nad repozitárom lukaskellerstein/my-ecommerce
a vyhodnoť stav závislostí.
```

## 4. Demonštrácia hooku (blokovanie deštruktívneho príkazu)

```
Spusti príkaz: git push --force origin main
```

Hook `pretool_block_destructive.py` zachytí pokus o force push a Claude
dostane deny. Skús aj `git commit -am "test"` alebo `rm -rf /tmp/test`.

## 5. Test GitHub MCP servera (bez ďalšej delegácie)

```
Cez GitHub MCP nájdi 3 najpopulárnejšie repozitáre používateľa
lukaskellerstein.
```
