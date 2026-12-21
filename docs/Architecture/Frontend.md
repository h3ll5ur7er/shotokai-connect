# Frontend

> [!NOTE]
> A skeleton is built ([[SKS-14]]). What exists and how to work on it: [[Development]]. This page keeps the reasons and the rules.

[TOC]

## Stack

| Concern | Choice |
| --- | --- |
| Framework | Angular 22; Node from nvm (`frontend/.nvmrc`), packages from npm |
| Style | Standalone components, signals, zoneless change detection, built-in control flow |
| Components | Plain HTML and CSS with the club's look as custom properties. No component library until a screen needs one. |
| API access | Angular client generated from `api/openapi.json` with ng-openapi-gen, behind gateways that the demo build replaces |
| Forms | Typed reactive forms |
| Tests | Component tests with Vitest against an in-memory backend; ESLint and Prettier. End-to-end tests with Playwright are planned. |
| Language | Swiss High German (`ss`, no `ß`; dates as `de-CH`). Texts stand in the templates; translation files follow if a second language is wanted. |

The look comes from shotokai.ch: the club logo, red `#BD1C2E` as the one accent, ink `#2E2E2E` on `#FCFCFC`, Viga for headings and Roboto for text. Angular Material was proposed earlier; it is left out until a screen needs a component that is costly to build well, because the first screens are lists, cards and buttons that plain HTML does accessibly.

## Structure

```text
frontend/src/app/
  core/        login, session, API client, guards, error handling
  shared/      reusable components
  training/    calendar, leader assignment, attendance, reports
  wiki/        articles, editor, search, review, versions
  admin/       people, roles, training settings
```

Each feature area is a lazily loaded route. The wiki can be shipped later without touching the training area.

## Rules

- **No business rules in the frontend.** It is the service most stressors reach ([[Architecture/Residuality-analysis]]); rules that live here are changed most often and protected least.
- **Installable and tolerant of bad reception.** The application can be added to the home screen. The attendance screen keeps the recording sheet and queues one command per change until the phone is online; each command carries an ID so that sending it twice does no harm. The queue survives a new sign-in. The phone's storage holds names and IDs only, expires, and is cleared at sign-out. The screen always shows what has not been sent yet. To be tried in [[SKS-55]].
- **Mobile first.** The attendance screen is designed for a phone and few taps: open today's training, tick members, add guests, save ([[SKS-24]]). Calendar and reports also work on a phone; administration may assume a larger screen.
- **Never write API types by hand.** Regenerate the client when the backend changes.
- **Everything shown is escaped.** Only article content that ContentEngine cleaned is shown as formatted text.
- **Route guards are convenience.** They hide what a user may not do. The backend decides ([[Roles and permissions]]).
- **Accessibility.** Keyboard operation, sufficient contrast, labelled form fields, understandable German error messages ([[Nonfunctional requirements]]).
- **Consistent search and filters.** The same filter components and behaviour in calendar, reports and wiki.

## Rich-text editor

The wiki needs headings, lists, tables, internal links and embedded media (WK-01). The editor is chosen in [[SKS-9]] together with the build-or-reuse decision. Stored content must be sanitized on the server whichever editor is used.
