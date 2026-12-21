# Frontend image: builds the Angular application and serves it as static files.
# Build from the repository root:
#   docker build -f frontend/Dockerfile .

FROM node:24-alpine AS build
WORKDIR /repo/frontend

# Dependencies first: this layer is rebuilt only when the lock file changes.
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --no-audit --no-fund

# The API client is generated from the contract during the build. The demo data is
# needed because the demo sources are type-checked in every build, so they cannot rot.
COPY api/openapi.json /repo/api/openapi.json
COPY demo/demo-data.json /repo/demo/demo-data.json
COPY frontend/ ./
RUN npm run build


FROM nginxinc/nginx-unprivileged:1.30-alpine
COPY frontend/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /repo/frontend/dist/shotokai-connect/browser /usr/share/nginx/html
EXPOSE 8080
HEALTHCHECK --interval=10s --timeout=3s --retries=5 \
  CMD ["wget", "--quiet", "--spider", "http://127.0.0.1:8080/"]
