# Shotokai Connect

Training management and club wiki for Shotokai Karate Schweiz: half-year planning,
leaders, attendance and reports on one side, a reviewed wiki on the other.

> [!WARNING]
> This is a **test setup**. There is no personal sign-in yet: everyone who reaches
> the application can act as any person (demo sign-in, task SKS-16). Do not expose
> it to the internet and do not store real member data.

## Run it

With Docker:

```bash
docker compose up --build -d
```

Then open <http://localhost:8080>. The first start fills the database with fictitious
people, trainings and articles, and fetches the language model for the search by
meaning (about 10 GB of disk in all, 2 GB of memory). The application works while
that is still under way, and without the model altogether: see `.env.example`.
`docker compose down` stops it; add `-v` to also throw the data away. Settings:
[.env.example](.env.example).

## What is in the repository

| Folder | What |
| --- | --- |
| `backend/` | FastAPI service, managed with uv. Layers: `api`, `managers`, `engines`, `access`, `utilities`, `domain` |
| `frontend/` | Angular application in Swiss High German, Node from nvm, packages from npm |
| `api/openapi.json` | The contract between the two, written from the backend code; the Angular client is generated from it |
| `demo/demo-data.json` | Fictitious demo data, used by the backend seed and the frontend demo build |
| `deploy/` | Traefik routing |
| `docs/`, `tasks/` | Wiki and tasks (Genbeya). Start at [docs/Home.md](docs/Home.md) |
| `report/`, `tools/` | The project report for the club and the scripts that draw its figures |

## Work on it

Needs Docker, [uv](https://docs.astral.sh/uv/), [nvm](https://github.com/nvm-sh/nvm) and make.

```bash
make setup      # install dependencies
make test       # all tests
make lint       # formatting, lint rules, types
make dev-db     # development database with demo data
make dev-api    # backend with reload, http://localhost:8000/api/docs
make dev-web    # frontend with reload, http://localhost:4200
```

After changing the API, run `make contract`: it rewrites `api/openapi.json` and
regenerates the Angular client. A backend test fails when the file is out of date.

`make` lists every command. How the code is organised and why:
[docs/Development.md](docs/Development.md).

## The demo without a backend

```bash
make demo-serve   # try it on http://localhost:4200
make demo         # build it into frontend/dist/demo/browser
```

The demo build answers everything from memory with the fictitious data and can be
put on any static host. The workflow in `.github/workflows/demo.yml` publishes it on
GitHub Pages once Pages is switched to "GitHub Actions" in the repository settings.
