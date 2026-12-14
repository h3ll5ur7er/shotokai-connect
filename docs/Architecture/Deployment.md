# Deployment

> [!IMPORTANT]
> Proposal. The hosting location, backup target and support model are open: [[SKS-7]]. The setup is built in [[SKS-15]] and [[SKS-18]].

[TOC]

## Goal

Anyone with a host that runs Docker can operate Shotokai Connect: copy the Compose file, fill in an environment file, run one command.

## Services

| Service | Purpose | Persistent data |
| --- | --- | --- |
| `proxy` | Terminates TLS with automatically renewed certificates, serves the built frontend, forwards `/api` to the backend | Certificates |
| `api` | Backend; applies database migrations on start, after a database dump | Media volume, separate from the database volume and with a quota |
| `db` | PostgreSQL | Database volume |
| `backup` | Scheduled database dump and media copy, encrypted and sent off-site | None |

Only the proxy is reachable from outside. The database is not published on the host.

The proxy also carries part of the answers of the [[Threat analysis]]: HTTPS only with strict transport security, a limit on requests per address and on body size, a content security policy that forbids inline script, and delivery of uploaded files under headers, or an address of their own, that keep a browser from running them.

The frontend is built in a multi-stage image and served as static files by the proxy; it needs no runtime container of its own. Caddy is proposed as the proxy because it obtains and renews certificates without extra setup.

## Configuration

- All settings come from environment variables, documented in `deploy/.env.example`: domain, database password, session secret, SMTP access, upload limits, backup target.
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
