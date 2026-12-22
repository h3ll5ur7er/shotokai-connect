---
id: SKS-15
title: Containerize the stack with Docker Compose
type: feature
status: in-progress
priority: high
labels: [infra, m2]
---

Make the application easy to host, as described on [[Architecture/Deployment]]: one Compose file, one environment file, one command.

Done when `docker compose up -d` on a clean host with a domain brings up the application over HTTPS, and the steps are documented.

- [x] Backend image: multi-stage build, runs as non-root, health check
- [x] Frontend build stage; static files served by the reverse proxy
- [x] Compose services `proxy`, `api`, `db` with named volumes
- [ ] Automatic TLS certificates; HTTP redirects to HTTPS
- [x] Database migrations run on start
- [x] `deploy/.env.example` documenting every setting
- [x] Development Compose file with reload
- [ ] CI builds and publishes versioned images
- [ ] Installation and update guide in the wiki
- [ ] Media on their own volume with a total quota

Depends on [[SKS-13]] and [[SKS-14]]. Hosting details come from [[SKS-7]].

Countermeasures from the threat analysis ([[Threat register]]):

- [ ] TH-08: HTTPS only with strict transport security. No personal data or tokens in addresses. Logs hold no bodies and no cookies.
- [ ] TH-10: Rate limits at the proxy per address and in Security per account. Size limits and timeouts.
- [ ] TH-25: The database is not published. Secrets live in the environment file on the host. Backups are encrypted.
- [ ] TH-68: Pinned images, containers that do not run as root, a notice when updates are due.

Progress, 21 December 2026: `docker compose up --build -d` starts Traefik, backend, frontend and PostgreSQL with pgvector; tried end to end through the proxy. Deviations from the items above: the proxy is Traefik, and the frontend is served by a small nginx container behind it; `.env.example` is at the repository root; the development Compose file starts only the database, backend and frontend run on the host with reload. `compose.tls.yaml` adds HTTPS with Let's Encrypt but has not been tried on a real domain ([[SKS-58]]). The proxy limits requests per address and sets a content security policy; strict transport security comes with HTTPS.

22 December 2026: a fifth service, `embeddings`, runs the language model for the search. It is optional, fetches its model on the first start, and needs about 2 GB of memory and 10 GB of disk.
