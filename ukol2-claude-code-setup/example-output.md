# Onboarding report: lukaskellerstein/my-ecommerce

## TL;DR
Edukačné polyglot-persistence demo: jedna React/TS SPA komunikuje so štyrmi paralelnými FastAPI mikroservismi (MSSQL, MongoDB, Elasticsearch, Qdrant) plus MinIO ako object storage, všetko orchestrované cez Docker Compose. Repo je single-author, pravdepodobne uzavretý kurzový projekt – posledný push bol v júli 2025, žiadne PR/Issues, žiadne CI, žiadne testy.

## Základné info
- **Popis (GitHub)**: žiadny (`description: null`); README začína "Multi-Database E-commerce Demo".
- **Jazyk**: Python (backendy) + TypeScript (UI).
- **Licencia**: nenastavená v GitHub metadata; README hovorí len *"for educational purposes"*.
- **Hviezdičky / Forks**: 0 / 0 (verejné, ale nepropagované).
- **Vytvorené**: 2025-06-23
- **Posledný push**: 2025-07-01 (cca 10 mesiacov bez aktivity k dnešku 2026-05-21).
- **Default branch**: `master`
- **URL**: https://github.com/lukaskellerstein/my-ecommerce

## Tech stack
- **Backend framework**: FastAPI (4× samostatná služba), Python 3.9+
- **Frontend framework**: React 18 + TypeScript + Vite 5 + FluentUI 9 + react-router 6 + axios
- **Package manager**: `uv` (Python, per-subprojekt) + `npm` (UI)
- **Databázy a infra**: MSSQL 2022, MongoDB, Elasticsearch + Kibana, Qdrant, MinIO – všetko cez `docker-compose.yml`
- **AI knižnice**: `sentence-transformers`, `transformers`, `diffusers[torch]`, `openai`, `ollama`, `bitsandbytes` (na embeddings + generovanie produktových obrázkov)

## Architektúra
*(výstup z subagenta `code-explorer`)*

### Top-level štruktúra
```
1_MSSQL/         - FastAPI backend nad MS SQL Server (relačné dáta)
2_MongoDB/       - FastAPI backend nad MongoDB (dokumentové dáta)
3_Elasticsearch/ - FastAPI backend pre full-text search
4_Qdrant/        - FastAPI backend pre vektorové vyhľadávanie
5_MinIO/         - object storage konfigurácia (obrázky produktov)
UI/              - React 18 + TypeScript + Vite + FluentUI klient
shared_data/     - zdieľaný generátor demo dát (Faker)
Presentation/    - marp/pptx slidy
samples/         - ukážkové súbory
docker-compose.yml          - orchestrácia 6 služieb
db_schema.md, GOAL.md, recommendations.md - dokumentácia
```

### Vstupné body
- **Frontend**: `UI/src/main.tsx` → `UI/src/App.tsx` (router, FluentUI shell); dev cez `npm run dev`.
- **Backendy (4×)**: `1_MSSQL/api/main.py`, `2_MongoDB/api/main.py`, `3_Elasticsearch/api/main.py`, `4_Qdrant/api/main.py` – každý FastAPI app cez `uv run api/main.py`.
- **Populácia DB**: `<N>_<DB>/scripts/populate_data.py`.
- **Infra**: `docker-compose.yml` štartuje 6 kontajnerov (MSSQL, Mongo, ES, Kibana, Qdrant, MinIO).

### Architektonický pattern (3–5 viet)
Ide o **modulárnu polyglot-persistence demo aplikáciu** – jedna spoločná React SPA volá cez `UI/src/services/` (axios) štyri nezávislé FastAPI mikroservisy, kde každý vystavuje rovnakú e-commerce doménu nad iným typom úložiska. Dátový tok: prehliadač → React stránka v `UI/src/pages/` → service vrstva → konkrétny FastAPI endpoint (`<N>_*/api/main.py`) → príslušná DB v Docker kontajneri. Spoločné je len seed dáta v `shared_data/` a schéma v `db_schema.md`; jednotlivé moduly sú izolované (vlastný `pyproject.toml` + `uv.lock`), takže fungujú ako paralelné porovnanie technológií, nie ako jeden monolit. Mapa portov: UI 3001, MSSQL API 8001, Mongo API 8002, ES API 8003, Qdrant API 8004, Kibana 5601, MinIO konzola 9001.

## Dependencies
*(výstup z subagenta `dependency-auditor`)*

### Manifest súbory
- `1_MSSQL/pyproject.toml`, `2_MongoDB/pyproject.toml`, `3_Elasticsearch/pyproject.toml`, `4_Qdrant/pyproject.toml`, `shared_data/pyproject.toml` (Python / uv)
- `UI/package.json` (Node.js / Vite + React)
- `5_MinIO/` – `pyproject.toml` chýba; pravdepodobne čisto Docker služba

### Počet závislostí (runtime / dev)
| Subprojekt | Runtime | Dev |
| --- | --- | --- |
| 1_MSSQL | 8 | 0 |
| 2_MongoDB | 9 | 0 |
| 3_Elasticsearch | 6 | 0 |
| 4_Qdrant | 9 | 0 |
| shared_data | 12 | 0 |
| UI | 8 | 10 |

### Hlavné závislosti per modul
- **1_MSSQL**: fastapi, sqlalchemy 2.x, pyodbc, alembic, pydantic 2.x
- **2_MongoDB**: fastapi, motor, beanie, pymongo, pydantic 2.x
- **3_Elasticsearch**: fastapi, elasticsearch 8.17+, pydantic, faker
- **4_Qdrant**: qdrant-client, sentence-transformers, fastapi, pandas, numpy
- **shared_data**: transformers, diffusers[torch], openai, ollama, bitsandbytes
- **UI**: react 18, @fluentui/react-components 9, vite 5, react-router-dom 6, axios

### Potenciálne riziká / zastarané verzie
- Všetky `pyproject.toml` používajú iba **dolné hranice** (`>=`) bez horných obmedzení → riziko, že uv pri sync stiahne breaking major verziu.
- Bez `uv.lock` v repo (žiadny lock súbor nie je commitnutý) je build **nedeterministický**.
- `ollama>=0.4.7`, `bitsandbytes>=0.46.0`, `diffusers[torch]>=0.33.1` – aktívne vyvíjané, bez horného boundu obzvlášť rizikové.
- UI: Vite 5 a ESLint 8 už nie sú najnovšie majory (existujú 6+ resp. 9+) – nie kritické, postupne deprecated.
- Aktuálne verzie z PyPI/npm priamo neoverené (orientačne).
- **Skóre stavu závislostí (subjektívne)**: **B** – moderný stack, ale chýba pinning a lockfile.

## Aktivita a zdravie
- **Posledných 5 commitov** (všetky `lukaskellerstein`):
  1. `576dca9` – *final changes* (2025-07-01 19:37)
  2. `a2ce0a9` – *migrate from mongo to elastic so me data* (2025-07-01 13:30)
  3. `6ad9f3e` – *fix elasticsearch and align with design* (2025-07-01 11:32)
  4. `7d09437` – *final changes* (2025-07-01 10:00)
  5. `aefafe2` – *final changes* (2025-07-01 09:28)
- **Commity za posledný týždeň**: 0 (od dnešného dátumu).
- **Open PRs / všetky PRs**: 0 / 0
- **Open Issues / všetky Issues**: 0 / 0
- **CI**: žiadne (`.github/workflows` neexistuje).
- **Testy**: žiadny test adresár (`tests/`, `__tests__/`) ani test súbory – pokrytie 0 %.
- **Dokumentácia**: README.md (rozsiahly, 14.5 KB), GOAL.md, db_schema.md, recommendations.md, CLAUDE.md, Presentation/.

## Odporúčané ďalšie kroky
1. **Pridať lockfile**: commitnúť `uv.lock` (per subprojekt) a `package-lock.json` z `UI/` – inak je nemožné garantovať reprodukovateľný build.
2. **Doplniť LICENSE súbor**: README spomína "for educational purposes", ale GitHub metadata nemá licenciu – pridať napr. MIT, aby bolo jasné použitie.
3. **Pridať aspoň minimálne CI** (`.github/workflows/ci.yml`): `uv sync` + lint + `npm run build` pre UI, kontrola že `docker-compose config` validuje YAML.
4. **Smoke testy pre každý backend**: `pytest` na `/health` endpoint a 1-2 hlavné endpointy – aktuálne nie je čím overiť, že po `uv sync` API vôbec štartuje.
5. **Sprehľadniť commit history**: 4 z 5 commitov sa volajú "final changes" – pri budúcej iterácii projektu radšej konvenčný formát (`feat:`, `fix:`).
6. **Doplniť horné verzie závislostí** alebo aspoň zafixovať `python` cez `requires-python` a major verzie kľúčových knižníc (sqlalchemy, pydantic, fastapi), aby nový `uv sync` o rok nepadol.
7. **Začať čítať v tomto poradí**: `README.md` → `docker-compose.yml` → `db_schema.md` → `1_MSSQL/api/main.py` → `UI/src/services/`.
