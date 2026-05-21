# Úloha 1 – Python skript s LLM API a toolom

Jednoduchý Python skript, ktorý:

1. Pošle otázku používateľa do **Anthropic Claude** API (model `claude-opus-4-7`).
2. Claude sa rozhodne zavolať tool `get_github_repo_stats`.
3. Tool zavolá **GitHub REST API** a vráti štatistiky repozitára.
4. Výsledok ide späť do Claude, ktorý vyrobí prehľadné zhrnutie po slovensky.

## Spustenie

```bash
# 1. Inštalácia závislostí (uv)
uv sync

# 2. Skopírovať .env a vyplniť kľúče
cp .env.example .env
$EDITOR .env   # doplniť ANTHROPIC_API_KEY (povinné) a GITHUB_TOKEN (voliteľné)

# 3. Spustiť s vlastnou otázkou
uv run main.py "Aký je stav repozitára lukaskellerstein/my-ecommerce?"

# Alebo bez argumentu – použije sa default otázka:
uv run main.py
```

## Ukážka výstupu

```
[tool-use] get_github_repo_stats({'owner': 'lukaskellerstein', 'repo': 'my-ecommerce'})
[tool-result] {"full_name": "lukaskellerstein/my-ecommerce", ...}

--- Odpoveď ---
Repozitár lukaskellerstein/my-ecommerce je demo e-commerce projekt napísaný
v TypeScripte. Má X hviezdičiek a Y forks. Posledná aktualizácia bola
dd.mm.yyyy. Otvorených issues je N. Licencia: MIT.
...
```

## Premenné prostredia

| Premenná | Povinná | Popis |
|----------|---------|-------|
| `ANTHROPIC_API_KEY` | áno | API kľúč od [Anthropic](https://console.anthropic.com/) |
| `GITHUB_TOKEN`      | nie  | GitHub PAT, zvyšuje rate limit z 60/h na 5000/h |

## Štruktúra

- `main.py` – celý skript: definícia toolu, schema, LLM volanie, tool-use loop
- `pyproject.toml` – `uv` projekt, závislosti: `anthropic`, `python-dotenv`, `requests`
- `.env.example` – šablóna premenných prostredia
