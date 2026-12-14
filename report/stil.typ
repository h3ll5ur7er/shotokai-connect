// Gestaltung und Bausteine des Berichts. Wird von Bericht und Anhang eingebunden.

#let autor = "Emanuel Knecht"
#let stand = "13. Dezember 2026"

// ---------------------------------------------------------------- Farben
#let akzent = rgb("#1F4E5F")
#let akzent-hell = rgb("#E3EEF1")
#let tinte = rgb("#1F2328")
#let grau = rgb("#6B7280")
#let linie = rgb("#E4E1DB")
#let papier = rgb("#F6F4F0")
#let gelb = rgb("#9A6410")
#let gelb-hell = rgb("#FBF1DC")
#let gruen = rgb("#2F7D4F")
#let gruen-hell = rgb("#E3F1E8")

// ---------------------------------------------------------------- Bausteine
#let teil(nr, titel, marke: "Teil") = {
  pagebreak(weak: true)
  block(below: 8pt, text(size: 9pt, weight: 600, fill: akzent, tracking: 1.2pt, upper[#marke #nr]))
  heading(level: 1, titel)
}

#let kachel(zahl, beschrieb) = block(
  width: 100%, height: 2.55cm, inset: (x: 12pt, y: 12pt), radius: 8pt, fill: papier,
  [
    #text(size: 24pt, weight: 700, fill: akzent, zahl) \
    #text(size: 9pt, fill: grau, beschrieb)
  ],
)

#let kasten(titel, inhalt, farbe: akzent, hell: akzent-hell) = block(
  width: 100%, inset: 13pt, radius: 8pt, fill: hell,
  [
    #text(weight: 700, fill: farbe, titel)
    #v(-3pt)
    #inhalt
  ],
)

#let bild(pfad, legende, breite: 100%) = figure(image(pfad, width: breite), caption: legende)

// Tabelle mit Fragen: Frage, warum sie zählt, Vorschlag
#let fragen(..zeilen) = table(
  columns: (2.5fr, 3fr, 2.6fr),
  inset: (x: 6pt, y: 8pt),
  align: left + top,
  stroke: (x, y) => (bottom: 0.6pt + linie),
  table.header(
    text(size: 8.5pt, weight: 600, fill: grau, tracking: 0.6pt, upper[Frage]),
    text(size: 8.5pt, weight: 600, fill: grau, tracking: 0.6pt, upper[Warum sie zählt]),
    text(size: 8.5pt, weight: 600, fill: grau, tracking: 0.6pt, upper[Vorschlag]),
  ),
  ..zeilen,
)

#let schicht(name, teile, hell: false) = block(
  width: 100%, inset: (x: 11pt, y: 8pt), radius: 6pt,
  fill: if hell { akzent-hell } else { papier },
  grid(
    columns: (3.4cm, 1fr),
    text(size: 9.5pt, weight: 700, fill: akzent, name),
    text(size: 9.5pt, teile),
  ),
)

// Kleines Etikett für den Namen eines Bausteins
#let baustein(name) = box(inset: (x: 6pt, y: 3pt), radius: 4pt, fill: white, stroke: 0.6pt + linie, text(size: 8.5pt, name))

// Eine Schicht oder ein Feld mit Bausteinen darin
#let ebene(titel, zusatz, farbe: papier, hoehe: auto, ..namen) = block(
  width: 100%, height: hoehe, inset: 10pt, radius: 6pt, fill: farbe,
  {
    text(size: 10pt, weight: 700, fill: akzent, titel)
    h(6pt)
    text(size: 8.5pt, fill: grau, zusatz)
    v(-1pt)
    set par(leading: 1em)
    namen.pos().map(baustein).join(h(5pt))
  },
)

// Tabelle im Stil des Berichts: Spaltenbreiten, Kopfzeile, dann die Zellen
#let tab(spalten, kopfzeile, ..zellen, groesse: 9pt) = {
  set text(size: groesse)
  table(
    columns: spalten,
    inset: (x: 5pt, y: 5pt),
    align: left + top,
    stroke: (x, y) => (bottom: 0.6pt + linie),
    table.header(..kopfzeile.map(k => text(size: 8pt, weight: 600, fill: grau, tracking: 0.6pt, upper(k)))),
    ..zellen,
  )
}

#let rot = rgb("#B4483B")
#let punkt = box(baseline: -1pt, circle(radius: 2.3pt, fill: akzent))
#let urteil(b) = if b { text(fill: gruen, weight: 600)[übersteht] } else { text(fill: rot, weight: 600)[scheitert] }
