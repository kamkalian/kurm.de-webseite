# kurm.de

Die Webseite der Familie Kurm als Docker-Container.

| Datei | Inhalt |
|---|---|
| `build.py` | Texte, Stammbaum, Links, Impressum, Datenschutz |
| `statisch/` | Design (`style.css`), Lichtschein (`sonne.js`), Bilder |
| `Caddyfile` | Webserver: HTTPS, Umleitungen, Sicherheitsregeln, Protokolle |
| `server/kurm-update` | Update-Befehl auf dem Server |
| `server/umzug.sh` | einmaliger Umzug von Apache auf Docker |

## Ändern und veröffentlichen

1. Datei ändern (am PC oder direkt auf github.com) und nach GitHub übertragen.
2. Auf dem Server aktualisieren:

   ```
   ssh -t kurm-website kurm-update
   ```

Der Befehl holt den neusten Stand, baut den Container und prüft die Seite. Schlägt etwas fehl, läuft die vorherige Fassung weiter. Er holt auch Updates für den Webserver Caddy, lohnt sich also ab und zu auch ohne eigene Änderung.

## Vorschau am PC

```
docker compose -f compose.vorschau.yml up --build
```

Dann http://localhost:8080 öffnen.

## Gut zu wissen

- Das Repo ist öffentlich: keine Passwörter, Schlüssel oder privaten Dateien hineinlegen.
- Das HTTPS-Zertifikat holt und erneuert Caddy selbst.
- Zugriffsprotokolle werden nach 14 Tagen gelöscht, wie in der Datenschutzerklärung angegeben.
- Auf dem Server liegt das Repo in `/opt/kurm.de`. Dort nichts von Hand ändern, sonst bricht das Update ab.
