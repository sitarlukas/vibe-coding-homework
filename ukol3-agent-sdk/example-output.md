# Onboarding report: lukaskellerstein/my-ecommerce

## TL;DR
Edukačná **polyglot-persistence demo aplikácia** – e-shop, ktorý ten istý dataset paralelne ukladá do piatich úložísk (MSSQL, MongoDB, Elasticsearch, Qdrant, MinIO) a každé využíva tam, kde exceluje (transakcie / flexibilná schéma / fulltext / vektorové vyhľadávanie / objektové úložisko). React + TypeScript frontend konzumuje 4 nezávislé FastAPI služby. Projekt je **personálny, dokončený a neaktívny** od júla 2025 – výborná referenčná šablóna, no bez testov a CI.

## Základné info
- **Repo URL:** https://github.com/lukaskellerstein/my-ecommerce
- **Popis (GitHub):** žiadny (`description: null`), bez topics a bez licencie
- **Hlavný jazyk:** Python (s významnou React/TS časťou)
- **Hviezdičky / forky / watchers:** 0 / 0 / 0
- **Default branch:** `master`
- **Vytvorené:** 2025-06-23
- **Posledný push:** 2025-07-01
- **Posledná aktivita (event):** 2026-03-26 (bez zmien obsahu)
- **Veľkosť repo:** ~72 MB

## Tech stack
- **Backend:** Python 3.9+, **FastAPI** (4 mikroslužby na portoch 8001–8004), package manager **uv** (každý modul má vlastný `pyproject.toml`), `uvicorn[standard]`, `pydantic v2`
- **Frontend:** React 18 + **TypeScript 5.5** + **Vite 5.3**, UI knižnica **@fluentui/react-components** (Microsoft), routing `react-router-dom@6`, HTTP `axios`, grafy `recharts`, `date-fns` (port 3001), npm
- **Dáta a ML:** `faker` generátor, `sentence-transformers` pre vektorové embeddings (Qdrant), `diffusers[torch]` + `transformers` + `openai` + `ollama` na generovanie obrázkov a produktov
- **Úložiská:** MSSQL (1433), MongoDB (27017), Elasticsearch 8.17 (9200) + Kibana (5601), Qdrant (6333), MinIO (9000/9001)
- **Infra:** **Docker Compose** orchestruje iba DB stack; API a UI sa púšťajú lokálne

## Architektúra
Vzor: **mono-repo s 5 paralelnými mikroslužbami + 1 SPA frontendom**, kde každá služba reprezentuje rovnaký doménový model (e-shop) v inom úložisku.

```
├── docker-compose.yml         # všetky DB služby
├── README.md                  # detailný setup/usage návod
├── CLAUDE.md, GOAL.md         # poznámky pre AI / ciele projektu
├── db_schema.md               # popis schém DB
├── recommendations.md         # poznámky k odporúčaniam
├── shared_data/               # generátor spoločného datasetu (faker + ML)
├── 1_MSSQL/                   # uv projekt: scripts/populate_data.py + api/main.py
├── 2_MongoDB/                 # rovnaký pattern
├── 3_Elasticsearch/           # rovnaký pattern
├── 4_Qdrant/                  # rovnaký pattern + ML embeddings
├── 5_MinIO/                   # objektové úložisko (obrázky produktov)
├── UI/                        # React + TS + Vite frontend
├── Presentation/              # prezentačné materiály
└── samples/                   # ukážkové dáta/skripty
```

**Entry pointy (8 nezávislých):**
- 4× **FastAPI** služba: `N_<DB>/api/main.py` (porty 8001–8004) cez `uvicorn`
- 4× **data loader**: `N_<DB>/scripts/populate_data.py` (CLI naplnenie DB z `shared_data/`)
- **Frontend:** `UI/src/main.tsx` → `App.tsx` (React Router) + `pages/` + `components/` + `services/` (Axios klienti na 4 API) + `types/`
- **`5_MinIO/`** je outlier – nemá `pyproject.toml` ani `api/`, používa sa pasívne ako S3 storage cez `minio` klienta zo `shared_data`

**Pripomienka:** neexistuje žiadny zdieľaný Python balík → Pydantic modely sa duplikujú medzi službami. Pre demo OK, pre produkciu code smell.

## Dependencies
**Python (4 uv projekty + `shared_data`):**
- Spoločné jadro: `fastapi>=0.104`, `uvicorn[standard]>=0.24`, `pydantic>=2.5`, `faker>=22`, `python-dotenv>=1`
- `1_MSSQL`: `pyodbc>=5`, `sqlalchemy>=2`, `alembic>=1.13` (8 deps)
- `2_MongoDB`: `pymongo>=4.6`, `motor>=3.3`, `beanie>=1.24`, `httpx` (9 deps)
- `3_Elasticsearch`: `elasticsearch>=8.17.2` (6 deps)
- `4_Qdrant`: `qdrant-client>=1.7`, **`sentence-transformers>=2.2`**, `numpy`, `pandas` (9 deps) – ML heavy
- `shared_data`: **14 deps**, najťažší modul – `ollama`, `openai`, `diffusers[torch]`, `transformers`, `bitsandbytes`, `accelerate`, `minio`

**Frontend (`UI/package.json`):** 9 runtime + 10 dev deps. Kľúčové: `react@18.2`, `react-router-dom@6.26`, `@fluentui/react-components@9.54`, `axios@1.7`, `recharts@2.12`, `date-fns@3.6`, `vite@5.3`, `typescript@5.5`, ESLint + plugin-react-refresh. **Žiadny test framework** (chýba Vitest/Jest/Playwright).

**Riziká:**
- `dev-dependencies = []` vo všetkých `pyproject.toml` (žiadne lint/test/format nástroje na backend strane)
- ML stack (`diffusers`, `bitsandbytes`, `accelerate`) je objemný a vyžaduje GPU/veľký disk
- Bez `uv.lock` / pripnutých verzií hrozí supply-chain drift
- Bez licencie – právne nejasné použitie

## Aktivita a zdravie
- **Commity:** iba **12 commitov** od jediného autora `lukaskellerstein`, zhustené do **9 dní** (2025-06-23 → 2025-07-01). Repo je **dead/done** od posledného pushu s commitom „final changes".
- **Časová os vývoja** (z commit messages):
  1. `first commit before adding ollama` – základ schémy
  2. `generated data via dall-e` – OpenAI obrázky
  3. `migrate to qdrant, test all populate data` – pivot z lokálneho ollama
  4. `migrate from mongo to elastic` – re-architektúra search-cesty
  5. `final changes` (3×) – tuning UI a ES
- **Issues / PRs:** **0 issues, 0 PRs** (open aj closed). Žiadne tagy, žiadne releases.
- **CI:** `.github/workflows/` **neexistuje** – žiadny lint/build/test gate.
- **Testy:** žiadne `tests/`, `__tests__/`, `test_*.py` ani `*.test.tsx` v celom repe.
- **Lint:** iba `npm run lint` v UI cez ESLint s `--max-warnings 0`, nespúšťa sa žiadnou automatikou.

**Záver kvality:** zrelý demo projekt s konzistentným modulárnym vzorom a moderným stackom, no úplne bez automatizovanej kvality. Vhodný ako **referenčný šablónový repo na polyglot persistence**, nevhodný ako kostra pre produkciu bez doplnenia testov a workflows.

## Odporúčané ďalšie kroky
1. **Postaviť DB stack lokálne** – `docker compose up -d` a overiť, že všetkých 5 úložísk (MSSQL, MongoDB, ES+Kibana, Qdrant, MinIO) štartuje; následne otvoriť Kibanu (5601) a Qdrant UI (6333) pre rýchlu vizuálnu orientáciu.
2. **Prejsť si jeden modul end-to-end** (odporúčam `3_Elasticsearch/` ako stredne náročný) – nainštalovať cez `uv sync`, spustiť `scripts/populate_data.py`, potom `api/main.py` na porte 8003, a vyskúšať endpointy cez `/docs` (FastAPI Swagger).
3. **Spustiť UI** – `cd UI && npm install && npm run dev` (port 3001) a sledovať, ako frontend volá 4 paralelné API; pochopiť `UI/src/services/` ako most medzi SPA a mikroslužbami.
4. **Pozrieť `shared_data/`** ako srdce projektu – tu sa generuje spoločný dataset (vrátane ML embeddings a DALL·E obrázkov); kľúčové pre pochopenie, prečo má každá DB rovnaké entity.
5. **Pred akýmkoľvek produkčným použitím doplniť:** (a) zdieľaný Python balík s Pydantic modelmi (odstrániť duplicitu), (b) GitHub Actions workflow na lint + test + Docker build, (c) `pytest` testy aspoň pre `/health` a `populate_data`, (d) `uv.lock` pre reprodukovateľné buildy, (e) explicitnú licenciu (napr. MIT).
