#!/bin/bash
# Prueft den Container am PC: Seiten, Umleitungen, HTTPS, Protokoll samt Loeschung.
cd "$(dirname "$0")/.." || exit 1
export MSYS_NO_PATHCONV=1
N=kurm-test; F=0
ok() { if [ "$2" = "$3" ]; then echo "OK   $1"; else echo "FEHLER $1: '$2' statt '$3'"; F=1; fi; }
docker build -q -t $N . >/dev/null || exit 1
docker rm -f $N >/dev/null 2>&1
docker run -d --name $N --read-only --tmpfs /config --tmpfs /tmp --tmpfs /data --tmpfs /var/log/caddy --cap-drop ALL --cap-add NET_BIND_SERVICE --security-opt no-new-privileges \
  -e KURM_OPTIONEN=local_certs -e KURM_LOGWECHSEL="roll_interval 5s" -p 127.0.0.1:18443:443 -p 127.0.0.1:18080:80 $N >/dev/null || exit 1
trap 'docker rm -f $N >/dev/null' EXIT
c() { curl -sk --max-time 5 --connect-to ::127.0.0.1:18443 "$@"; }
for i in $(seq 1 30); do c -o /dev/null https://www.kurm.de/ && break; sleep 1; done
W=https://www.kurm.de
for p in / /index.html /impressum.html /datenschutz.html /style.css /sonne.js /favicon.svg /bilder/familie.jpg; do ok "$p" "$(c -o /dev/null -w '%{http_code}' $W$p)" 200; done
ok 404 "$(c -o /dev/null -w '%{http_code}' $W/wp-login.php)" 404
ok 404-Text "$(c $W/blog/alt | grep -c 'nicht mehr</h1>')" 1
for u in "/familie/ /" "/familie /" "/impressum/ /impressum.html" "/datenschutzerklaerung/ /datenschutz.html"; do set -- $u; ok "Umleitung $1" "$(c -o /dev/null -w '%{http_code} %header{location}' $W$1)" "301 $2"; done
ok "ohne www" "$(c -o /dev/null -w '%{http_code} %{redirect_url}' https://kurm.de/a)" "301 $W/a"
ok "http" "$(curl -s -o /dev/null -w '%{redirect_url}' --connect-to ::127.0.0.1:18080 http://www.kurm.de/)" "$W/"
K=$(c -D - -o /dev/null $W/); for h in "script-src 'self'" max-age=15552000 nosniff strict-origin no-cache; do ok "Kopf $h" "$(grep -c -- "$h" <<<"$K")" 1; done
ok "kein Server-Kopf" "$(grep -ci '^server:' <<<"$K")" 0
c -o /dev/null -e https://beispiel.de/ -A Testbrowser -H 'Accept-Language: xx' -H 'Cookie: geheim=1' $W/impressum.html
L=$(docker exec $N sh -c 'cat /var/log/caddy/*.log')
ok "Protokoll Browser/Herkunft" "$(grep -c 'beispiel.de.*Testbrowser\|Testbrowser.*beispiel.de' <<<"$L")" 1
ok "Protokoll ohne Cookie/Sprache" "$(grep -c 'geheim\|Accept-Language' <<<"$L")" 0
echo "$L" | grep Testbrowser | head -1
sleep 6; c -o /dev/null $W/; sleep 1
docker exec $N ls /var/log/caddy; ok "Protokoll wird gewechselt" "$([ "$(docker exec $N ls /var/log/caddy | wc -l)" -ge 2 ] && echo ja)" ja
ok "Zustand" "$(docker inspect -f '{{.State.Health.Status}}' $N)" healthy
docker run --rm $N caddy validate --config /etc/caddy/Caddyfile 2>&1 | grep -i 'valid\|error'
docker logs $N 2>&1 | grep '"level":"\(error\|warn\)"' | head
exit $F
