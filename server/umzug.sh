#!/bin/bash
# Einmaliger Umzug: von Apache direkt auf dem Server zum Docker-Container aus dem GitHub-Repo.
# Als Benutzer kurm starten. Apache bleibt installiert; klappt etwas nicht, laeuft er weiter.
main() {
set -uo pipefail
REPO=${KURM_REPO:-git@github.com:kamkalian/kurm.de-webseite.git}
SCHLUESSEL=~/.ssh/github-kurm
[ "$(id -un)" = kurm ] || { echo "Bitte als Benutzer kurm starten, ohne sudo."; exit 1; }
echo "Jetzt nach dem Passwort von kurm gefragt:"
sudo -v || exit 1

echo "== Docker und Git installieren (dauert etwas)"
sudo env DEBIAN_FRONTEND=noninteractive NEEDRESTART_MODE=a bash -c 'apt-get -q -o DPkg::Lock::Timeout=300 update && apt-get -y -q -o DPkg::Lock::Timeout=300 install git curl docker.io docker-compose-v2 docker-buildx' >/tmp/kurm-umzug.log 2>&1 \
  || { tail -5 /tmp/kurm-umzug.log; echo "FEHLER: Installation. Die Seite laeuft unveraendert weiter."; exit 1; }
sudo systemctl enable -q --now docker

echo "== Zugang zum GitHub-Repo (nur lesen)"
install -d -m 700 ~/.ssh
[ -s "$SCHLUESSEL" ] || ssh-keygen -q -t ed25519 -N '' -C 'kurm.de Server (nur lesen)' -f "$SCHLUESSEL"
echo 'github.com ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIOMqqnkVzrm0SdG6UOoqKLsabgH5C9okWi0dh2l9GKJl' > ~/.ssh/github-bekannt
export GIT_SSH_COMMAND="ssh -i $SCHLUESSEL -o IdentitiesOnly=yes -o UserKnownHostsFile=~/.ssh/github-bekannt -o StrictHostKeyChecking=yes"
until git ls-remote "$REPO" HEAD >/dev/null 2>&1; do
  echo; echo "Diesen Schluessel bei GitHub eintragen (ohne Schreibrecht):"
  echo "https://github.com/kamkalian/kurm.de-webseite/settings/keys/new"; echo
  cat "$SCHLUESSEL.pub"; echo
  read -rp "Danach hier Enter druecken (Abbruch mit Strg+C): " || exit 1
done
sudo install -d -o kurm -g kurm -m 755 /opt/kurm.de
[ -d /opt/kurm.de/.git ] || git clone -q "$REPO" /opt/kurm.de || { echo "FEHLER: Herunterladen."; exit 1; }
git -C /opt/kurm.de config core.sshCommand "$GIT_SSH_COMMAND"
git -C /opt/kurm.de pull -q --ff-only || { echo "FEHLER: Aktualisieren."; exit 1; }
chmod 755 /opt/kurm.de/server/kurm-update
sudo ln -sfn /opt/kurm.de/server/kurm-update /usr/local/bin/kurm-update

echo "== Container bauen (die alte Seite laeuft noch)"
(cd /opt/kurm.de && sudo docker compose build --pull -q) || { echo "FEHLER: Bauen. Die Seite laeuft unveraendert weiter."; exit 1; }

echo "== Umschalten von Apache auf den Container"
sudo systemctl stop apache2
if ! kurm-update; then
  echo "== Zurueck zu Apache"
  (cd /opt/kurm.de && sudo docker compose down)
  sudo systemctl start apache2 && echo "ALTE-SEITE-LAEUFT-WIEDER"
  exit 1
fi
sudo systemctl disable -q apache2
sudo systemctl disable -q --now certbot.timer
# Alte Apache-Protokolle laufen auch ohne neue Eintraege nach 14 Tagen ab
sudo sed -i -E 's/^(\s*)notifempty$/\1ifempty/' /etc/logrotate.d/apache2
echo; echo "UMZUG-FERTIG"
}
main "$@"
