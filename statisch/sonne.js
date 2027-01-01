/* Die Maus ist die Sonne: Auf den Solarmodulen erscheint ihr Schein dort, wo sie sich spiegelt.
   Koordinaten: x nach rechts, y nach unten, z aus der Hauswand heraus zum Betrachter. */
(() => {
  const dach = document.querySelector(".solardach");
  const schein = dach.querySelector(".schein");
  const verlauf = dach.querySelector("#sonne");
  let sonne = null; // ohne Maus (Handy) steht die Sonne fest oben rechts im Fenster
  let geplant = false;

  const grenze = (wert, von, bis) => Math.min(bis, Math.max(von, wert));

  function zeichne() {
    geplant = false;
    const r = dach.getBoundingClientRect();
    const mx = r.width / 960, my = r.height / 190;   // Bildschirmpixel je SVG-Einheit
    const oben = r.top + 14 * my, hoehe = 124 * my;  // sichtbare Modulfläche
    const tiefe = hoehe * 1.9;                       // so weit ragt das Vordach nach vorne
    const s = sonne || { x: innerWidth * 0.78, y: innerHeight * 0.12 };
    const sz = tiefe + 60;                           // die Sonne steht vor dem Haus

    // Senkrechte auf der Modulfläche und Abstände von Sonne und Auge zu ihr
    const l = Math.hypot(tiefe, hoehe), ny = -tiefe / l, nz = hoehe / l;
    const abstand = (y, z) => (y - oben) * ny + z * nz;
    const hs = abstand(s.y, sz);
    const auge = { x: r.left + r.width / 2, y: innerHeight / 2 };
    const ha = Math.max(abstand(auge.y, 900), 250);
    if (hs <= 0) { schein.style.opacity = 0; return; } // Sonne unter dem Vordach: kein Licht

    // Einfallswinkel = Ausfallswinkel: Auge mit gespiegelter Sonne verbinden
    const t = hs / (hs + ha);
    const px = s.x + (auge.x - s.x) * t;
    const spiegelY = s.y - 2 * hs * ny;
    const py = spiegelY + (auge.y - spiegelY) * t;
    const gy = grenze(py, oben, oben + hoehe);

    // Je flacher das Licht einfällt, desto länger und schwächer wird der Schein
    const dx = px - s.x, dy = gy - s.y;
    const flach = grenze(Math.hypot(dx, dy) / hs, 0, 2.5);
    const winkel = Math.hypot(dx, dy) < 1 ? 0 : Math.atan2(dy, dx) * 180 / Math.PI;
    const breit = 45 + r.width * 0.07, lang = breit * (1 + flach);

    verlauf.setAttribute("gradientTransform",
      `scale(${1 / mx} ${1 / my}) translate(${px - r.left} ${gy - r.top}) rotate(${winkel}) scale(${lang} ${breit})`);
    schein.style.opacity = grenze(hs / 50, 0, 1) * 0.85 / (1 + flach * 0.35);
  }

  function plane() {
    if (!geplant) { geplant = true; requestAnimationFrame(zeichne); }
  }
  function maus(e) {
    if (e.pointerType === "touch") return;
    sonne = { x: e.clientX, y: e.clientY };
    plane();
  }
  addEventListener("pointermove", maus, { passive: true });
  addEventListener("scroll", plane, { passive: true });
  addEventListener("resize", plane);
  addEventListener("load", plane);
  plane();
})();
