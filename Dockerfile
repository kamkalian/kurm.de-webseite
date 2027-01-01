# Schritt 1: Seiten erzeugen
FROM python:3-alpine AS bau
WORKDIR /app
COPY build.py ./
COPY statisch ./statisch
RUN python build.py

# Schritt 2: nur der Webserver und die fertigen Dateien
FROM caddy:2-alpine
COPY Caddyfile /etc/caddy/Caddyfile
COPY --from=bau /app/dist /srv
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --start-interval=1s CMD wget -q -O /dev/null http://127.0.0.1:8081/ || exit 1
