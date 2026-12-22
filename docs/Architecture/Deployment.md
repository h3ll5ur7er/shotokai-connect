# Deployment

> [!NOTE]
> The Compose setup with Traefik is built and runs with one command ([[SKS-15]]): [[Development]]. Not built: the backup job, the media volume, and HTTPS tried on a real domain. The hosting location, backup target and support model are open: [[SKS-7]].

[TOC]

## Goal

Anyone with a host that runs Docker can operate Shotokai Connect: copy the Compose file, fill in an environment file, run one command.

## Services

| Service | Purpose | Persistent data |
| --- | --- | --- |
| `proxy` | Traefik. Forwards `/api` to the backend and everything else to the frontend, limits request rates, sets the security headers. With `compose.tls.yaml`: HTTPS with automatically renewed certificates | Certificates |
| `web` | nginx with the built frontend as static files | None |
| `api` | Backend; applies database migrations on start, after a database dump | Media volume, separate from the database volume and with a quota |
| `db` | PostgreSQL with pgvector | Database volume |
| `embeddings` | Ollama with the language model BAAI/bge-m3, for the search by meaning. Optional: the application runs without it. Needs about 2 GB of memory and 10 GB of disk | The model |
| `backup` | Planned ([[SKS-18]]): scheduled database dump and media copy, encrypted and sent off-site | None |

Only the proxy is reachable from outside. The database is not published on the host.

The proxy also carries part of the answers of the [[Threat analysis]]: HTTPS only with strict transport security, a limit on requests per address and on body size, a content security policy that forbids inline script, and delivery of uploaded files under headers, or an address of their own, that keep a browser from running them.

Traefik is the proxy (decision of the project owner, 21 December 2026). Its routes are in `deploy/traefik/dynamic.yml`, read by the file provider, so the proxy needs no access to the Docker socket. The frontend has a small container of its own, because Traefik routes and does not serve files.

## Configuration

- All settings come from environment variables, documented in `.env.example`: domain, database password, session secret, SMTP access, upload limits, backup target.
- Secrets are never committed. The environment file stays on the host. The pipeline checks for secrets.
- Images are pinned and containers do not run as root.
- A second Compose file for development starts the database and the backend with reload, and the frontend with the Angular development server.

## Operations

| Topic | Approach |
| --- | --- |
| Start and update | `docker compose pull` and `docker compose up -d`; migrations run on start |
| Images | Built in CI and published to a container registry, tagged with the version |
| Health | The backend exposes a health endpoint; Compose health checks restart failed containers |
| Logs | Containers log to standard output; Docker rotates them |
| Backup | Daily database dump and media copy, kept for a defined period, stored off-site |
| Restore | A written and tested procedure; a backup that was never restored does not count ([[SKS-18]]) |
| Handover | Domain, hosting and mail accounts belong to the club, use a second factor, and two people have access. A runbook covers access, update, backup and restore. An administrator can be created from the server's command line (US-53). |
| Status | An operator page shows the last backup, disk usage and failed mails |
| Encrypted transport | HTTPS only, HTTP redirects to HTTPS ([[Nonfunctional requirements]]) |

## Hosting options

Any small virtual server is enough for a few hundred users. The location matters for data protection: member data, and possibly photos and videos of minors, should stay with a provider in Switzerland or the EU. Decide in [[SKS-7]] and [[SKS-11]].
