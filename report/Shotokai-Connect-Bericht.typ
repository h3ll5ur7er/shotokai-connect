// Shotokai Connect: Projektbericht für Sensei und Vorstand
//
// Übersetzen, vom Wurzelverzeichnis des Repositorys aus:
//   typst compile --root . report/Shotokai-Connect-Bericht.typ
//
// Die Bildschirm-Entwürfe liegen in docs/Mockups und werden von dort eingebunden.
// Gestaltung: stil.typ · Anhänge: anhang.typ · Abbildungen der Anhänge: figures/ (tools/report/figures.py)

#import "stil.typ": *

#set document(title: "Shotokai Connect: Projektbericht", author: autor)
#set text(font: ("Ubuntu Sans", "Inter", "Helvetica Neue", "Arial", "DejaVu Sans"), size: 10.5pt, fill: tinte, lang: "de", region: "CH")
#set par(leading: 0.72em, spacing: 1.05em)
#set page(
  paper: "a4",
  margin: (left: 2.3cm, right: 2.3cm, top: 2.3cm, bottom: 2.4cm),
  footer: context {
    if counter(page).get().first() > 1 {
      set text(size: 8.5pt, fill: grau)
      grid(
        columns: (1fr, auto),
        [Shotokai Connect · Projektbericht · #stand],
        counter(page).display("1"),
      )
    }
  },
)
#show heading.where(level: 1): it => block(above: 0pt, below: 16pt, text(size: 23pt, weight: 700, it.body))
#show heading.where(level: 2): it => block(above: 20pt, below: 9pt, text(size: 13.5pt, weight: 700, fill: akzent, it.body))
#show figure.caption: it => block(width: 100%, above: 2pt, align(left, text(size: 8.5pt, fill: grau, it.body)))
#set figure(gap: 6pt)
#set list(indent: 2pt, body-indent: 8pt, spacing: 0.75em)
#set enum(indent: 2pt, body-indent: 8pt, spacing: 0.75em)

// ---------------------------------------------------------------- Titelseite
#page(fill: akzent, margin: (x: 2.6cm, y: 2.6cm), footer: none)[
  #set text(fill: white)
  #text(size: 9.5pt, weight: 600, tracking: 1.6pt, upper[Projektbericht · Stand der Konzeption])
  #v(3.2cm)
  #text(size: 46pt, weight: 700)[Shotokai \ Connect]
  #v(0.5cm)
  #text(size: 16pt)[Vom Fachkonzept zum Bauplan]
  #v(0.9cm)
  #block(width: 78%)[
    #set text(size: 11.5pt)
    Was in der Konzeptphase entstanden ist, wie die Anwendung aussehen soll und
    welche Entscheide des Vereins jetzt nötig sind, damit gebaut werden kann.
  ]
  #v(1fr)
  #grid(
    columns: (1fr, 1fr),
    gutter: 14pt,
    block(width: 100%, inset: 14pt, radius: 8pt, fill: white.transparentize(88%))[
      #text(size: 9pt, weight: 600, tracking: 1.2pt)[01 #h(4pt) TRAINING] \
      #text(size: 10pt)[Halbjahresplanung · Anwesenheit · Auswertung]
    ],
    block(width: 100%, inset: 14pt, radius: 8pt, fill: white.transparentize(88%))[
      #text(size: 9pt, weight: 600, tracking: 1.2pt)[02 #h(4pt) WISSEN] \
      #text(size: 10pt)[Wiki · Medien · Suche · fachliche Prüfung]
    ],
  )
  #v(1.1cm)
  #set text(size: 10pt)
  Für Sensei und Vorstand des Karatevereins Shotokai \
  #autor · #stand
]

// ---------------------------------------------------------------- Teil 1
#teil("1", "Auf einen Blick")

Das Fachkonzept vom 12. Dezember 2026 beschreibt, was der Verein braucht: eine
gemeinsame Webanwendung für Trainingsplanung und Anwesenheit, dazu ein Wiki für
das Karatewissen der Mitglieder. Dieser Bericht zeigt, was daraus in der
Konzeptphase geworden ist. *Gebaut ist noch nichts.* Entstanden ist der Plan,
nach dem gebaut wird, und eine Liste von Fragen, die nur der Verein beantworten kann.

#v(4pt)
#grid(
  columns: (1fr, 1fr, 1fr, 1fr),
  gutter: 10pt,
  kachel("42", "Anwendungsfälle beschrieben"),
  kachel("13", "Bildschirme entworfen"),
  kachel("48", "Störfälle durchgespielt"),
  kachel("72", "Risiken mit Gegenmassnahme"),
)

== Was erreicht ist

- *Das Fachkonzept ist vollständig erfasst* und in einzelne, prüfbare Anwendungsfälle zerlegt. Widersprüche und Lücken darin sind benannt.
- *Der Bauplan steht in dritter Fassung.* Er wurde zweimal überarbeitet: einmal nach einem Belastungstest mit Störfällen, einmal nachdem jeder wichtige Ablauf Schritt für Schritt durchgespielt und auf Sicherheitsrisiken geprüft war.
- *Die Anwendung hat ein Gesicht.* Dreizehn Entwürfe zeigen, wie Kalender, Anwesenheit, Auswertung und Wiki aussehen sollen. Sie stehen in Teil 3.
- *Die Arbeit ist in Etappen geplant*, mit 61 Aufgaben. Die Etappen stehen in Teil 6.

== Was jetzt vom Verein gebraucht wird

#kasten(
  "Entscheide vor dem ersten Code",
  [
    Vier Bausteine der Anwendung lassen sich noch nicht bauen. Der Grund ist nicht,
    dass sie schwierig wären, sondern dass eine Entscheidung des Vereins fehlt: wer was
    sehen darf, was als Trainingsbesuch zählt, wie lange Daten aufbewahrt werden und
    wer die Anwendung betreut. Diese Fragen liegen auf dem kritischen Pfad, vor jeder
    technischen Frage. Sie stehen mit einem Vorschlag in Teil 4.
  ],
  farbe: gelb, hell: gelb-hell,
)

#v(2pt)
Drei Dinge wären als Nächstes hilfreich:

+ Die Entwürfe in Teil 3 ansehen und sagen, was fehlt oder stört.
+ Die Fragen in Teil 4 an einem Abend mit Gremium, Technischer Kommission und Vorstand klären.
+ In Teil 5 ankreuzen, welche zusätzlichen Ideen den Verein interessieren.

// ---------------------------------------------------------------- Teil 2
#teil("2", "Was entsteht")

Heute plant der Verein die Trainingsleitungen in einer Excel-Tabelle und erfasst
die Anwesenheit mit Google Forms. Shotokai Connect führt beides zusammen: Ein
Trainingstermin verbindet Planung und Anwesenheit. Dazu kommt ein Wiki, in dem
Mitglieder ihr Wissen festhalten und die Technische Kommission grobe fachliche
Fehler prüft, ohne persönliche Sichtweisen zu vereinheitlichen.

#grid(
  columns: (1fr, 1fr),
  gutter: 12pt,
  block(width: 100%, inset: 14pt, radius: 8pt, stroke: 0.8pt + linie)[
    #text(size: 9pt, weight: 600, fill: akzent, tracking: 1.2pt)[01 #h(4pt) TRAINING] \
    #text(size: 12.5pt, weight: 700)[Die erste produktive Version]
    #v(2pt)
    - Halbjahr auf Knopfdruck erzeugen: Montag, Dienstag, Donnerstag, ohne Feiertage
    - Leitung eintragen, freie Termine bleiben sichtbar offen
    - Absagen, verschieben, freiwillige Trainings in den Ferien
    - Anwesenheit am Handy erfassen, Gäste mit Namen
    - Besuche und geleitete Trainings pro Person und Zeitraum
    - Nachvollziehbar, wer was wann geändert hat
  ],
  block(width: 100%, inset: 14pt, radius: 8pt, stroke: 0.8pt + linie)[
    #text(size: 9pt, weight: 600, fill: akzent, tracking: 1.2pt)[02 #h(4pt) WISSEN] \
    #text(size: 12.5pt, weight: 700)[Eigenständig danach]
    #v(2pt)
    - Artikel mit Überschriften, Listen, Tabellen, Bildern und Videos
    - Schlagwörter, bei denen "Mae-Geri" und "Mae Geri" dasselbe sind
    - Suche über Titel, Text und Schlagwörter
    - Neue Artikel sind sofort sichtbar und als ungeprüft markiert
    - Die TK gibt frei oder gibt mit Begründung zurück
    - Jede Änderung ist eine neue Version, die geprüfte Fassung bleibt
  ],
)

== Was bewusst später kommt

Erinnerungen, Kalender-Einladungen für Leitende, Abgleich mit ClubDesk,
Stellvertretung, Exporte und die Jugendtrainings sind im Fachkonzept als spätere
Ausbaustufen genannt. Der Bauplan hält die Tür dafür offen, gebaut werden sie
nach den beiden Kernmodulen.

== Leitbild

Ruhig, übersichtlich, am Handy nutzbar. Die Anwendung soll den Vereinsalltag
erleichtern und keine zusätzliche Administration erzeugen. Der Prüfstein ist die
Anwesenheit: Sie muss nach dem Training in der Halle in einer Minute erfasst sein.

// ---------------------------------------------------------------- Teil 3
#teil("3", "So soll es aussehen")

Die folgenden Bilder sind Entwürfe, keine Software. Namen, Zeiten, Orte und Zahlen
sind erfunden. Sie sollen zeigen, wie sich die Anwendung anfühlt, und Widerspruch
auslösen, solange Änderungen noch nichts kosten.

== Am Handy: der Weg einer Trainingsleitung

#grid(
  columns: (1fr, 1fr, 1fr),
  gutter: 14pt,
  bild("/docs/Mockups/02-start.svg", [*Start.* Das heutige Training mit dem einen Knopf, auf den es ankommt. Darunter die eigenen Termine und Trainings ohne Leitung.]),
  bild("/docs/Mockups/03-kalender-liste.svg", [*Kalender.* Offen, besetzt, durchgeführt, abgesagt: jeder Zustand hat eine eigene Form, nicht nur eine eigene Farbe.]),
  bild("/docs/Mockups/05-anwesenheit.svg", [*Anwesenheit.* Mitglieder antippen, Gäste eintippen, speichern. Hier ohne Empfang: Die Einträge warten und gehen später von selbst hinaus.]),
)

#pagebreak()
== Am Handy: Auswertung und Wiki

#grid(
  columns: (1fr, 1fr, 1fr),
  gutter: 14pt,
  bild("/docs/Mockups/06-auswertung.svg", [*Auswertung.* Besuche und geleitete Trainings pro Person. Abgesagte Trainings zählen nicht, Ausgetretene bleiben in alten Zeiträumen sichtbar.]),
  bild("/docs/Mockups/09-wiki-suche.svg", [*Suche.* Ein Begriff, mehrere Schreibweisen. Passende Schlagwörter stehen über den Textstellen.]),
  bild("/docs/Mockups/10-wiki-artikel.svg", [*Artikel.* Geprüft oder ungeprüft steht ruhig beim Titel. Wartet eine neuere Fassung auf Prüfung, weist ein Hinweis darauf hin.]),
)

== Was die Entwürfe gezeigt haben

Beim Zeichnen sind zehn blinde Flecken aufgefallen. Drei davon gehen den Verein an:

- *Welche Fassung sieht man zuerst?* Der Entwurf zeigt die geprüfte Fassung mit einem Hinweis auf die neuere. Das Fachkonzept lässt beides zu.
- *"Veröffentlicht" passt nicht.* Alle Artikel sind vereinsintern sichtbar, auch ungeprüfte. Die Entwürfe sagen deshalb "Geprüft" und "Ungeprüft".
- *Der Grund einer Absage ist für alle Mitglieder sichtbar.* Wer ihn eintippt, muss das wissen.

#pagebreak()
== Am Computer: planen

#bild("/docs/Mockups/08-halbjahr-planen.svg", [*Halbjahr planen.* Die Vorschau zeigt vor dem Speichern, was entsteht, was ausgelassen wird und warum. Ferientermine bleiben freiwillig.], breite: 92%)

#v(6pt)
#bild("/docs/Mockups/07-kalender-monat.svg", [*Monat besetzen.* Rechts die Zuordnung für den gewählten Termin. Die Spalte "geplant" zeigt, wie die Leitungen im Halbjahr verteilt sind: eine Idee, die im Fachkonzept nicht steht.], breite: 92%)

#pagebreak()
== Am Computer: schreiben und prüfen

#bild("/docs/Mockups/11-wiki-editor.svg", [*Artikel bearbeiten.* Wer einen geprüften Artikel ändert, erzeugt eine neue, ungeprüfte Version. Die geprüfte bleibt für alle sichtbar.], breite: 92%)

#v(6pt)
#bild("/docs/Mockups/12-wiki-pruefung.svg", [*Prüfung durch die TK.* Links, was wartet und seit wann. In der Mitte der Vergleich mit der geprüften Fassung. Der Grundsatz der Prüfung steht direkt beim Entscheid.], breite: 92%)

// ---------------------------------------------------------------- Teil 4
#teil("4", "Was der Verein entscheiden muss")

Das Fachkonzept nennt acht offene Themen. Beim Ausarbeiten sind weitere Fragen
dazugekommen, und an zwei Stellen widerspricht sich das Fachkonzept. Die folgenden
Fragen blockieren den Bau. Zu jeder steht ein Vorschlag. Er ist eine Empfehlung und
keine Vorgabe; entschieden ist noch nichts.

== Für das Gremium der Trainingsleitenden

#fragen(
  [Sehen alle Mitglieder, wer ein Training leitet?], [Das Fachkonzept sagt einmal ja, einmal nein. Davon hängt ab, wie Kalender und Startseite aussehen.], [Ja, alle sehen die Leitung.],
  [Dürfen sich Trainingsleitende selbst für offene Trainings eintragen?], [Sonst läuft jede Besetzung über das Gremium.], [Ja, mit Protokoll.],
  [Wer darf die Anwesenheit erfassen und korrigieren?], [Darf es nur die eine Leitung, wird früher oder später ein Login weitergegeben, und das Protokoll ist nichts mehr wert.], [Alle Leitenden und Assistenzen.],
  [Wann gilt ein Training als durchgeführt?], [Nur durchgeführte Trainings zählen in der Auswertung.], [Sobald die Anwesenheit erfasst ist.],
  [Zeiten, Orte, Feiertage und Schulferien], [Daraus wird das Halbjahr erzeugt.], [Liste vom Gremium.],
  [Gibt es in den Hallen Handy-Empfang oder WLAN?], [Bestimmt, wie viel Aufwand die Erfassung ohne Verbindung braucht.], [Wir messen es vor Ort.],
)

== Für den Vorstand

#fragen(
  [Wer sieht die Auswertung pro Person?], [Anwesenheit ist ein persönliches Datum.], [Das Gremium alles, jedes Mitglied die eigenen Zahlen.],
  [Zählt das Leiten zusätzlich als Besuch?], [Das Fachkonzept sagt nein und fragt an anderer Stelle doch danach.], [Nein, wie im Fachkonzept.],
  [Wie lange werden Anwesenheiten aufbewahrt, und was geschieht beim Austritt?], [Das Datenschutzgesetz verlangt Fristen. Alte Auswertungen sollen trotzdem stimmen.], [Fristen festlegen; Ausgetretene sperren, nicht löschen.],
  [Fotos und Videos: Grenzen, Einwilligung, Minderjährige], [Der einzige Ort, an dem fremdes Material in die Anwendung kommt.], [Kurze Clips hochladen, lange Videos verlinken; Einwilligung bestätigen.],
  [Wer betreut die Anwendung, und wem gehören die Konten?], [Sie muss den Freiwilligen überleben, der sie eingerichtet hat.], [Domain, Server und Mail gehören dem Verein; zwei Personen haben Zugang.],
  [Teilen sich Familien eine E-Mail-Adresse?], [Die Anmeldung geht bisher von einer Adresse pro Person aus.], [Bitte prüfen.],
  [Sollen die bisherigen Excel- und Formulardaten übernommen werden?], [Bestimmt den Aufwand für den Start.], [Mitglieder ja, alte Anwesenheiten nach Bedarf.],
)

== Für die Technische Kommission

#fragen(
  [Dürfen alle Mitglieder fremde Artikel ändern?], [Gemeinsame Weiterentwicklung ist gewünscht, die Regeln dazu fehlen.], [Ja; jede Änderung ist eine neue Version zur Prüfung.],
  [Darf ein TK-Mitglied die eigene Fassung freigeben?], [Sonst wird die Freigabe im Streitfall zur Waffe.], [Nein, eine zweite Person gibt frei.],
  [Welche Fassung sieht man zuerst: die geprüfte oder die neueste?], [Bestimmt, worauf sich Lesende verlassen.], [Die geprüfte, mit Hinweis auf die neuere.],
  [Wer darf löschen, wiederherstellen und im Notfall sperren?], [Für den Fall, dass etwas Unzulässiges gepostet wird.], [TK und Administration, mit Begründung.],
  [Sind neue Artikel schon beim Schreiben sichtbar?], [Manche schreiben nicht gern unter Beobachtung.], [Erst nach dem ersten Speichern.],
)

#v(6pt)
#kasten(
  "Ein Abend genügt",
  [
    Die meisten Fragen lassen sich in einer Sitzung klären, wenn Gremium, TK und
    Vorstand am Tisch sind. Die Entwürfe aus Teil 3 helfen dabei: An einem Bild
    entscheidet es sich leichter als an einer Tabelle.
  ],
)

// ---------------------------------------------------------------- Teil 5
#teil("5", "Ideen über das Fachkonzept hinaus")

Beim Ausarbeiten sind 29 Ideen entstanden, die im Fachkonzept nicht stehen. Keine
davon ist zugesagt. Die folgenden neun scheinen uns am nützlichsten. Bitte
ankreuzen, was den Verein interessiert.

#table(
  columns: (auto, 2.2fr, 4fr, auto),
  inset: (x: 6pt, y: 8pt),
  align: (center + horizon, left + top, left + top, left + top),
  stroke: (x, y) => (bottom: 0.6pt + linie),
  table.header(
    [],
    text(size: 8.5pt, weight: 600, fill: grau, tracking: 0.6pt, upper[Idee]),
    text(size: 8.5pt, weight: 600, fill: grau, tracking: 0.6pt, upper[Nutzen]),
    text(size: 8.5pt, weight: 600, fill: grau, tracking: 0.6pt, upper[Aufwand]),
  ),
  box(width: 10pt, height: 10pt, radius: 2pt, stroke: 0.8pt + grau), [*Persönliche Startseite*], [Mein heutiges Training, meine Termine, offene Trainings. Im Entwurf bereits gezeichnet.], [klein],
  box(width: 10pt, height: 10pt, radius: 2pt, stroke: 0.8pt + grau), [*Erfassen ohne Empfang*], [Die Anwesenheit lässt sich auch im Untergeschoss erfassen und wird später gesendet.], [mittel],
  box(width: 10pt, height: 10pt, radius: 2pt, stroke: 0.8pt + grau), [*Meldung bei Absage*], [Fällt ein Training am selben Tag aus, erfahren es die Mitglieder.], [mittel],
  box(width: 10pt, height: 10pt, radius: 2pt, stroke: 0.8pt + grau), [*Trainingsnotiz*], [Die Leitung hält in zwei Zeilen fest, was trainiert wurde, und verlinkt Wiki-Artikel.], [klein],
  box(width: 10pt, height: 10pt, radius: 2pt, stroke: 0.8pt + grau), [*Verteilung der Leitungen*], [Geplante und geleitete Trainings pro Person nebeneinander, schon beim Planen.], [klein],
  box(width: 10pt, height: 10pt, radius: 2pt, stroke: 0.8pt + grau), [*Kalender-Abo*], [Alle Trainings samt Absagen im eigenen Kalender.], [klein],
  box(width: 10pt, height: 10pt, radius: 2pt, stroke: 0.8pt + grau), [*Vom Gast zum Mitglied*], [Die Schnuppertrainings einer Person gehen beim Eintritt nicht verloren.], [klein],
  box(width: 10pt, height: 10pt, radius: 2pt, stroke: 0.8pt + grau), [*Begriffs-Glossar*], [Japanische Begriffe mit Schreibweisen und Bedeutung, in Artikeln automatisch verlinkt.], [mittel],
  box(width: 10pt, height: 10pt, radius: 2pt, stroke: 0.8pt + grau), [*Einwilligung Foto und Video*], [Pro Mitglied vermerkt, ob Aufnahmen verwendet werden dürfen.], [klein],
)

== Wovon wir abraten

- *Gesundheitsangaben und Notfallkontakte.* Besonders schützenswerte Daten, für die ein selbst betriebenes Vereinswerkzeug nicht der richtige Ort ist.
- *Chat oder Forum.* Dafür hat der Verein schon Kanäle; es würde dem Wiki die Aufmerksamkeit nehmen.
- *Beiträge und Zahlungen.* Das ist die Aufgabe von ClubDesk.
- *Ranglisten der Anwesenheit.* Passen weder zum Zweck der Daten noch zum Leitbild.

// ---------------------------------------------------------------- Teil 6
#teil("6", "Wie belastbar der Plan ist")

Niemand kann vorhersagen, was einer Anwendung in einem Verein zustossen wird. Wir
haben deshalb nicht Wahrscheinlichkeiten geschätzt, sondern Störfälle gesammelt,
auch unwahrscheinliche, und bei jedem gefragt: Was bleibt dann vom Bauplan übrig?

#grid(
  columns: (1fr, 1fr),
  gutter: 12pt,
  block(width: 100%, inset: 13pt, radius: 8pt, fill: papier)[
    #text(weight: 700)[Beispiele für Störfälle]
    #v(-2pt)
    - In der Halle gibt es keinen Empfang.
    - Leitende erfassen die Anwesenheit wochenlang nicht.
    - Die Gemeinde vergibt die Halle anders.
    - Ein Mitglied verlangt die Löschung seiner Daten.
    - Zwei erfahrene Mitglieder streiten über einen Artikel.
    - Die Person, die den Server betreut, zieht weg.
  ],
  block(width: 100%, inset: 13pt, radius: 8pt, fill: papier)[
    #text(weight: 700)[Das Ergebnis]
    #v(-2pt)
    Der Bauplan wurde an 28 Störfällen geschärft. Danach haben wir ihn mit 20
    weiteren geprüft, die jemand ohne Kenntnis des Bauplans formuliert hat. Davon übersteht

    #grid(
      columns: (auto, 1fr),
      column-gutter: 10pt,
      row-gutter: 9pt,
      align: (right + horizon, left + horizon),
      text(size: 19pt, weight: 700, fill: akzent)[17 von 20], [der überarbeitete Plan],
      text(size: 19pt, weight: 700, fill: grau)[9 von 20], [der erste Entwurf],
    )
  ],
)

Zur Einordnung: Neun der zwanzig Prüffälle glichen Fällen, an denen der Plan schon
geschärft worden war. Bei den elf wirklich neuen ist der Vorsprung kleiner, acht
gegen sechs. Und die Bewertung stammt von derselben Person, die den Plan entworfen
hat. Eine zweite Meinung steht noch aus.

== Drei Schwachstellen, die offen sind

Diese drei Fälle übersteht auch der überarbeitete Plan nicht. Alle drei warten auf
eine Entscheidung aus Teil 4.

- *Familien mit gemeinsamer E-Mail-Adresse.* Die Anmeldung rechnet mit einer Adresse pro Person.
- *Qualifikation der Leitenden.* Fragt eine Versicherung oder ein Förderprogramm, ob eine Leitung am Trainingstag anerkannt war, weiss es die Anwendung nicht.
- *Geteilte Logins.* Technisch nicht zu verhindern. Am besten wirkt, dass alle Berechtigten vor Ort erfassen dürfen.

== Was nur der Verein verhindern kann

Die Sicherheitsprüfung hat 72 Risiken ergeben, jedes mit einer Gegenmassnahme im
Plan. Die heikelsten sind keine technischen. Die Anwendung kann sie sichtbar
machen, verhindern kann sie nur der Verein:

#grid(
  columns: (1fr, 1fr),
  gutter: 10pt,
  kasten("Anwesenheit, die nie stimmte", [Listen, die Wochen später aus dem Gedächtnis entstehen. Die Anwendung zeigt, wer wann erfasst hat. Das Fachkonzept hat das Mittel dagegen schon gewählt: Alle Mitglieder können die Listen lesen.]),
  kasten("Konten, die niemand sperrt", [Wer austritt, behält den Zugang, bis jemand ihn entzieht. Die Verwaltung zeigt deshalb, wer welche Rollen hat und wann sich jemand zuletzt angemeldet hat.]),
)

// ---------------------------------------------------------------- Teil 7
#teil("7", "Fahrplan")

Termine sind bewusst noch keine genannt. Sie lassen sich erst schätzen, wenn die
Entscheide aus Teil 4 vorliegen. Fest steht die Reihenfolge.

#let etappe(kuerzel, titel, inhalt, jetzt: false) = block(
  width: 100%, height: 4.3cm, inset: 10pt, radius: 8pt,
  fill: if jetzt { akzent } else { papier },
  [
    #set text(fill: if jetzt { white } else { tinte })
    #text(size: 9pt, weight: 600, tracking: 1pt, kuerzel) \
    #text(size: 11pt, weight: 700, titel)
    #v(-3pt)
    #text(size: 8.5pt, inhalt)
  ],
)

#grid(
  columns: (1fr, 1fr, 1fr, 1fr, 1fr),
  gutter: 8pt,
  etappe("JETZT", "Konzept", [Abläufe, Bauplan, Risiken und Entwürfe liegen vor.], jetzt: true),
  etappe("M0", "Offenes klären", [Sieben kurze Versuche, etwa zu Empfang, Anmeldung und Betrieb.]),
  etappe("M1", "Prototyp", [Alle Bildschirme zum Klicken, mit erfundenen Daten. Der Verein probiert aus.]),
  etappe("M2", "Echtbetrieb", [Zuerst das Training, das Excel und Formular ablöst. Danach das Wiki.]),
  etappe("M3", "Ausbau", [Erinnerungen, Kalender, ClubDesk und Ideen aus Teil 5.]),
)

== Wo der Verein gefragt ist

#table(
  columns: (auto, 1fr),
  inset: (x: 6pt, y: 8pt),
  stroke: (x, y) => (bottom: 0.6pt + linie),
  [*Jetzt*], [Entwürfe ansehen, die Fragen aus Teil 4 klären, Ideen aus Teil 5 auswählen.],
  [*M0*], [Zwei Personen benennen, die Zugang zu Domain, Server und Mail haben. Einmal messen, ob es in den Hallen Empfang gibt.],
  [*M1*], [Trainingsleitende erfassen ein echtes Training im Prototyp, in der Halle, am eigenen Handy. Zwei Mitglieder schreiben einen Artikel, die TK prüft ihn.],
  [*M2*], [Abnahme anhand der acht Szenarien aus dem Fachkonzept. Danach wird das laufende Halbjahr in der Anwendung geplant.],
)

#v(8pt)
#kasten(
  "Nächste Schritte",
  [
    + Rückmeldung zu den Entwürfen in Teil 3.
    + Ein Abend für die Fragen in Teil 4.
    + Auswahl der Ideen in Teil 5.
    + Danach beginnt die Etappe M0.

    Die Anhänge A bis E zeigen die technische Arbeit hinter diesem Bericht: den
    Bauplan, den Belastungstest, die Einschätzung der Bausteine, die durchgespielten
    Abläufe und die Sicherheitsanalyse.
  ],
)

#include "anhang.typ"
