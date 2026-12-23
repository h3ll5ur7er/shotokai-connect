# Development

How the code is organised, how to work on it, and what is built so far. The commands are in the `Makefile`; run `make` for the list. Why the structure is as it is: [[Architecture/Services]].

[TOC]

## What exists

A skeleton with two use cases cut through every layer, started while the club's answers are still out ([[Open decisions]]). It proves the structure and the tooling; whether the project builds on it or starts again is decided when the answers are in ([[SKS-63]]).

| Area | Built | Not yet |
| --- | --- | --- |
| Training | Calendar as a list, session with its leaders, take over and withdraw as leader, half-year planning in the backend (preview and generate) | Month view, assigning others, cancelling and moving, planning screen |
| Attendance | Recording and correcting on phone or desktop: members ticked from the roster, guests by name, who led kept apart; reading the list on the session | Reports, a queue that sends by itself when reception returns, moving a list to another session |
| Training notes | A leader writes what a session is about, before or after; a search answers "when did we last do it?", latest first | Links from a note to wiki articles |
| Wiki | Finding articles by title, tags and text: in any spelling, by meaning, and by other words for a karate term; reading an article with its state; the glossary of karate terms with a screen to keep it | Writing, media, review, versions |
| Sign-in | A stand-in: choose the person to act as | Personal sign-in ([[SKS-16]]) |
| Hosting | One command with Docker Compose and Traefik | HTTPS tried on a real domain, backup, published images |

> [!WARNING]
> The stand-in for signing in lets anyone act as anyone. It is off unless `SKS_DEMO_SIGN_IN=true`, and the Compose file turns it on because there is no other way in yet. Until [[SKS-16]] is done the application is a test setup: no real member data, not reachable from the internet.

## Layout of the repository

```text
backend/     FastAPI service, managed with uv
frontend/    Angular application, Node from nvm, packages from npm
api/         openapi.json: the contract, written from the backend code
demo/        demo-data.json: fictitious data for the backend seed and the frontend demo
deploy/      Traefik routing
compose.yaml, compose.dev.yaml, compose.tls.yaml
Makefile     every command
docs/        this wiki          tasks/    the task board
```

## The contract between backend and frontend

```mermaid
flowchart LR
  code[Backend routes<br>and schemas] -->|make openapi| spec[api/openapi.json]
  spec -->|make client| client[Angular client<br>generated, not committed]
  client --> gateways[HTTP gateways]
  spec -. checked by a backend test .-> code
```

- `make openapi` writes `api/openapi.json` from the code. It starts no server and needs no database.
- `make client` generates the Angular client with ng-openapi-gen into `frontend/src/app/api/generated/`. The folder is not committed; every `npm start`, `build`, `test` and `lint` generates it first.
- A backend test compares the committed file with what the code describes and fails when they differ. So a changed API cannot be merged without its contract.
- Operation IDs are the names of the route functions (`list_sessions` becomes `listSessions`), and field names are camelCase on the wire.

## Backend

```text
backend/src/shotokai_connect/
  api/          routes: who may call, one manager call, shape of the answer
  managers/     one class per manager; a public method is a use case
  engines/      pure rules: scheduling, content
  access/       ports.py says what managers need; the other modules do it on PostgreSQL
  utilities/    security (policy, caller), audit, database (unit of work)
  domain/       plain data types and errors, shared by all layers
  schema.py     the tables            wiring.py   builds managers for a request
  demo.py       seed                  cli.py      sks export-openapi | migrate | seed-demo
  migrations/   Alembic
```

Rules that tests enforce:

- **Layers.** `tests/test_layers.py` reads the imports: a route may not touch storage, a manager may not import another manager, an engine may import nothing that stores or sends.
- **Access.** Every route declares `require(<permission>)`, `current_caller` or `public`. `tests/api/test_access.py` walks all routes and fails for one that declares none.
- **Storage.** Managers see storage through the protocols in `access/ports.py`. The tests in `tests/access` run against the in-memory fakes and against PostgreSQL in a container, so a fake cannot drift from the real thing.
- **Schema.** A test compares what the migrations build with what the code expects.

The policy, which role may do what, is one table in `utilities/security.py`. Entries that rest on an open decision are marked as working assumptions.

### Adding a use case

Test first, from the inside out:

1. A rule? Write the test for the engine function, then the function. Engines get data and return data.
2. The use case: write the manager test with the fakes of `tests/fakes`, then the manager method. If it needs something new from storage, add it to the protocol in `access/ports.py` and to the fake.
3. Add a contract test in `tests/access` and implement it on PostgreSQL. A new table needs a migration: `uv run alembic revision -m "..."`.
4. The route: schema in `api/schemas.py`, route with its permission, test in `tests/api`.
5. `make contract`, then the frontend.

## Frontend

```text
frontend/src/app/
  core/         gateways (ports), HTTP gateways, current user, dates, error messages
  demo/         the backend played from memory, and its gateways
  training/, wiki/, start/, sign-in/     one folder per area, pages loaded on demand
  gateway-providers.ts                   decides which gateways are used
```

- **Screens talk to gateways**, abstract classes in `core/gateways.ts`. One implementation calls the API through the generated client, one answers from memory. `gateway-providers.ts` chooses; the demo build replaces that one file.
- **No business rules in the frontend.** It hides what a person may not do; the backend decides.
- **Language.** Swiss High German: `ss` in place of `ß`, dates through `Intl` with `de-CH`. Texts stand in the templates; words for codes of the API are in `core/labels.ts`, error messages in `core/problem.ts`.
- **Three sizes.** Phone: navigation at the thumb. Tablet: navigation in the header. Desktop, from 64rem: navigation as a column on the left, pages in two columns, lists as table rows.
- **Look.** Taken from shotokai.ch: the club logo, red `#BD1C2E` as the one accent, ink `#2E2E2E` on `#FCFCFC`, Viga for headings and Roboto for text. The values are custom properties in `src/styles.css`. Fonts are bundled; nothing is loaded from other hosts.
- **Tests.** Component tests run against the in-memory world on a fixed day (`src/testing/demo.ts`), so they show real screens with real data and need no mocks per test.

### The demo build

`make demo` builds the application without a backend into `frontend/dist/demo/browser`; `make demo-serve` runs it with reload. It reads `demo/demo-data.json`, the file the backend seed reads, and brings the calendar to life by the same rules, so demo and real stack show the same picture. Changes live in memory and are gone on reload.

For GitHub Pages: switch Pages to "GitHub Actions" in the repository settings; `.github/workflows/demo.yml` then publishes on every change of the default branch ([[SKS-62]]).

## Search

One index serves the wiki and the training notes. Texts are cut into passages, and a search returns per text its best passage. Articles come best match first, training notes latest training first.

Every passage is compared in two ways, and the two rankings are merged (reciprocal rank fusion):

| | By spelling | By meaning |
| --- | --- | --- |
| How | The letter triples of the text as a vector | A vector from the language model BAAI/bge-m3 |
| Finds | Exact terms in any spelling: "Mae-Geri", "Mae Geri", "maegeri" (AC-5); a word inside a longer one | Other words for the same thing: "Abstand zum Gegner" finds "Distanz im Kumite", "zu zweit üben" finds partner exercises |
| Needs | Nothing | The model service; about 2 GB of memory |
| Counts as a find | 85 % of the search text is in the passage | Cosine of the two vectors at least 0.55 |

All of it lives behind `SearchAccess` (`access/search.py`, `spelling.py`, `embedding.py`, `ranking.py`, `glossary.py`). Managers hand over text and get findings; they know nothing about vectors. Both vectors sit in the table `passage` in PostgreSQL with pgvector.

**The model is optional at every moment.** The application does not wait for it. Passages stored while it is away get their meaning vector later (`sks embed-missing`, started in the background when the backend container starts), and a search without the model compares spelling only. To leave the model out for good, see `.env.example`.

### What the model does and does not do

Tried on the demo texts on 22 December 2026:

- It bridges ordinary German: paraphrases, compounds, "Muskeln lockern" for an article on warming up.
- **It does not know karate terms.** "Fusstritt" does not find a note that only says "Mae-Geri". The model has no idea that the two are the same. The glossary below closes that gap and needs no model.
- Scores sit close together: texts on another subject altogether reached 0.50 ("Kochen mit Gemüse"), real paraphrases started around 0.55. The threshold of 0.55 was set on 17 passages and 20 searches. That is thin: check it again with real notes ([[SKS-57]]).

### The glossary of karate terms

An entry pairs a term with other words for it: other spellings ("Oi-Tsuki" for "Oi-Zuki") and German descriptions ("Fusstritt nach vorne" for "Mae-Geri"). Before comparing, the search widens the search text: a text that names one name of an entry is also searched under the entry's other names, and all rankings are merged. On a tie, what was typed stays ahead of what the glossary adds.

| Search text | Names | Also searched | Why |
| --- | --- | --- | --- |
| Fusstritt | part of "Fusstritt nach vorne" and "Fusstritt zur Seite" | Mae-Geri, Yoko-Geri | A part of a name is enough, as is another ending ("Fusstritte") |
| Fusstritt zur Seite | one description | Yoko-Geri | More exact words narrow it down |
| mae geri | the term, in another spelling | Fusstritt nach vorne, gerader Fusstritt | It works in both directions |
| Kata für Kinder | "Kata", as a whole word among others | Form | |
| Formular, Katalog | nothing | nothing | A longer word does not name a shorter one |

At most eight other names are searched per search text. The rule is `other_words_for` in `access/glossary.py`. The search reads the glossary when it searches, so a new entry works at once and nothing is indexed again.

Everyone reads the glossary under Wiki → Glossar. The Technical Commission and training leaders keep it there (`glossary.write`); that is a working assumption until the club says who should ([[SKS-65]]). A term stands in it once, whatever the spelling. The ten entries of the demo data are a first proposal, not the club's wording.

The demo build has the glossary too, with a simpler rule: a part of a name must be contained letter for letter, so "Fusstritte" does not name "Fusstritt" there.

### Running the model

The model runs in Ollama, as the Compose service `embeddings`. Measured here:

| | |
| --- | --- |
| Memory | About 1.4 GB in use, 2.5 GB with the file cache |
| Disk | About 10 GB: the Ollama image is large, the model is 1.2 GB |
| First start | Fetches the model; some minutes. The application works meanwhile. |
| A search | 30 to 50 ms through the whole stack |

Two things learned the hard way:

- **Threads.** Ollama starts one thread per core of the host, also in a container that is allowed fewer. A search then took 30 seconds in place of 0.1. The client therefore tells it how many threads to use (`access/embedding.py`).
- **The first choice of server did not fit.** text-embeddings-inference with the same model answered fast but held 10 to 15 GB of memory, and did not start within 4 GB. Ollama serves a half-precision build of the model and gives the same scores.

The demo build has no model: in the browser the search compares spelling and uses the glossary.

## Running it

| Want | Command |
| --- | --- |
| Everything, as it would be hosted | `docker compose up --build -d`, then <http://localhost:8080> |
| Develop | `make dev-db`, then `make dev-api` and `make dev-web` in two terminals |
| Only the demo | `make demo-serve` |
| Start over with fresh demo data | `docker compose down -v`, then up again. Needed after an update that adds demo data: the seed only fills an empty database, so an older volume keeps its older data. |

Settings are environment variables starting with `SKS_`; `.env.example` lists them.

## What building the skeleton showed

Input for the next iteration of the architecture ([[Architecture/Iterations]]):

- **Two questions, two places.** "May they start this use case" is asked at the route, where a test can see it. "May they do it to this object" is asked in the manager. That is simpler than asking both in the manager and loses nothing.
- **Three modules belong to no layer:** the data types everyone shares (`domain`), the tables (`schema`), and the place where managers are put together (`wiring`).
- **Planning rules are a setting**, one document, read and written by TrainingAccess. Screens for them are [[SKS-19]].
- **Passages, not articles, are what a search compares.** That also gives the passage to show in the result.
- **The demo is the test double.** One in-memory backend serves the component tests and the demo for the club, so it is exercised constantly.
- **Attendance as commands paid off at once.** The recording screen only says what changed; sending twice or from two phones does no harm, and a draft kept on the device costs a few lines.
- **A second kind of text needed no second search.** Notes went into the same index as articles, told apart by a kind.
- **How texts are found belongs in one place.** At first the managers built vectors and passed them to the index. Adding a second way of comparing would have changed every manager; now they pass text, and the index does the rest.
- **A third way of finding touched no manager.** The glossary widens a search inside SearchAccess. The wiki search and the note search got it without a changed line, which is what moving the comparing into one place was for.
- **Not built because nothing needs them yet:** Events, NotificationManager, RetentionEngine, CountingEngine, MediaAccess.
