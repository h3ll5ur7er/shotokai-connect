---
id: SKS-15
title: Containerize the stack with Docker Compose
type: feature
status: todo
priority: high
labels: [infra, m2]
---

Make the application easy to host, as described on [[Architecture/Deployment]]: one Compose file, one environment file, one command.

Done when `docker compose up -d` on a clean host with a domain brings up the application over HTTPS, and the steps are documented.

- [ ] Backend image: multi-stage build, runs as non-root, health check
- [ ] Frontend build stage; static files served by the reverse proxy
- [ ] Compose services `proxy`, `api`, `db` with named volumes
- [ ] Automatic TLS certificates; HTTP redirects to HTTPS
- [ ] Database migrations run on start
- [ ] `deploy/.env.example` documenting every setting
- [ ] Development Compose file with reload
- [ ] CI builds and publishes versioned images
- [ ] Installation and update guide in the wiki
- [ ] Media on their own volume with a total quota

Depends on [[SKS-13]] and [[SKS-14]]. Hosting details come from [[SKS-7]].

Countermeasures from the threat analysis ([[Threat register]]):

- [ ] TH-08: HTTPS only with strict transport security. No personal data or tokens in addresses. Logs hold no bodies and no cookies.
- [ ] TH-10: Rate limits at the proxy per address and in Security per account. Size limits and timeouts.
- [ ] TH-25: The database is not published. Secrets live in the environment file on the host. Backups are encrypted.
- [ ] TH-68: Pinned images, containers that do not run as root, a notice when updates are due.
