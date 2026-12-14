// Anhänge des Projektberichts. Wird von Shotokai-Connect-Bericht.typ eingebunden.
#import "stil.typ": *

// ================================================================ Übersicht
#teil("", "Die Arbeit hinter dem Plan", marke: "Anhänge")

Die folgenden Anhänge sind für alle, die es genauer wissen wollen. Sie zeigen, wie
der Bauplan entstanden ist und womit er geprüft wurde. Für die Entscheide in Teil 4
braucht man sie nicht.

#tab(
  (auto, 2.2fr, 3fr, 2.2fr),
  ("", "Anhang", "Frage", "Methode"),
  [*A*], [Software-Architektur], [Wie ist die Anwendung gegliedert, und warum so?], [Gliederung nach Veränderlichkeit (IDesign, Juval Löwy)],
  [*B*], [Belastungstest], [Was bleibt vom Plan, wenn Unvorhergesehenes eintritt?], [Residualitätstheorie (Barry O'Reilly)],
  [*C*], [Einschätzung der Bausteine], [Was ist verstanden, was muss man ausprobieren, wo fehlt ein Entscheid?], [Cynefin (Dave Snowden)],
  [*D*], [Aufrufketten], [Trägt der Plan die wichtigen Abläufe, Schritt für Schritt?], [Call Chains (IDesign)],
  [*E*], [Sicherheitsanalyse], [Was kann an jedem Schritt schiefgehen?], [STRIDE],
  groesse: 9.5pt,
)

== Der Bauplan in einem Bild

Die Anwendung ist nicht nach den beiden Modulen gegliedert, sondern nach dem, was
sich voraussichtlich ändern wird. Berechtigungen, Zählregeln, Benachrichtigungen und
Aufbewahrung haben je einen eigenen Platz. Ändert der Verein später seine Meinung,
bleibt die Änderung dort.

#stack(
  spacing: 5pt,
  schicht("Oberflächen", [Webanwendung für Handy und Computer · zeitgesteuerte Aufgaben]),
  schicht("Abläufe", [Mitglieder · Training · Anwesenheit · Wissen · Benachrichtigung]),
  schicht("Regeln", [Planung des Halbjahrs · Zählen · Inhalte prüfen und vergleichen · Aufbewahrung]),
  schicht("Daten", [Personen · Trainings · Artikel · Medien · Suche · Nachrichten]),
  schicht("Für alle Schichten", [Berechtigungen und Anmeldung · Änderungsprotokoll · Ereignisse], hell: true),
)

== Die Konzeptphase in Zahlen

#grid(
  columns: (1fr, 1fr, 1fr),
  gutter: 10pt,
  kachel("18", "Stellen, an denen Änderungen zu erwarten sind"),
  kachel("21", "Bausteine im Bauplan, jeder mit einer Aufgabe"),
  kachel("162", "Schritte in zehn durchgespielten Abläufen"),
  kachel("3", "Fassungen des Bauplans"),
  kachel("61", "Aufgaben in sechs Etappen"),
  kachel("0", "Zeilen Code, bis die Entscheide vorliegen"),
)

#v(4pt)
#text(size: 9pt, fill: grau)[
  Die Namen der Bausteine sind englisch, weil sie so im Programmcode stehen werden.
  Die vollständige Dokumentation liegt im Projekt-Wiki.
]

// ================================================================ Anhang A
#teil("A", "Software-Architektur", marke: "Anhang")

Eine naheliegende Gliederung folgt dem Inhaltsverzeichnis des Fachkonzepts: ein
Modul Training, ein Modul Wiki. Sie hat einen Nachteil. Fast alles, was sich später
ändern wird, liegt quer zu diesen Modulen oder mitten in einem davon. Der Bauplan ist
deshalb nach *Veränderlichkeit* gegliedert: Zuerst wird gesammelt, was voraussichtlich
in Bewegung bleibt. Dann bekommt jede dieser Stellen genau einen Baustein, der sie
umschliesst. Ändert sie sich, ändert sich nur dieser Baustein.

== A.1 Was sich voraussichtlich ändert

Die Liste stammt aus vier Quellen: den offenen Entscheiden des Fachkonzepts, seinen
Ausbaustufen, den zusätzlichen Ideen und den Lücken, die beim Schreiben der
Anwendungsfälle aufgefallen sind.

#let veraenderlich = (
  ("V-01", "Wer was sehen und tun darf: Berechtigungen, Regeln je Objekt, Sichtbarkeit einzelner Felder", "Security"),
  ("V-02", "Wie sich jemand ausweist: Passwort, Link per E-Mail, fremder Anmeldedienst", "Security"),
  ("V-03", "Woher die Mitgliederdaten kommen: von Hand, Import, ClubDesk", "MembershipManager, DirectoryAccess"),
  ("V-04", "Was aufbewahrt, verborgen oder gelöscht wird: Fristen, Einwilligung, Minderjährige", "RetentionEngine"),
  ("V-05", "Wie der Plan entsteht: Trainingstage, Zeiten, Orte, Feiertage, Pausen, weitere Trainingsarten", "SchedulingEngine"),
  ("V-06", "Das Leben eines Trainings: besetzen, absagen, verschieben, tauschen", "TrainingManager"),
  ("V-07", "Wie die Anwesenheit ins System kommt: antippen, ohne Empfang, vorab anmelden, importieren", "AttendanceManager, Web-App"),
  ("V-08", "Was zählt: Besuch, Leitung, welche Trainings, welche Zeiträume", "CountingEngine"),
  ("V-09", "Das Leben eines Artikels: Zustände, Prüfung, Publikation, Moderation", "KnowledgeManager"),
  ("V-10", "Wie Inhalte geschrieben, gespeichert und gezeigt werden: Editor, Format, Vergleich, Schreibweisen", "ContentEngine"),
  ("V-11", "Wie Inhalte gefunden werden: Suchtechnik, Schreibvarianten", "SearchAccess"),
  ("V-12", "Wo Medien liegen und was angenommen wird", "MediaAccess"),
  ("V-13", "Wer wann auf welchem Weg benachrichtigt wird", "NotificationManager, MessageAccess"),
  ("V-14", "Welche fremden Systeme mitspielen: ClubDesk, Kalender, Homepage, Mail", "je ein Zugriffs-Baustein"),
  ("V-15", "Welche Oberflächen es gibt: Web-App, später Kalender-Abo und öffentliche Seiten", "Schicht der Oberflächen"),
  ("V-16", "Wo die Daten gespeichert sind", "Zugriffs-Bausteine"),
  ("V-17", "Wo und von wem die Anwendung betrieben wird", "Betrieb mit Containern"),
  ("V-18", "Sprache und Formate der Oberfläche", "Web-App"),
)
#tab((auto, 3.4fr, 1.6fr), ("Nr.", "Was sich ändert", "Umschlossen von"), ..veraenderlich.flatten())

Was sich *nicht* ändert, darauf darf sich der Plan verlassen: Ein Verein hält
Trainings an Terminen ab, jemand leitet, Menschen nehmen teil, es wird gezählt.
Mitglieder schreiben auf, was sie wissen, andere lesen, finden und prüfen es.

== A.2 Die Bausteine

Es gibt vier Schichten und eine Gruppe von Bausteinen, die allen dienen. Alle laufen
in *einem* Programm auf *einem* Server. Die Grenzen zwischen ihnen werden durch den
Aufbau des Codes und durch Tests gehalten, nicht durch ein Netzwerk. So bleibt der
Betrieb einfach.

#stack(
  spacing: 5pt,
  ebene("Oberflächen", "wer die Anwendung benutzt", "Web-App", "Zeitgeber", "später: Kalender-Abo, öffentliche Seiten", "später: Import und Abgleich"),
  ebene("Abläufe (Manager)", "die Reihenfolge der Schritte eines Anwendungsfalls", "MembershipManager", "TrainingManager", "AttendanceManager", "KnowledgeManager", "NotificationManager"),
  ebene("Regeln (Engines)", "rechnen nur, lesen und speichern nichts", "SchedulingEngine", "CountingEngine", "ContentEngine", "RetentionEngine"),
  ebene("Zugriff (Access)", "die einzigen, die Datenbank und fremde Systeme kennen", "MemberAccess", "TrainingAccess", "ArticleAccess", "MediaAccess", "SearchAccess", "MessageAccess", "später: DirectoryAccess"),
  ebene("Für alle Schichten (Utilities)", "", farbe: akzent-hell, "Security", "Audit", "Events", "Configuration", "Diagnostics"),
)

#let bausteine = (
  ("MembershipManager", "Ablauf", "Anmelden und Zugang zurückholen; Personen anlegen, ändern, sperren, löschen; Rollen vergeben."),
  ("TrainingManager", "Ablauf", "Halbjahr planen; Trainings besetzen, absagen, verschieben; Planungsregeln pflegen."),
  ("AttendanceManager", "Ablauf", "Erfassungsblatt ausgeben; Anwesenheit erfassen und korrigieren; auswerten."),
  ("KnowledgeManager", "Ablauf", "Artikel schreiben, einreichen, prüfen, überarbeiten, löschen, sperren; Dateien annehmen; suchen."),
  ("NotificationManager", "Ablauf", "Auf Ereignisse und Zeitpunkte reagieren: wer erfährt was, wann, auf welchem Weg."),
  ("SchedulingEngine", "Regel", "Aus Terminen, Feiertagen und Pausen die Trainings eines Zeitraums ableiten."),
  ("CountingEngine", "Regel", "Aus erfassten Tatsachen Zahlen machen: was ein Besuch ist, was zählt."),
  ("ContentEngine", "Regel", "Inhalte bereinigen, Schreibweisen vereinheitlichen, Fassungen vergleichen."),
  ("RetentionEngine", "Regel", "Was wird wann aufbewahrt, verborgen, anonymisiert, gelöscht. Wartet auf die Regeln des Vereins."),
  ("MemberAccess", "Zugriff", "Personen und ihr Status."),
  ("TrainingAccess", "Zugriff", "Planungsregeln, Trainings, Leitungen, Anwesenheit."),
  ("ArticleAccess", "Zugriff", "Artikel, Fassungen, Prüfentscheide."),
  ("MediaAccess", "Zugriff", "Hochgeladene Dateien auf einer eigenen Ablage mit Obergrenze."),
  ("SearchAccess", "Zugriff", "Der Suchindex. Heute die Volltextsuche der Datenbank."),
  ("MessageAccess", "Zugriff", "Nachrichten an den Mail-Anbieter, später Kalender und Push."),
  ("Security", "Querschnitt", "Konten, Sitzungen, Rollen und das Regelwerk. Beantwortet: Wer ruft auf? Darf er das, für dieses Objekt, und welche Felder sieht er?"),
  ("Audit", "Querschnitt", "Das Änderungsprotokoll: wer, wann, alter und neuer Wert. Kann nur ergänzt werden."),
  ("Events", "Querschnitt", "Ereignisse zwischen Abläufen. Mit der Änderung gespeichert und danach zugestellt, damit keines verloren geht."),
)
#tab((auto, auto, 1fr), ("Baustein", "Art", "Aufgabe"), ..bausteine.flatten(), groesse: 8.5pt)

== A.3 Die Regeln des Aufbaus

+ Oberflächen rufen nur Abläufe auf. Eine Handlung eines Menschen ruft genau einen Ablauf.
+ Abläufe rufen Regeln, Zugriffe und Querschnitts-Bausteine auf. Abläufe rufen einander nie direkt. Sie melden Ereignisse, und ein anderer Ablauf kann später darauf reagieren.
+ Regeln sind rein: Sie bekommen Daten, liefern ein Ergebnis, rufen nichts auf und merken sich nichts.
+ Zugriffe sprechen mit ihrer Datenquelle und nicht miteinander.
+ Niemand ruft nach oben.
+ Ein Ablauf ist eine Einheit: Was er speichert, sein Protokolleintrag und seine Ereignisse werden zusammen geschrieben oder gar nicht.
+ Über Berechtigungen entscheidet allein Security, in zwei Fragen: zuerst über die Handlung, dann über das betroffene Objekt.
+ Nur Security bestimmt, wer aufruft. Kein Baustein glaubt einer Anfrage, die das selbst behauptet.
+ Was jemand nicht sehen darf, wird beantwortet, als gäbe es es nicht.

Zwei Tests wachen darüber: Einer liest, welcher Baustein welchen benutzt, und
schlägt fehl, wenn eine Regel verletzt ist. Der andere geht alle Zugänge von aussen
durch und schlägt fehl, wenn einer keine Berechtigung verlangt.

== A.4 Wichtige Entscheide und ihr Grund

#let entscheide = (
  ("Trainings sind eigene Einträge mit eigener Zeit und eigenem Ort. Sie merken sich, woraus sie erzeugt wurden.", "Ein Wechsel von Tag oder Halle darf die Vergangenheit nicht umschreiben, und ein zweites Erzeugen darf nichts verdoppeln."),
  ("«Erfasst» und «durchgeführt» sind gespeicherte Tatsachen eines Trainings.", "Fehlende Listen sollen sichtbar sein, nicht in der Statistik verschwinden."),
  ("Anwesenheit wird als einzelne, wiederholbare Befehle übertragen, jeder mit eigener Kennung.", "Funklöcher, Doppeltipper und zwei Handys für dasselbe Training dürfen nichts verlieren oder verdoppeln."),
  ("Ein Eintrag zeigt auf eine Person oder trägt einen Gastnamen und lässt sich später einer Person zuordnen.", "Gäste werden Mitglieder, Mitglieder treten aus, Namen ändern."),
  ("Ein Konto ist nicht dasselbe wie eine Person.", "Familien teilen sich Adressen. Ob ein Konto für mehrere Personen handeln darf, ist noch offen."),
  ("Eine Rolle kann auf einen Bereich beschränkt sein. Heute ist keine beschränkt.", "Kommen die Jugendtrainings dazu, sollen Leitende und Eltern nur ihre Gruppe sehen."),
  ("Jede Fassung eines Artikels bleibt unverändert und nennt ihr Format. Ein Prüfentscheid nennt die genaue Fassung.", "Der Editor wird einmal wechseln, und es darf kein Text freigegeben werden, den niemand geprüft hat."),
  ("Ein Passwort funktioniert immer.", "Die Anmeldung darf nicht davon abhängen, dass Mails ankommen."),
  ("Medien liegen auf einer eigenen Ablage mit Obergrenze und werden nie so ausgeliefert, dass ein Browser sie ausführt.", "Eine volle Platte darf die Anwesenheit nicht stoppen, und eine hochgeladene Datei darf nicht als Mitglied handeln."),
  ("Abgeleitete Zahlen werden nie gespeichert.", "Die Zählregeln werden sich ändern."),
  ("Eine Installation dient einem Verein.", "Ein zweiter Verein bekommt eine zweite Installation. Daten vermischen sich nie."),
  ("Domain, Server und Mail gehören dem Verein, zwei Personen haben Zugang.", "Die Anwendung muss den Freiwilligen überleben, der sie eingerichtet hat."),
)
#tab((1.25fr, 1fr), ("Entscheid", "Grund"), ..entscheide.flatten(), groesse: 8.5pt)

== A.5 Technik und Betrieb

Das Fachkonzept schreibt keine Technik vor. Der folgende Stand ist ein Vorschlag;
über die Sprache des Backends entscheidet ein Versuch in Etappe M0.

#tab(
  (auto, 1.5fr, 2fr),
  ("Teil", "Vorschlag", "Grund"),
  [Oberfläche], [Angular, auf dem Handy installierbar, Bedienung auf Deutsch], [Verbreitet, gut gepflegt, mit zugänglichen Bedienelementen.],
  [Backend], [Python mit FastAPI. Alternative: Rust mit axum und utoipa.], [Beide erzeugen die Beschreibung der Schnittstelle aus dem Code. FastAPI ist schneller gebaut und leichter zu übergeben.],
  [Schnittstelle], [OpenAPI, aus dem Backend erzeugt. Der Teil der Oberfläche, der sie anspricht, wird daraus generiert.], [Die beiden Seiten können nicht auseinanderlaufen.],
  [Daten], [PostgreSQL, auch für die Volltextsuche], [Ein Dienst weniger zu betreiben.],
  [Betrieb], [Docker Compose auf einem kleinen Server: Proxy mit automatischem Zertifikat, Backend, Datenbank, Backup], [Ein Befehl startet alles. Jede Person mit einem Server kann es betreiben.],
)

== A.6 Wie der Plan entstand

#tab(
  (auto, 1.6fr, auto, 2fr),
  ("Fassung", "Grundlage", "Bausteine", "Ergebnis"),
  [0], [Die zwei Module des Fachkonzepts], [4 Module], [Ersetzt. Übersteht 9 von 20 unvorhergesehenen Störfällen.],
  [1], [Die 18 Veränderlichkeiten], [3 Abläufe, 3 Regeln, 5 Zugriffe], [Bricht unter 13 von 28 Störfällen.],
  [2], [Die 28 Störfälle aus Anhang B], [4, 4, 7], [Übersteht 17 von 20. Vom Auftraggeber als gut genug befunden, um weiterzuarbeiten.],
  [3], [10 Aufrufketten und 72 Risiken aus den Anhängen D und E], [5, 4, 7], [Aktuell. Noch nicht gemessen: Dafür braucht es neue Störfälle, am besten vom Verein.],
)

// ================================================================ Anhang B
#teil("B", "Belastungstest", marke: "Anhang")

Der Belastungstest folgt der Residualitätstheorie von Barry O'Reilly. Ihr
Ausgangspunkt: Was einer Anwendung in einem Verein zustossen wird, lässt sich nicht
vorhersagen. Man schätzt deshalb keine Wahrscheinlichkeiten, sondern sammelt
*Störfälle*, auch abwegige, und fragt bei jedem, was vom Bauplan übrig bleibt. Dieser
Rest heisst Residuum. Der Plan wird umgebaut, bis der Rest etwas ist, womit der Verein
leben kann.

Die Erfahrung dahinter: Viele verschiedene Störfälle treiben ein System in dieselben
wenigen Zustände. Ein Plan, der die bedachten Störfälle übersteht, übersteht deshalb
meist auch andere, an die niemand gedacht hat. Ob das hier zutrifft, wird am Ende
gemessen.

== B.1 Die 28 Störfälle, an denen der Plan geschärft wurde

Wirkung auf Fassung 1: *hält* heisst, es gab schon eine Antwort. *Biegt* heisst, der
richtige Ort war da, aber ein Mechanismus fehlte. *Bricht* heisst, es gab keinen Ort
dafür, oder Daten oder Funktion gingen verloren.

#let stoerfaelle = (
  ("S1", "Der Verein legt die Berechtigungen anders fest als im Entwurf und ändert sie nach einer Saison wieder.", "biegt", "Das Regelwerk ist ein Datensatz in Security, auch für einzelne Felder."),
  ("S2", "ClubDesk wird führend für die Mitgliederdaten, oder der Verein wechselt das Werkzeug.", "biegt", "DirectoryAccess; neutrale Fremdkennung an der Person."),
  ("S3", "Ein Mitglied verlangt die Löschung aller Daten; Eltern ziehen die Einwilligung für Fotos zurück.", "bricht", "RetentionEngine, Lösch-Ablauf, Rückzug einzelner Dateien, Vermerk der Einwilligung."),
  ("S4", "In der Halle gibt es keinen Empfang.", "bricht", "Wiederholbare Befehle; Erfassungsblatt und Warteschlange auf dem Handy."),
  ("S5", "Leitende erfassen die Anwesenheit nicht.", "bricht", "«Durchgeführt» und «erfasst» getrennt; fehlende Listen sichtbar; Platz für Erinnerungen."),
  ("S6", "Die Leitung fällt um fünf Uhr aus; die Schule sperrt die Halle kurzfristig.", "bricht", "Ereignisse, NotificationManager, Absage mehrerer Trainings auf einmal."),
  ("S7", "Mitten im Halbjahr wechseln Trainingstag oder Halle dauerhaft.", "biegt", "Trainings tragen Zeit und Ort selbst; Neuplanung ab einem Datum."),
  ("S8", "Die Jugendabteilung kommt dazu, mit eigenen Leitenden, Eltern und Regeln.", "bricht", "Rollen mit Geltungsbereich; Termine je Trainingsart."),
  ("S9", "Die Technische Kommission prüft monatelang nicht.", "hält", "Ungeprüftes bleibt sichtbar. Neu wird die Wartezeit gezeigt."),
  ("S10", "Zwei Mitglieder streiten über einen Artikel; jemand postet Unzulässiges.", "bricht", "Artikel sperren, Fassung verbergen, je mit Begründung."),
  ("S11", "Ein riesiges Video, oder eines von Kindern ohne Einwilligung; die Platte läuft voll.", "bricht", "Eigene Medien-Ablage mit Obergrenze; Dateien zurückziehen."),
  ("S12", "Wer den Server betreut, geht; der Anbieter schliesst.", "bricht", "Konten gehören dem Verein; Betriebshandbuch; erprobte Wiederherstellung."),
  ("S13", "Das Konto einer Leitung wird übernommen.", "biegt", "Sitzungen beenden, Konto sperren, Änderungen zurücknehmen können."),
  ("S14", "Mails der Anwendung landen im Spam.", "bricht", "Ein Passwort funktioniert immer; der Mail-Anbieter ist austauschbar."),
  ("S15", "Der Verein will anders zählen.", "hält", "CountingEngine. Neu als Regel: Abgeleitete Zahlen werden nie gespeichert."),
  ("S16", "Ein anderer Verein will die Anwendung nutzen.", "hält", "Eine Installation pro Verein."),
  ("S17", "Die Editor-Bibliothek wird aufgegeben, oder man entscheidet sich für ein fertiges Wiki.", "biegt", "Jede Fassung nennt ihr Format; nur ArticleAccess kennt den Speicherort."),
  ("S18", "Die Suche muss japanische Begriffe und Tippfehler beherrschen.", "hält", "SearchAccess umschliesst die Technik."),
  ("S19", "Eine Förderregel verlangt Aufbewahrung, der Datenschutz Löschung.", "bricht", "Regeln je Art von Daten in der RetentionEngine."),
  ("S20", "Kalenderprogramme behandeln Änderungen und Absagen unterschiedlich.", "biegt", "Jede Zuordnung hat eine feste Kennung und einen Zähler."),
  ("S21", "Zwei Personen ändern dasselbe Training im selben Moment.", "bricht", "Versionsnummern; eine veraltete Änderung wird abgelehnt."),
  ("S22", "Sommerzeit, Schaltjahr, Feiertage je Gemeinde.", "hält", "SchedulingEngine rechnet mit Ortsdaten; Feiertage sind Daten."),
  ("S23", "Ein Gast wird Mitglied; jemand ändert den Namen; ein Import erzeugt Doppel.", "bricht", "Gast-Einträge lassen sich einer Person zuordnen; Personen lassen sich zusammenführen."),
  ("S24", "Der Vorstand will Artikel auf der Homepage und eine öffentliche Anmeldung zum Schnuppern.", "biegt", "Öffentliche Seiten sind eine eigene Oberfläche; Publikation kopiert die geprüfte Fassung."),
  ("S25", "Der Entwickler hört auf; das Framework erneuert sich jedes Jahr.", "biegt", "Generierte Schnittstelle, Test für den Aufbau, Dokumentation."),
  ("S26", "Eine Pandemie kehrt zurück: Gruppengrössen, Voranmeldung, Kontaktlisten.", "bricht", "Ein Eintrag hat einen Zustand; kurze Aufbewahrung ist eine Regel."),
  ("S27", "Ein fehlerhaftes Update zerstört Daten.", "biegt", "Sicherung vor jeder Änderung an der Datenbank."),
  ("S28", "Eine Liste wird beim falschen Training erfasst.", "biegt", "Eine Liste lässt sich verschieben."),
)
#let wirkung(w) = text(weight: 600, fill: if w == "hält" { gruen } else if w == "biegt" { gelb } else { rot }, w)
#tab(
  (auto, 2.6fr, auto, 2.3fr),
  ("Nr.", "Störfall", "Wirkung", "Was daraus wurde"),
  ..stoerfaelle.map(s => (s.at(0), s.at(1), wirkung(s.at(2)), s.at(3))).flatten(),
  groesse: 8.5pt,
)

Von den 28 hielt Fassung 1 bei #stoerfaelle.filter(s => s.at(2) == "hält").len(), bog sich
bei #stoerfaelle.filter(s => s.at(2) == "biegt").len() und brach bei
#stoerfaelle.filter(s => s.at(2) == "bricht").len().

== B.2 Wohin die Störfälle das System treiben

Die Störfälle sammeln sich um sieben Zustände. In der Theorie heissen sie Attraktoren.

#tab(
  (2.1fr, auto, 2.4fr),
  ("Zustand", "Störfälle", "Antwort im Plan"),
  [*Die Regeln des Vereins bleiben in Bewegung*], [S1, S8, S10, S13, S15, S24], [Regelwerk als Daten, Geltungsbereiche, Sichtbarkeit je Feld, CountingEngine],
  [*Menschen kommen, ändern sich und gehen*], [S2, S3, S19, S23], [MembershipManager, RetentionEngine, zuordenbare Einträge],
  [*Die Wirklichkeit weicht vom Plan ab*], [S5, S7, S21, S22, S28], [Trainings mit eigenen Daten, getrennte Tatsachen, Versionen, Neuplanung],
  [*Etwas ist geschehen, und Leute müssen es erfahren*], [S5, S6, S14, S20], [Events, NotificationManager, MessageAccess],
  [*Der Boden unter den Inhalten verschiebt sich*], [S10, S11, S17, S18, S24], [ContentEngine, ArticleAccess, MediaAccess, SearchAccess],
  [*Die Menschen, von denen es abhängt, sind weg*], [S9, S12, S16, S25, S27], [Ungeprüftes bleibt nutzbar; Compose, Handbuch, Konten des Vereins],
  [*Die Oberfläche ist nicht dort oder das, was wir annahmen*], [S4, S24, S26], [Dünne Oberflächen, wiederholbare Befehle, eigener öffentlicher Zugang],
  groesse: 8.5pt,
)

== B.3 Welcher Störfall welchen Baustein trifft

Die Inzidenzmatrix für Fassung 2. Eine Zeile mit vielen Punkten ist ein Störfall, der
weit reicht. Eine Spalte mit vielen Punkten ist ein Baustein unter Druck. Bausteine,
die oft gemeinsam getroffen werden, hängen zusammen, auch wenn sie einander nie aufrufen.

#block(breakable: false)[
#let msp = ("WA", "MM", "TM", "KM", "NM", "SE", "CE", "CoE", "RE", "MA", "TA", "AA", "MdA", "SA", "MsA", "DA", "Sec", "Aud", "Evt", "Ops")
#let inzidenz = (
  ("S1", ("Sec", "WA")), ("S2", ("DA", "MM", "MA")), ("S3", ("RE", "MM", "MdA", "AA")), ("S4", ("WA", "TM", "TA")),
  ("S5", ("NM", "TM")), ("S6", ("TM", "NM", "MsA", "Evt")), ("S7", ("SE", "TM", "TA")), ("S8", ("Sec", "SE", "MA", "WA")),
  ("S9", ("KM",)), ("S10", ("KM", "Sec", "AA")), ("S11", ("MdA", "Ops")), ("S12", ("Ops",)), ("S13", ("Sec", "Aud", "MA")),
  ("S14", ("MsA", "Sec")), ("S15", ("CE",)), ("S16", ("Ops",)), ("S17", ("CoE", "AA")), ("S18", ("SA", "CoE")), ("S19", ("RE",)),
  ("S20", ("NM", "MsA", "TA")), ("S21", ("TA", "TM", "WA")), ("S22", ("SE",)), ("S23", ("MM", "TA", "MA")), ("S24", ("KM", "Sec", "AA")),
  ("S25", ("WA", "Ops")), ("S26", ("TM", "SE", "RE", "WA")), ("S27", ("Ops",)), ("S28", ("TM", "TA")),
)
#{
  set text(size: 7.5pt)
  table(
    columns: (auto,) + (1fr,) * msp.len() + (auto,),
    inset: (x: 1pt, y: 3.2pt),
    align: center + horizon,
    stroke: (x, y) => (bottom: 0.5pt + linie),
    table.header([], ..msp.map(s => text(weight: 600, fill: grau, s)), text(weight: 600, fill: grau)[Summe]),
    ..inzidenz.map(z => (text(weight: 600, z.at(0)), ..msp.map(s => if z.at(1).contains(s) { punkt } else { [] }), str(z.at(1).len()))).flatten(),
    text(weight: 700)[Summe],
    ..msp.map(s => text(weight: 700, str(inzidenz.filter(z => z.at(1).contains(s)).len()))),
    text(weight: 700, str(inzidenz.map(z => z.at(1).len()).sum())),
  )
}
#text(size: 8pt, fill: grau)[
  WA Web-App · MM MembershipManager · TM TrainingManager · KM KnowledgeManager · NM NotificationManager ·
  SE SchedulingEngine · CE CountingEngine · CoE ContentEngine · RE RetentionEngine · MA MemberAccess ·
  TA TrainingAccess · AA ArticleAccess · MdA MediaAccess · SA SearchAccess · MsA MessageAccess ·
  DA DirectoryAccess · Sec Security · Aud Audit · Evt Events · Ops Betrieb
]
]

Was die Matrix zeigt:

- *Änderungen bleiben örtlich.* Kein Störfall trifft mehr als 4 der 20 Bausteine, im Schnitt sind es 2,4. Sieben Störfälle bleiben in einem einzigen Baustein.
- *Am meisten Druck liegt auf dem TrainingManager,* dann auf Web-App, TrainingAccess und Security. Der TrainingManager wurde in Fassung 3 deshalb geteilt.
- *Die Anwesenheit ist der engste Knoten.* TrainingManager und TrainingAccess werden viermal gemeinsam getroffen, Web-App und TrainingManager dreimal.
- *Security ist eine Drehscheibe.* Sie wird zusammen mit sieben verschiedenen Bausteinen getroffen. Ein Fehler dort breitet sich aus.
- *Fünf Störfälle treffen den Betrieb,* und Software beantwortet kaum einen davon. Hier helfen Besitzverhältnisse, ein Handbuch und eine erprobte Wiederherstellung.

== B.4 Die Messung

Geprüft wird mit Störfällen, die beim Entwurf keine Rolle gespielt haben. Die 20
Prüffälle hat ein getrennt arbeitender Assistent geschrieben, der nur die fachliche
Beschreibung kannte und weder den Bauplan noch die 28 Störfälle gesehen hatte. Ein
Plan *übersteht* einen Störfall, wenn er das Nötige schon enthält, sodass die Antwort
Einstellung, Daten oder Betrieb ist. Er *scheitert*, wenn etwas erfunden werden muss
oder Daten verloren gehen. Wo das Ergebnis für Fassung 0 von einer offenen Frage
abhing, wurde zu ihren Gunsten gezählt.

#let pruef = (
  ("T1", "Ein Förderprogramm verlangt Anwesenheit pro Kind in eigenem Format, mit anerkannter Leitung.", "S8 teilweise", false, false),
  ("T2", "Leitende werden pro Training entschädigt und streiten über Zuordnungen.", "neu", true, true),
  ("T3", "Der einzige Betreiber verschwindet mit allem Wissen und allen Passwörtern.", "S12", false, true),
  ("T4", "Die Technische Kommission schrumpft auf eine abwesende Person.", "S9", true, true),
  ("T5", "Acht Wochen Anwesenheit werden an einem Abend aus dem Gedächtnis nachgetragen.", "S5 teilweise", true, true),
  ("T6", "Zwei Instruktoren überschreiben sich; einer gibt eigene Fassungen frei.", "S10 teilweise", false, true),
  ("T7", "Ein Schnuppergast in drei Schreibweisen wird Mitglied und will die Trainings angerechnet.", "S23", false, true),
  ("T8", "Ein ehemaliges Mitglied verlangt die Löschung von allem, auch von Protokoll und Artikeln.", "S3", false, true),
  ("T9", "Nach einem Unfall fragen Versicherung und Anwalt, wer leitete und wer anwesend war.", "neu", true, true),
  ("T10", "Gescannte Buchseiten und ein Video mit Kindern in Artikeln; ein Mahnschreiben trifft ein.", "S11, S24 teilweise", false, true),
  ("T11", "Handy-Videos füllen die Platte; das Backup versagt seit Wochen unbemerkt.", "S11", true, true),
  ("T12", "Leitung und Assistenz erfassen dasselbe Training auf zwei Handys, eines ohne Empfang.", "S4, S21", false, true),
  ("T13", "Eine Leitung stellt ihr Login in den Gruppenchat, damit alle die Liste machen können.", "neu", false, false),
  ("T14", "Ein Ausgeschlossener behält wochenlang Zugang und verändert Daten.", "S13 teilweise", true, true),
  ("T15", "Die Daten aus ClubDesk passen nicht: Familien teilen eine Adresse, Doppel, Namenswechsel.", "S2 teilweise", false, false),
  ("T16", "Mail-Anbieter weisen die Mails des Servers ab.", "S14", true, true),
  ("T17", "Die Gemeinde vergibt die Halle neu; Tage und Orte wechseln, die Halle schliesst drei Monate.", "S7", false, true),
  ("T18", "Im Dojo gibt es weder Empfang noch WLAN.", "S4", false, true),
  ("T19", "Ein veröffentlichter Artikel geht um die Welt; Zehntausende kommen an einem Tag.", "S24 teilweise", true, true),
  ("T20", "Der Server wird beschlagnahmt, samt der Backup-Platte daneben.", "neu", true, true),
)
#tab(
  (auto, 3.6fr, 1.3fr, auto, auto),
  ("Nr.", "Prüffall", "Gleicht", "Fassung 0", "Fassung 2"),
  ..pruef.map(p => (p.at(0), p.at(1), text(fill: grau, p.at(2)), urteil(p.at(3)), urteil(p.at(4)))).flatten(),
  groesse: 8.5pt,
)

#let px = pruef.filter(p => p.at(3)).len()
#let py = pruef.filter(p => p.at(4)).len()
#let neu = pruef.filter(p => p.at(2) == "neu" or p.at(2).ends-with("teilweise"))
#let nx = neu.filter(p => p.at(3)).len()
#let ny = neu.filter(p => p.at(4)).len()
#assert(px == 9 and py == 17 and neu.len() == 11 and nx == 6 and ny == 8)

Der *Residualindex* ist die Zahl der Prüffälle, die der überarbeitete Plan übersteht,
minus die Zahl, die der naive übersteht, geteilt durch die Zahl aller Prüffälle. Über
null hat die Überarbeitung den Plan widerstandsfähiger gegen Unvorhergesehenes gemacht.

#grid(
  columns: (1fr, 1fr),
  gutter: 10pt,
  block(width: 100%, inset: 12pt, radius: 8pt, fill: papier)[
    #text(size: 9pt, fill: grau)[Alle #pruef.len() Prüffälle] \
    #text(size: 22pt, weight: 700, fill: akzent)[+0,40] \
    #text(size: 9pt)[Fassung 2 übersteht #py, Fassung 0 übersteht #px.]
  ],
  block(width: 100%, inset: 12pt, radius: 8pt, fill: papier)[
    #text(size: 9pt, fill: grau)[Nur die #neu.len() Prüffälle, die keinen Entwurfs-Störfall wiederholen] \
    #text(size: 22pt, weight: 700, fill: akzent)[+0,18] \
    #text(size: 9pt)[Fassung 2 übersteht #ny, Fassung 0 übersteht #nx.]
  ],
)

== B.5 Was die Messung nicht leistet

- *Die ehrliche Zahl ist die kleinere.* Neun Prüffälle wiederholen einen Störfall, an dem der Plan schon geschärft wurde. Die übersteht er zwangsläufig.
- *Dass zwei getrennte Quellen auf dieselben neun Fälle kamen,* ist selbst ein Befund: Die Störfälle sammeln sich um die Zustände aus B.2.
- *Die Prüffälle waren unabhängig, das Urteil nicht.* Dieselbe Person hat den Plan entworfen und über das Überstehen geurteilt. Eine zweite sollte es wiederholen.
- *Beide Sammlungen stammen nicht aus dem Verein.* Menschen aus dem Verein kennen Störfälle, die in keiner davon stehen. Ein Abend mit Gremium und Technischer Kommission genügt.
- *Ein Prüfsatz ist nach Gebrauch verbraucht.* Fassung 3 ist deshalb noch nicht gemessen.
- *Drei Prüffälle übersteht kein Entwurf:* T1, T13 und T15. Sie sind die Schwachstellen aus Teil 6.

// ================================================================ Anhang C
#teil("C", "Einschätzung der Bausteine", marke: "Anhang")

Cynefin ist ein Raster von Dave Snowden, das Lagen danach unterscheidet, wie gut
Ursache und Wirkung verstanden sind. Hier wird jeder Baustein nach der schwierigsten
Frage eingeordnet, die er beantworten muss. Der Nutzen: Das Raster zeigt, wie man
vorgehen soll, und es zeigt *fehlende Vorgaben*. Das sind Entscheide oder Tatsachen,
ohne die sich ein Baustein nicht mit Zuversicht bauen lässt.

#grid(
  columns: (1fr, 1fr),
  gutter: 6pt,
  ebene("Komplex", "erst ausprobieren, dann festlegen", farbe: gelb-hell, hoehe: 3.75cm, "Web-App: Anwesenheit erfassen", "Security: Anmelden", "KnowledgeManager", "DirectoryAccess", "Betrieb: die Menschen"),
  ebene("Kompliziert", "analysieren, Bewährtes wählen, bauen", farbe: akzent-hell, hoehe: 3.75cm, "TrainingManager", "AttendanceManager", "NotificationManager", "SchedulingEngine", "ContentEngine", "MediaAccess", "SearchAccess", "MessageAccess", "Events", "Betrieb: die Technik"),
)
#v(-5pt)
#block(width: 100%, inset: 10pt, radius: 6pt, fill: white, stroke: 1.2pt + gelb)[
  #text(size: 10pt, weight: 700, fill: gelb)[Verwirrt] #h(6pt) #text(size: 8.5pt, fill: grau)[ein Entscheid fehlt, oder Anforderungen widersprechen sich: noch nichts zu bauen]
  #v(-1pt)
  #set par(leading: 1em)
  #("Security: wer was darf", "CountingEngine", "RetentionEngine", "MembershipManager, teilweise").map(baustein).join(h(5pt))
]
#v(-5pt)
#grid(
  columns: (1fr, 1fr),
  gutter: 6pt,
  block(width: 100%, height: 3cm, inset: 10pt, radius: 6pt, fill: papier)[
    #text(size: 10pt, weight: 700, fill: akzent)[Chaotisch] #h(6pt) #text(size: 8.5pt, fill: grau)[sofort handeln]
    #v(-1pt)
    #text(size: 8.5pt)[Kein Baustein. Hierhin stürzt ab, was man für klar hielt und nie geprüft hat.]
  ],
  ebene("Klar", "bauen, wie man es kennt", farbe: gruen-hell, hoehe: 3cm, "MemberAccess", "TrainingAccess", "ArticleAccess", "Audit", "Configuration", "Diagnostics"),
)

== C.1 Was jedem Baustein fehlt

#let einschaetzung = (
  ("Security: wer was darf", "Verwirrt, dann kompliziert", "Leitungsnamen für Mitglieder; Selbsteintrag; Einsicht in Auswertungen; fremde Artikel ändern", "Entscheide Gremium, Vorstand, TK; Versuch M0"),
  ("Security: Anmelden", "Komplex", "Art der Anmeldung; wie Konten entstehen; eine Adresse für mehrere Personen", "Entscheid Vorstand; Versuch M0"),
  ("Web-App: Anwesenheit", "Komplex", "Empfang in den Hallen; wer erfasst, wenn zwei leiten; wie lange Korrekturen möglich sind", "Versuch M0; Prototyp M1 mit Leitenden"),
  ("MembershipManager", "Kompliziert, teils verwirrt", "Trainierende ohne Mitgliedschaft; wer administriert; was übernommen wird", "Entscheide Vorstand"),
  ("TrainingManager", "Kompliziert", "Wer absagt und verschiebt; Co-Leitung; Ferientermine; wer ein Halbjahr erzeugt", "Entscheid Gremium"),
  ("AttendanceManager", "Kompliziert", "Wann ein Training als durchgeführt gilt; wer erfasst und korrigiert, und bis wann", "Entscheid Gremium"),
  ("KnowledgeManager", "Komplex", "Fremde Artikel ändern; löschen und wiederherstellen; eigene Fassung freigeben; sichtbare Entwürfe", "Entscheid TK; Prototyp M1 mit Schreibenden und TK"),
  ("SchedulingEngine", "Kompliziert", "Quelle für Feiertage und Schulferien; genaue Termine", "Entscheid Gremium"),
  ("CountingEngine", "Verwirrt, dann klar", "Zählt Leiten als Besuch; zählen Gäste; wer sieht was", "Entscheid Vorstand"),
  ("ContentEngine", "Kompliziert", "Editor und Format; was Inhalte enthalten dürfen", "Versuch M0"),
  ("RetentionEngine", "Verwirrt", "Alles: Fristen je Art von Daten, was ein Austritt auslöst, Minderjährige, Einwilligung", "Entscheid Vorstand. Bis dahin nur sperren, nichts löschen."),
  ("MediaAccess", "Kompliziert", "Erlaubte Arten und Grössen; Obergrenze; Einwilligung", "Entscheid Vorstand"),
  ("SearchAccess", "Kompliziert", "Welche Schreibweisen und Schriften gefunden werden müssen", "Versuch M0"),
  ("MessageAccess", "Kompliziert; Zustellung komplex", "Mail-Anbieter; Absender-Domain", "Versuch M0"),
  ("DirectoryAccess", "Komplex", "Ob ClubDesk eine Schnittstelle hat; welche Felder; wem die Daten gehören", "Abklärung M0"),
  ("Betrieb", "Technik kompliziert, Menschen komplex", "Server und Anbieter; wer betreibt; wem die Konten gehören; Budget", "Entscheid Vorstand; Versuch M0 mit einer zweiten Person"),
)
#tab((1.45fr, 1.25fr, 2.6fr, 1.9fr), ("Baustein", "Bereich", "Fehlende Vorgaben", "Nächster Schritt"), ..einschaetzung.flatten(), groesse: 8.5pt)

MemberAccess, TrainingAccess, ArticleAccess, Audit, Events, Configuration und
Diagnostics fehlt nichts. Sie können gebaut werden.

== C.2 Was daraus folgt

- *Vier Bausteine warten auf einen Entscheid, nicht auf eine Lösung.* Berechtigungen, Zählen, Aufbewahrung und Teile der Mitgliederverwaltung. Diese Entscheide liegen auf dem kritischen Pfad des Projekts, vor jeder technischen Frage.
- *Fünf Fragen sind komplex.* Sie lassen sich nicht ausrechnen, nur ausprobieren: Erfassen Leitende die Anwesenheit am Handy in ihrer Halle? Nutzen Mitglieder und TK das Wiki wie gedacht? Können sich alle anmelden, und kommen Mails an? Was bietet ClubDesk? Kann jemand anderes den Server betreiben? Daraus sind die Versuche der Etappe M0 und der Prototyp der Etappe M1 entstanden.
- *Der Rest ist kompliziert oder klar.* Er braucht Sorgfalt und Fachwissen, aber keine Experimente.
- *Drei klare Bausteine stehen nahe an der Klippe.* Protokoll, Backup und Zugriffe wirken so einfach, dass man sie für erledigt hält. Lässt sich das Protokoll doch ändern, oder wurde ein Backup nie zurückgespielt, kommt das Versagen plötzlich und ganz. Für jeden gibt es deshalb einen eigenen Test.

// ================================================================ Anhang D
#teil("D", "Aufrufketten", marke: "Anhang")

Eine Aufrufkette verfolgt einen Anwendungsfall durch den Bauplan: Welche Bausteine
werden berührt, in welcher Reihenfolge, von wem? Sie zeigt, ob der Plan den Fall
trägt, ohne eine seiner Regeln zu brechen. Und sie liefert der Sicherheitsanalyse
ihre Einheit: den einzelnen Schritt.

Durchgespielt wurden die acht Kern-Anwendungsfälle und zwei weitere Abläufe, die
anders gebaut sind als alle anderen: zusammen 162 Schritte.

== D.1 Welche Kette welchen Baustein berührt

#block(breakable: false)[
#let ksp = ("Sec", "MM", "TM", "AM", "KM", "NM", "SE", "CE", "CoE", "MA", "TA", "AA", "MdA", "SA", "MsA", "Aud", "Evt")
#let ketten = (
  ("C1", "Halbjahr planen", 19, ("Sec", "TM", "SE", "TA", "Aud", "Evt")),
  ("C2", "Training besetzen", 14, ("Sec", "TM", "NM", "MA", "TA", "MsA", "Aud", "Evt")),
  ("C3", "Anwesenheit erfassen", 21, ("Sec", "AM", "MA", "TA", "Aud", "Evt")),
  ("C4", "Teilnahme auswerten", 9, ("Sec", "AM", "CE", "MA", "TA")),
  ("C5", "Wissen beitragen", 21, ("Sec", "KM", "CoE", "AA", "MdA", "SA", "Aud", "Evt")),
  ("C6", "Wissen prüfen", 21, ("Sec", "KM", "NM", "CoE", "AA", "SA", "MsA", "Aud", "Evt")),
  ("C7", "Wissen finden", 8, ("Sec", "KM", "CoE", "SA")),
  ("C8", "Unbefugte fernhalten", 17, ("Sec", "TM", "AM", "TA", "Aud")),
  ("P1", "Anmelden, Zugang zurückholen", 18, ("Sec", "MM", "MsA", "Aud")),
  ("P2", "Ein Mitglied tritt aus", 14, ("Sec", "MM", "TM", "MA", "TA", "Aud", "Evt")),
)
#assert(ketten.map(k => k.at(2)).sum() == 162)
#{
  set text(size: 7.5pt)
  table(
    columns: (auto, auto, auto) + (1fr,) * ksp.len(),
    inset: (x: 2pt, y: 3.6pt),
    align: (x, y) => if x == 1 { left + horizon } else { center + horizon },
    stroke: (x, y) => (bottom: 0.5pt + linie),
    table.header([], align(left, text(weight: 600, fill: grau)[Anwendungsfall]), text(weight: 600, fill: grau)[Schritte], ..ksp.map(s => text(weight: 600, fill: grau, s))),
    ..ketten.map(k => (text(weight: 600, k.at(0)), text(size: 8.5pt, k.at(1)), str(k.at(2)), ..ksp.map(s => if k.at(3).contains(s) { punkt } else { [] }))).flatten(),
    [], align(left, text(weight: 700)[Ketten, die ihn berühren]), text(weight: 700)[162],
    ..ksp.map(s => text(weight: 700, str(ketten.filter(k => k.at(3).contains(s)).len()))),
  )
}
#text(size: 8pt, fill: grau)[AM AttendanceManager. Die übrigen Kürzel stehen bei der Matrix in Anhang B.3.]
]

- *Security steht in jeder Kette,* meist zweimal: Wer ruft auf, und darf er das.
- *Audit steht in jeder Kette, die etwas ändert,* und in keiner, die nur liest.
- *Keine Kette braucht zwei Abläufe in einer Anfrage.* Wo ein zweiter mitwirkt, tut er es später, über ein Ereignis.
- *RetentionEngine und DirectoryAccess berührt keine Kette.* Kein Kern-Anwendungsfall braucht sie. Sie werden erst gebaut, wenn einer es tut.

#pagebreak()
== D.2 Anwesenheit erfassen

Die Kette mit den meisten beteiligten Bausteinen, und die einzige mit drei getrennten
Zeitabschnitten. Zwischen dem zweiten und dem dritten können Stunden liegen.

#figure(image("figures/kette-c3.svg", width: 100%))

#text(size: 9pt)[
  Jede Zeile ist ein Schritt. Der Pfeil geht vom aufrufenden zum aufgerufenen
  Baustein. Die Regeln aus A.3 sind sichtbar: Die Web-App spricht nur mit dem
  API-Endpunkt, dieser nur mit Security und einem Ablauf, und der Ablauf fragt
  Security zweimal.
]

#pagebreak()
== D.3 Wissen prüfen

#figure(image("figures/kette-c6.svg", width: 100%))

#text(size: 9pt)[
  Der Entscheid in Schritt 10 nennt die genaue Versionsnummer. Sonst könnte ein Text
  freigegeben werden, der erst nach dem Lesen eingetroffen ist. Die Benachrichtigung
  am Schluss läuft später und über ein Ereignis; der KnowledgeManager kennt den
  NotificationManager nicht.
]

#pagebreak()
== D.4 Unbefugte fernhalten

Der Missbrauchsfall in drei Versuchen. Die Person benutzt nicht die Web-App, sondern
schickt ihre Anfragen direkt an die Schnittstelle.

#figure(image("figures/kette-c8.svg", width: 100%))

== D.5 Was die Ketten am Plan geändert haben

Die Ketten wurden auf Fassung 2 durchgespielt. Was sie zutage brachten, wurde sofort
eingearbeitet und ergab Fassung 3.

#let befunde = (
  ("Kein Regel-Baustein musste je selbst Daten lesen. Immer holte der Ablauf die Daten, und die Regel rechnete nur.", "Regeln sind rein. Das macht sie zum am leichtesten prüfbaren Teil."),
  ("Niemand hielt eine Änderung zusammen: Speichern, Protokoll und Ereignis.", "Der Ablauf ist die Einheit; alles andere schliesst sich ihm an."),
  ("Security braucht bei jeder Anfrage die Rollen, die aber MemberAccess verwaltete. Ein Querschnitts-Baustein hätte nach oben rufen müssen.", "Security führt Konten, Sitzungen und Rollen selbst. Ein Konto ist nicht mehr dasselbe wie eine Person."),
  ("Das Anmelden gehörte zu keinem Ablauf.", "Der MembershipManager übernimmt Anmelden und Zugang zurückholen."),
  ("«Darf er das?» sind zwei Fragen, und die Antwort ist reicher als Ja oder Nein: auch «nur die eigenen» und eine Liste sichtbarer Felder.", "Neuer Vertrag von Security. Wird in M0 erprobt."),
  ("Der TrainingManager umschloss zwei Veränderlichkeiten, deren Ketten nichts gemeinsam haben ausser dem Speicher.", "Geteilt in TrainingManager und AttendanceManager."),
  ("Ein zweites Erzeugen erkannte ein verschobenes Training nicht als sein eigenes.", "Jedes Training merkt sich seine Herkunft."),
  ("«Durchgeführt» hatte keinen Ort, obwohl zwei Abläufe es brauchen.", "Es ist eine gespeicherte Tatsache des Trainings."),
  ("Eine Ablehnung soll protokolliert sein, obwohl ihr Ablauf rückgängig gemacht wird.", "Audit kann auch für sich allein schreiben."),
  ("Ein Prüfentscheid ohne Versionsnummer kann ungelesenen Text freigeben.", "Entscheide nennen die genaue Fassung."),
)
#tab((1.35fr, 1fr), ("Befund", "Folge"), ..befunde.flatten(), groesse: 8.5pt)

// ================================================================ Anhang E
#teil("E", "Sicherheitsanalyse", marke: "Anhang")

Für jeden Schritt jeder Aufrufkette wurde gefragt, was schiefgehen kann, bevor es
Schaden anrichtet. Die Fragen folgen dem Raster STRIDE:

#grid(
  columns: (1fr, 1fr, 1fr),
  gutter: 6pt,
  ..(
    ("S", "Vortäuschen", "Jemand gibt sich als ein anderer aus."),
    ("T", "Verfälschen", "Daten oder Anfragen werden verändert."),
    ("R", "Abstreiten", "Jemand bestreitet eine Handlung, und es gibt keinen Beleg."),
    ("I", "Offenlegen", "Jemand sieht, was er nicht sehen darf."),
    ("D", "Lahmlegen", "Die Anwendung wird unbrauchbar gemacht."),
    ("E", "Rechte erschleichen", "Jemand tut, wozu ihm die Berechtigung fehlt."),
  ).map(e => block(width: 100%, inset: 9pt, radius: 6pt, fill: papier)[
    #text(size: 15pt, weight: 700, fill: akzent, e.at(0)) #h(4pt) #text(weight: 700, e.at(1)) \
    #text(size: 8.5pt, fill: grau, e.at(2))
  ])
)

Die 162 Schritte sind von 13 Arten. Schritte derselben Art haben dieselben Risiken.
Jede Art wurde deshalb einmal vollständig untersucht, und danach jeder einzelne
Schritt auf Risiken, die nur ihn betreffen. Wie beim Belastungstest wird nicht nach
Wahrscheinlichkeit geordnet. Gefragt wird, ob der Plan eine Antwort hat.

#grid(
  columns: (1fr, 1fr, 1fr, 1fr),
  gutter: 10pt,
  kachel("162", "Schritte untersucht"),
  kachel("72", "Risiken gefunden"),
  kachel("72", "mit Antwort und Aufgabe"),
  kachel("0", "geschlossen: Nichts ist gebaut"),
)

== E.1 Vertrauensgrenzen

#figure(image("figures/vertrauensgrenzen.svg", width: 100%))

#tab(
  (auto, 1.5fr, 2.6fr),
  ("Nr.", "Grenze", "Warum sie zählt"),
  [1], [Internet, zwischen Gerät und Server], [Alles, was hier ankommt, kann gefälscht sein. Identität und Berechtigung werden erst dahinter festgestellt.],
  [2], [Daten auf einem privaten Gerät], [Der Verein bestimmt weder über das Handy noch darüber, wer es sonst benutzt.],
  [3], [Vom Programm zur Datenbank], [Die Datenbank enthält alles. Wer sie direkt erreicht, umgeht jede Regel.],
  [4], [Dateien von aussen auf die Platte], [Der einzige Ort, an dem Inhalt, den der Verein nicht geschrieben hat, unverändert gespeichert wird.],
  [5], [Mail verlässt das System], [Gelesen von Anbietern und von allen, die das Postfach teilen.],
  [6], [Backups verlassen den Server], [Eine vollständige Kopie ausserhalb seines Schutzes.],
  [7], [Der Betreiber], [Zugang zum Server ist Zugang zu allem. Hier gilt keine Regel der Software.],
  groesse: 8.5pt,
)

Innerhalb des Programms gibt es keine Vertrauensgrenze. Die Schichten sind durch
Aufbau und Tests getrennt, damit Änderungen örtlich bleiben, nicht aus Gründen der
Sicherheit.

== E.2 Risiken je Art von Schritt

Die Zahl der Risiken, die mit einer Art von Schritt kommen, nach der Art des Risikos.
Ein Risiko kann zwei Arten angehören.

#block(breakable: false)[
#let arten = (
  ("H1", "Mensch zur Web-App", 14, (1, 1, 1, 0, 0, 1)),
  ("H2", "Web-App zum API-Endpunkt, über das Internet", 18, (3, 2, 0, 2, 1, 1)),
  ("H3", "Security stellt fest, wer aufruft", 18, (2, 0, 0, 0, 0, 1)),
  ("H4", "API-Endpunkt zum Ablauf", 17, (0, 0, 0, 0, 0, 1)),
  ("H5", "Ablauf fragt Security: Darf er das?", 17, (0, 1, 1, 1, 0, 3)),
  ("H6", "Ablauf zur Regel", 6, (0, 1, 0, 0, 1, 0)),
  ("H7", "Ablauf über Zugriff zur Datenbank", 24, (0, 3, 1, 1, 1, 0)),
  ("H8", "Ablauf über MediaAccess zur Medien-Ablage", 2, (0, 2, 0, 2, 1, 1)),
  ("H9", "Ablauf zum Audit", 12, (0, 1, 2, 1, 0, 0)),
  ("H10", "Ablauf über Events zu einem anderen Ablauf", 10, (1, 1, 0, 1, 1, 0)),
  ("H11", "Ablauf über MessageAccess zum Postfach", 3, (1, 0, 0, 2, 2, 0)),
  ("H12", "Web-App zum Speicher des Handys", 3, (0, 2, 1, 1, 1, 0)),
  ("H13", "Die Antwort, vom Ablauf bis auf den Bildschirm", 18, (0, 1, 0, 2, 0, 1)),
)
#assert(arten.map(a => a.at(2)).sum() == 162)
#{
  set text(size: 8.5pt)
  table(
    columns: (auto, 1fr, auto) + (0.9cm,) * 6,
    inset: (x: 5pt, y: 5pt),
    align: (x, y) => if x == 1 { left + horizon } else { center + horizon },
    stroke: (x, y) => (bottom: 0.6pt + linie),
    table.header(
      [], align(left, text(size: 8pt, weight: 600, fill: grau, tracking: 0.6pt)[ART VON SCHRITT]), text(size: 8pt, weight: 600, fill: grau)[KOMMT VOR],
      ..("S", "T", "R", "I", "D", "E").map(l => text(weight: 700, fill: akzent, l)),
    ),
    ..arten.map(a => (
      text(weight: 600, a.at(0)), a.at(1), str(a.at(2)) + " ×",
      ..a.at(3).map(n => if n == 0 { text(fill: linie)[·] } else {
        box(width: 15pt, height: 15pt, radius: 4pt, fill: if n >= 3 { akzent } else if n == 2 { rgb("#8FB3BF") } else { akzent-hell },
          align(center + horizon, text(weight: 700, fill: if n >= 3 { white } else { tinte }, str(n))))
      }),
    )).flatten(),
  )
}
]

Dazu kommen 17 Risiken, die nur einen bestimmten Schritt eines Anwendungsfalls
betreffen, und 5 ausserhalb der Ketten: beim Bauen, Betreiben und Sichern.

- *Die Grenze zum Internet (H2) trägt die meisten Risiken.* Dort wird nichts geglaubt.
- *Bei den Berechtigungen (H5) geht es fast nur darum, dass jemand mehr darf, als er soll.* Hier lohnen sich ein zweites Augenpaar und die meisten Tests.
- *Die Medien-Ablage (H8) kommt nur zweimal vor und hat doch fünf Risiken.* Hochladen ist die schärfste technische Stelle der Anwendung.

== E.3 Was die Analyse am Bauplan geändert hat

Die meisten Antworten sind Arbeit innerhalb eines Bausteins und stehen in der
Aufgabenliste. Acht verlangten einen Entscheid über den Aufbau:

+ Hochgeladene Dateien werden nie so ausgeliefert, dass ein Browser sie mit den Rechten der Anwendung ausführt.
+ Das Programm darf das Änderungsprotokoll in der Datenbank ergänzen, aber nicht ändern oder löschen.
+ Ereignisse tragen nur Kennungen, nie Personendaten. Der Link zum Zurückholen des Zugangs läuft nicht über Ereignisse.
+ Nur Security bestimmt, wer aufruft.
+ Der Speicher des Handys gilt als eigene Datenquelle: nur Namen und Kennungen, mit Verfall, beim Abmelden geleert.
+ Anfragen werden an zwei Stellen begrenzt: pro Adresse am Proxy, pro Konto in Security.
+ Medien von fremden Anbietern laden nicht von selbst.
+ «Nicht gefunden» und «nicht erlaubt» sind dieselbe Antwort.

== E.4 Ausgewählte Risiken und ihre Antwort

Zwanzig der 72 Risiken. Die vollständige Liste mit Baustein und Aufgabe steht im
Projekt-Wiki.

#let risiken = (
  ("TH-01", "S", "Jemand handelt an einem angemeldeten Handy, oder mehrere teilen sich ein Login.", "Nur persönliche Konten. Alle Berechtigten vor Ort dürfen erfassen, damit Teilen keinen Sinn hat. Sitzungen lassen sich beenden."),
  ("TH-04", "S", "Eine Sitzung wird gestohlen oder erraten.", "Zufällige Sitzungen auf dem Server, für Skripte unlesbar, nur verschlüsselt übertragen, mit Verfall."),
  ("TH-05", "S", "Eine fremde Website lässt den Browser mit der Sitzung des Mitglieds eine Änderung auslösen.", "Die Anwendung prüft, dass eine ändernde Anfrage von ihr selbst kommt. Lesen ändert nie etwas."),
  ("TH-11", "E", "Ein Zugang ist ohne die nötige Berechtigung erreichbar.", "Jeder Ablauf nennt seine Berechtigung. Ein Test geht alle Zugänge durch. Im Zweifel wird abgelehnt."),
  ("TH-13", "S", "Passwörter werden erraten oder stammen aus einem fremden Datenleck.", "Langsames Verfahren zum Speichern, Begrenzung der Versuche, Mindestlänge, Abgleich mit bekannten Lecks."),
  ("TH-15", "E", "Wer gesperrt wurde oder eine Rolle verloren hat, arbeitet in einer offenen Sitzung weiter.", "Konto und Rollen werden bei jeder Anfrage gelesen. Sperren beendet die Sitzungen."),
  ("TH-17", "E", "Die Handlung ist erlaubt, aber nicht für dieses Objekt, und nur das Allgemeine wird geprüft.", "Zwei Fragen bei jedem Ablauf: die Handlung, dann das Objekt. Ein Test je Regel."),
  ("TH-19", "I", "Eine Antwort enthält Felder, die jemand nicht sehen darf.", "Security nennt die sichtbaren Felder; Abläufe geben nichts anderes zurück."),
  ("TH-23", "T", "Suchbegriffe oder Namen werden als Befehl an die Datenbank ausgeführt.", "Eingaben werden nie in Abfragen eingefügt. Nur die Zugriffs-Bausteine sprechen mit der Datenbank."),
  ("TH-28", "T, E", "Eine Datei, die wie ein Bild aussieht, enthält ein Skript und läuft im Browser anderer Mitglieder.", "Prüfung nach Inhalt gegen eine kurze Liste, Bilder werden neu erzeugt, Auslieferung ohne Ausführung."),
  ("TH-34", "T", "Einträge im Änderungsprotokoll werden geändert oder entfernt.", "Nur anfügbar, auch durch die Rechte in der Datenbank. Teil des Backups."),
  ("TH-44", "I", "Die Mitgliederliste auf einem verlorenen oder verkauften Handy wird gelesen.", "Nur Namen und Kennungen, mit Verfall, beim Abmelden geleert."),
  ("TH-46", "D, R", "Der Browser leert seinen Speicher; Einträge kommen nie an, und die Leitung glaubt, sie seien gespeichert.", "Der Bildschirm zeigt deutlich, was noch nicht gesendet ist. Ein Training ohne Liste bleibt sichtbar."),
  ("TH-48", "T, E", "Text eines Mitglieds läuft als Skript im Browser eines anderen: Artikel, Gastnamen, Begründungen.", "Inhalte werden beim Speichern bereinigt und beim Anzeigen entschärft. Eingebettete Skripte sind verboten."),
  ("TH-54", "T, R", "Anwesende werden eingetragen, die nicht da waren, oder Listen entstehen Wochen später aus dem Gedächtnis.", "Die Liste zeigt, wer wann erfasst hat; späte Listen sind markiert. Alle Mitglieder können die Listen lesen."),
  ("TH-58", "I", "Auswertungen zeigen das Muster der Anwesenheit einer Person jemandem, der es nicht sehen soll.", "Security antwortet, über wen jemand lesen darf: alle oder nur sich selbst."),
  ("TH-63", "E", "Ein TK-Mitglied gibt die eigene Fassung frei.", "Rolle und Objektregel: Wer freigibt, hat nicht geschrieben. Sofern der Verein es so entscheidet."),
  ("TH-67", "E", "Ein Mitglied tritt aus, und das Konto bleibt aktiv, weil sich niemand zuständig fühlt.", "Liste der Konten mit Rollen und letzter Anmeldung zur regelmässigen Durchsicht."),
  ("TH-70", "I, T", "Kopien des Backups werden gestohlen oder verändert.", "Verschlüsselt, ausserhalb des Servers, einmal zur Probe zurückgespielt."),
  ("TH-71", "S, E", "Das Konto für Server, Domain oder Mail wird übernommen oder geht mit seinem Inhaber.", "Die Konten gehören dem Verein, haben einen zweiten Faktor, und zwei Personen haben Zugang."),
)
#tab((auto, auto, 1.25fr, 1.4fr), ("Nr.", "Art", "Was schiefgehen kann", "Antwort im Plan"), ..risiken.flatten(), groesse: 8.5pt)

== E.5 Grenzen der Analyse

- Sie stammt von der Person, die den Plan entworfen hat. Eine zweite sollte die Arten von Schritten durchgehen, mindestens H2, H3, H5, H8 und H12.
- Eine Antwort in der Liste ist eine Absicht. Geschlossen ist ein Risiko erst, wenn die Antwort gebaut ist und ein Test sie zeigt.
- Sie deckt die Ketten ab, die durchgespielt wurden. Öffentliche Seiten, Kalender-Abos und der Abgleich mit ClubDesk brauchen zuerst eine eigene Kette und eine eigene Analyse.
- Sie ersetzt keine unabhängige Sicherheitsprüfung, bevor die Anwendung echte Mitgliederdaten enthält.
