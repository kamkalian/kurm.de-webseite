"""Erzeugt die fertige Webseite in dist/. Texte, Personen und Links hier aendern."""
import hashlib
import shutil
from pathlib import Path

ORDNER = Path(__file__).parent
ZIEL = ORDNER / "dist"
shutil.copytree(ORDNER / "statisch", ZIEL, dirs_exist_ok=True)

def version(datei):
    """Haengt eine Pruefsumme an, damit Browser nach einer Aenderung nicht die alte Datei zeigen."""
    inhalt = (ZIEL / datei).read_bytes()
    return f"{datei}?v={hashlib.sha256(inhalt).hexdigest()[:8]}"

def person(name, datum, bild, voll, klasse=""):
    iso = "-".join(reversed(datum.split(".")))
    k = f"person {klasse}".strip()
    return (f'<figure class="{k}"><img src="bilder/{bild}.jpg" width="300" height="400" alt="{voll}">'
            f'<figcaption><strong>{name}</strong><time datetime="{iso}">{datum}</time></figcaption></figure>')

STAMMBAUM = f"""
<div class="paar ab-1">
{person("Andreas", "16.03.1955", "andreas-sen", "Andreas Kurm senior")}
{person("Anita", "08.09.1958", "anita", "Anita Kurm")}
</div>
<div class="zweig ab-1"></div>
{person("Christian", "25.12.1985", "christian", "Christian Kurm, Sohn von Andreas und Anita", "spalte-1")}
<div class="paar ab-2">
{person("Andreas", "11.01.1984", "andreas-jun", "Andreas Kurm junior, Sohn von Andreas und Anita")}
{person("Anika", "12.02.1984", "anika", "Anika Kurm, Partnerin von Andreas junior")}
</div>
<div class="zweig ab-2"></div>
{person("Anja", "18.11.2010", "anja", "Anja Kurm, Tochter von Andreas junior und Anika", "spalte-2")}
{person("Mara", "05.11.2012", "mara", "Mara Kurm, Tochter von Andreas junior und Anika")}
"""

LINKS = [
    ("Facebook", "Folge uns auf Facebook", "#3b5998", "https://www.facebook.com/FamilieKurm/", '<path d="M14 21v-8h3l.5-3.5H14V7.5c0-1 .5-2 2-2h1.700V2.500S16.300 2.200 15 2.200c-2.800 0-4.500 1.700-4.500 4.700v2.600h-3V13h3v8"/>'),
    ("Instagram", "Fotos zu aktuellen Projekten von Andreas", "#c13584", "https://www.instagram.com/kurm_de", '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4.200"/><path d="M17.300 6.700h.01"/>'),
    ("YouTube", "Videos von Andreas", "#a82400", "https://www.youtube.com/@kurmde", '<rect x="2" y="5" width="20" height="14" rx="4"/><path d="m10 9 5 3-5 3z"/>'),
    ("Kurm Industries", "Entdecke 3D-Druck, Lasergravur und CNC", "", "https://kurm-industries.de/", '<path d="M12 2.500 20.500 7v10L12 21.500 3.500 17V7z"/><path d="M3.500 7 12 11.700 20.500 7M12 11.700v9.800"/>'),
    ("FaWoWa Tools", "Tools für die Fahrradwohnwagen-Szene", "", "https://fawowa-tools.de/", '<path d="M3 16V9a3 3 0 0 1 3-3h9a4 4 0 0 1 4 4v6H3zM19 16h3"/><rect x="6" y="9" width="5" height="3.500"/><circle cx="11" cy="18" r="2.200"/>'),
]
PFEIL = '<svg class="pfeil" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 12h16M13 5l7 7-7 7"/></svg>'

def link(nr, name, text, farbe, url, symbol):
    klasse = "" if farbe else ' class="breit"'
    stil = f"--nr:{nr}" + (f";--farbe:{farbe}" if farbe else "")
    return (f'<li{klasse} style="{stil}"><a href="{url}" rel="noopener"><svg class="symbol" viewBox="0 0 24 24" aria-hidden="true">{symbol}</svg>'
            f'<span class="text"><strong>{name}</strong>{text}</span>{PFEIL}</a></li>')

LINKLISTE = "\n".join(link(nr, *l) for nr, l in enumerate(LINKS))

def solardach(spalten=8, reihen=(14, 70, 138)):
    """Vordach aus Solarmodulen: oben an der Wand schmaler, vorne breiter (Perspektive).
    Den Lichtschein (#sonne) bewegt statisch/sonne.js."""
    oben, unten = reihen[0], reihen[-1]
    def punkt(u, y):  # u = 0..1 von links nach rechts
        rand = 90 * (1 - (y - oben) / (unten - oben)) + 6
        return f"{rand + u * (960 - 2 * rand):.1f} {y:.1f}"
    module, zellen = [], []
    for y0, y1 in zip(reihen, reihen[1:]):
        y0, y1 = y0 + 2, y1 - 2
        for s in range(spalten):
            a, b = (s + .025) / spalten, (s + .975) / spalten
            module.append(f"M{punkt(a, y0)}L{punkt(b, y0)}L{punkt(b, y1)}L{punkt(a, y1)}z")
            for i in (1, 2, 3):
                u = a + (b - a) * i / 4
                zellen.append(f"M{punkt(u, y0)}L{punkt(u, y1)}")
            for i in (1, 2):
                y = y0 + (y1 - y0) * i / 3
                zellen.append(f"M{punkt(a, y)}L{punkt(b, y)}")
    streben = "".join(f"M{x} 146V182M{x} 180L{x + d} 148" for x, d in ((70, 26), (890, -26)))
    return f"""<svg class="solardach" viewBox="0 0 960 190" preserveAspectRatio="none" role="img" aria-label="Vordach aus Solarmodulen">
<defs><linearGradient id="zelle" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4a5d72"/><stop offset="1" stop-color="#35475b"/></linearGradient>
<linearGradient id="schatten" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-opacity=".2"/><stop offset="1" stop-opacity="0"/></linearGradient>
<radialGradient id="sonne" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="1"><stop offset="0" stop-color="#fffaf0"/><stop offset=".18" stop-color="#ffecd2" stop-opacity=".72"/><stop offset=".5" stop-color="#ffd9b0" stop-opacity=".25"/><stop offset="1" stop-color="#ffd9b0" stop-opacity="0"/></radialGradient></defs>
<path fill="url(#schatten)" d="M6 144H954L940 186H20z"/>
<path class="strebe" d="{streben}"/>
<path fill="#c9c3ba" d="M96 {oben}H864L960 {unten}H0z"/>
<path fill="url(#zelle)" d="{"".join(module)}"/>
<path class="zellen" d="{"".join(zellen)}"/>
<path class="schein" fill="url(#sonne)" d="{"".join(module)}"/>
<path fill="#eee9e2" d="M90 8H870V{oben}H90zM0 {unten}H960V145H0z"/>
</svg>"""

def seite(datei, titel, beschreibung, inhalt, kopf=""):
    (ZIEL / datei).write_text(f"""<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">{kopf}
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titel}</title>
<meta name="description" content="{beschreibung}">
<meta name="theme-color" content="#85bff2">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{version("style.css")}">
</head>
<body>
<div class="haus">
<header class="dach"><span class="rohr"></span><a class="logo" href="./"><img src="bilder/logo.png" width="300" height="85" alt="kurm.de – zur Startseite"></a></header>
<div class="waende">
<div class="traufe"></div>
{inhalt}
<footer class="fundament"><a href="impressum.html">Impressum</a><a href="datenschutz.html">Datenschutz</a></footer>
</div>
</div>
<div class="wiese"></div>
</body>
</html>
""", encoding="utf-8", newline="\n")

seite("index.html", "kurm.de | Webseite der Familie Kurm", "Willkommen auf der Webseite der Familie Kurm.", f"""<main>
<section class="etage">
<img class="familienbild" src="bilder/familie.jpg" width="1280" height="427" alt="Gruppenfoto der Familie Kurm mit Hund vor dem Haus">
<div class="willkommen">
<h1>Willkommen auf der Webseite der Familie Kurm!</h1>
<p>Schön, dass du vorbeischaust! Hier siehst du, wer zu unserer Familie gehört. Was wir gerade machen und woran wir basteln, erfährst du über die Links weiter unten.</p>
<p>Liebe Grüße, die Familie Kurm</p>
</div>
</section>
{solardach()}
<section class="etage">
<h2>Unsere Familie</h2>
<div class="stammbaum">{STAMMBAUM}</div>
</section>
<section class="etage links">
<h2>Besuche uns auch hier</h2>
<ul>
{LINKLISTE}
</ul>
</section>
</main>
<script src="{version("sonne.js")}" defer></script>""")

seite("impressum.html", "Impressum | kurm.de", "Impressum der Webseite der Familie Kurm.", """<main class="etage textseite"><article>
<h1>Impressum</h1>
<h2>Angaben gemäß § 5 DDG</h2>
<p>Andreas Kurm<br>Hannah-Arendt-Str. 62<br>50321 Brühl</p>
<h2>Kontakt</h2>
<p>E-Mail: <a href="mailto:kurm_de@kurm.de">kurm_de@kurm.de</a></p>
<h2>Verantwortlich für den Inhalt nach § 18 Abs. 2 MStV</h2>
<p>Andreas Kurm Jr.<br>Hauptstr. 195<br>53842 Troisdorf</p>
<h2>Externe Links</h2>
<p>Diese Seite enthält Links zu Webseiten Dritter, zum Beispiel zu sozialen Netzwerken. Für deren Inhalte ist der jeweilige Anbieter verantwortlich. Rechtswidrige Inhalte waren zum Zeitpunkt der Verlinkung nicht erkennbar. Werden uns Rechtsverletzungen bekannt, entfernen wir die betroffenen Links umgehend.</p>
<h2>Urheberrecht</h2>
<p>Die Inhalte, Fotos und Grafiken auf dieser Seite unterliegen dem deutschen Urheberrecht. Eine Verwendung außerhalb der Grenzen des Urheberrechts braucht unsere schriftliche Zustimmung.</p>
</article></main>""")

seite("datenschutz.html", "Datenschutz | kurm.de", "Datenschutzerklärung der Webseite der Familie Kurm.", """<main class="etage textseite"><article>
<h1>Datenschutzerklärung</h1>
<p>Diese Webseite kommt ohne Cookies, Statistik, Werbung, Kommentare und Benutzerkonten aus. Alle Bilder und Dateien liegen auf unserem eigenen Server. Beim Öffnen der Seite werden keine Inhalte von anderen Anbietern geladen.</p>
<h2>Verantwortlich</h2>
<p>Andreas Kurm, Hannah-Arendt-Str. 62, 50321 Brühl<br>E-Mail: <a href="mailto:kurm_de@kurm.de">kurm_de@kurm.de</a></p>
<h2>Server-Protokolle</h2>
<p>Beim Aufruf der Seite speichert der Webserver automatisch: IP-Adresse, Datum und Uhrzeit, aufgerufene Adresse, Statuscode, übertragene Datenmenge, zuvor besuchte Seite und Browserkennung. Das ist nötig, um die Seite auszuliefern, Fehler zu finden und Angriffe abzuwehren. Rechtsgrundlage ist unser berechtigtes Interesse an einem sicheren Betrieb (Art. 6 Abs. 1 lit. f DSGVO). Die Protokolle werden nach 14 Tagen gelöscht.</p>
<h2>Hosting</h2>
<p>Der Server steht bei der Hetzner Online GmbH, Industriestr. 25, 91710 Gunzenhausen, die für uns als Auftragsverarbeiter tätig ist.</p>
<h2>E-Mail</h2>
<p>Schreibst du uns eine E-Mail, verarbeiten wir deine Angaben, um dir zu antworten (Art. 6 Abs. 1 lit. f DSGVO). Wir löschen sie, sobald sie nicht mehr gebraucht werden. Unsere Postfächer liegen bei der IONOS SE, Elgendorfer Str. 57, 56410 Montabaur.</p>
<h2>Links zu anderen Seiten</h2>
<p>Facebook, Instagram, YouTube und weitere Seiten sind nur verlinkt. Daten gehen erst an diese Anbieter, wenn du einen Link anklickst. Dann gelten deren Datenschutzbestimmungen.</p>
<h2>Deine Rechte</h2>
<p>Du hast das Recht auf Auskunft, Berichtigung, Löschung, Einschränkung der Verarbeitung und Datenübertragbarkeit. <strong>Du kannst der Verarbeitung auf Grundlage berechtigter Interessen jederzeit widersprechen.</strong> Eine E-Mail an uns genügt. Außerdem kannst du dich bei einer Datenschutz-Aufsichtsbehörde beschweren, zum Beispiel bei der Landesbeauftragten für Datenschutz und Informationsfreiheit Nordrhein-Westfalen.</p>
<p>Stand: Dezember 2026</p>
</article></main>""")

# <base> sorgt dafuer, dass Bilder und Stylesheet auch bei alten, tieferen Adressen gefunden werden
seite("404.html", "Seite nicht gefunden | kurm.de", "Diese Seite gibt es nicht mehr.", """<main class="etage textseite"><article>
<h1>Diese Seite gibt es nicht mehr</h1>
<p>Wir haben umgebaut. Den Blog und die alten Projektseiten haben wir dabei abgeschaltet.</p>
<p><a href="/">Zur Startseite der Familie Kurm</a></p>
</article></main>""", '\n<base href="/">')

(ZIEL / "favicon.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><path fill="#96514f" d="M7 5h18l6 10H1z"/><path fill="#a88d74" d="M4 15h24v14H4z"/><path fill="#3a525f" d="M13 29v-7a3 3 0 0 1 6 0v7z"/></svg>\n', encoding="utf-8")
print("fertig")
