"""Draws the figures of the report appendices as SVG files.

Usage: python3 tools/report/figures.py        (writes to report/figures/)

The lane charts show call chains: one row per step, one lane per participant.
The texts are German, like the report.
"""
import html
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools' / 'mockups'))
from metrics import tw  # noqa: E402

OUT = ROOT / 'report' / 'figures'
INK, MUTED, LINE, BG, SURF = '#1F2328', '#6B7280', '#D9D5CD', '#F6F4F0', '#FFFFFF'
ACC, ACCL = '#1F4E5F', '#E3EEF1'
AMB, AMBL = '#9A6410', '#FBF1DC'
FONT = "'Ubuntu Sans', Inter, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif"


def esc(s):
    return html.escape(str(s), quote=True)


class Svg:
    def __init__(self):
        self.o = []

    def add(self, s):
        self.o.append(s)

    def rect(self, x, y, w, h, fill=SURF, stroke=None, r=0, sw=1, dash=None):
        a = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"'
        if r:
            a += f' rx="{r}"'
        if stroke:
            a += f' stroke="{stroke}" stroke-width="{sw}"'
        if dash:
            a += f' stroke-dasharray="{dash}"'
        self.add(a + '/>')

    def text(self, x, y, t, size=12, weight=400, fill=INK, anchor='start', rot=None):
        a = f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}"'
        if anchor != 'start':
            a += f' text-anchor="{anchor}"'
        if rot is not None:
            a += f' transform="rotate({rot} {x} {y})"'
        self.add(a + f'>{esc(t)}</text>')

    def line(self, x1, y1, x2, y2, stroke=INK, sw=1.2, dash=None):
        a = f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round"'
        if dash:
            a += f' stroke-dasharray="{dash}"'
        self.add(a + '/>')

    def circle(self, x, y, r, fill=INK, stroke=None, sw=1.2):
        a = f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"'
        if stroke:
            a += f' stroke="{stroke}" stroke-width="{sw}"'
        self.add(a + '/>')

    def poly(self, pts, fill=INK):
        self.add(f'<polygon points="{" ".join(f"{x},{y}" for x, y in pts)}" fill="{fill}"/>')

    def out(self, w, h):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
                f'font-family="{FONT}">\n' + '\n'.join(self.o) + '\n</svg>\n')


def lanes(parts, steps, width=640):
    """parts: [(code, label, kind)], kind in client|manager|engine|access|utility.
    steps: ('note', text) or (a, b, text) or (a, b, text, 'later')."""
    LW, X0, HEAD, ROW = 24, 22, 112, 23
    col = {'client': MUTED, 'manager': ACC, 'engine': '#7A4E8A', 'access': '#2F7D4F', 'utility': AMB}
    x = {code: X0 + i * LW for i, (code, _, _) in enumerate(parts)}
    tx = X0 + len(parts) * LW + 6
    h = HEAD + ROW * len(steps) + 34
    s = Svg()
    s.rect(0, 0, width, h, fill=SURF)
    for code, label, kind in parts:
        s.text(x[code] + 3, HEAD - 10, label, 10.5, 600, col[kind], rot=-52)
        s.line(x[code], HEAD, x[code], h - 30, stroke=LINE, sw=1)
        s.circle(x[code], HEAD, 2.6, fill=col[kind])
    n = 0
    for i, st in enumerate(steps):
        y = HEAD + ROW * i + ROW / 2 + 4
        if st[0] == 'note':
            s.rect(6, y - ROW / 2 + 2, width - 12, ROW - 4, fill=ACCL, r=4)
            s.text(14, y + 4, st[1], 10.5, 600, ACC)
            continue
        n += 1
        a, b, text = st[0], st[1], st[2]
        later = len(st) > 3
        xa, xb = x[a], x[b]
        d = 1 if xb > xa else -1
        s.line(xa, y, xb - d * 5, y, stroke=INK, sw=1.2, dash='3 3' if later else None)
        s.circle(xa, y, 2.4, fill=INK)
        s.poly([(xb, y), (xb - d * 6.5, y - 3.4), (xb - d * 6.5, y + 3.4)])
        s.text(tx + 16, y + 4, str(n), 10, 600, MUTED, anchor='end')
        s.text(tx + 23, y + 4, text, 10.5, 400, INK)
        assert tx + 23 + tw(text, 10.5) * 1.03 < width - 6, (n, text, tx + 23 + tw(text, 10.5))
    # legend
    lx, ly = 12, h - 12
    for kind, label in [('client', 'Mensch, Oberfläche'), ('manager', 'Ablauf'), ('engine', 'Regel'), ('access', 'Zugriff'), ('utility', 'Querschnitt')]:
        if not any(k == kind for _, _, k in parts):
            continue
        s.circle(lx + 3, ly - 3.5, 3, fill=col[kind])
        s.text(lx + 11, ly, label, 9.5, 400, MUTED)
        lx += 11 + tw(label, 9.5) + 16
    s.text(width - 12, ly, 'gestrichelt: später, nicht in derselben Anfrage', 9.5, 400, MUTED, anchor='end')
    return s.out(width, h)


WA, DEV, API = ('WA', 'Web-App', 'client'), ('DEV', 'Handy-Speicher', 'client'), ('API', 'API-Endpunkt', 'client')
SEC, AUD, EVT = ('SEC', 'Security', 'utility'), ('AUD', 'Audit', 'utility'), ('EVT', 'Events', 'utility')

C3 = dict(
    parts=[('P', 'Trainingsleitung', 'client'), WA, DEV, API, SEC, ('AM', 'AttendanceManager', 'manager'),
           ('TA', 'TrainingAccess', 'access'), ('MA', 'MemberAccess', 'access'), AUD, EVT],
    steps=[
        ('note', 'Vor dem Training, mit Verbindung'),
        ('WA', 'API', 'Erfassungsblatt für das heutige Training anfordern'),
        ('API', 'SEC', 'Wer ruft auf?'),
        ('API', 'AM', 'Erfassungsblatt holen'),
        ('AM', 'SEC', 'Darf die Person für dieses Training erfassen?'),
        ('AM', 'TA', 'Training und bisherige Einträge lesen'),
        ('AM', 'MA', 'Mitgliederliste lesen: nur Namen und Kennungen'),
        ('AM', 'WA', 'Erfassungsblatt zurückgeben'),
        ('WA', 'DEV', 'Erfassungsblatt aufbewahren'),
        ('note', 'In der Halle, allenfalls ohne Verbindung'),
        ('P', 'WA', 'Mitglieder antippen, Gäste eintippen, Leitung nennen'),
        ('WA', 'DEV', 'Pro Änderung einen Befehl mit eigener Kennung einreihen'),
        ('note', 'Sobald eine Verbindung besteht'),
        ('WA', 'API', 'Eingereihte Befehle senden'),
        ('API', 'SEC', 'Wer ruft auf?'),
        ('API', 'AM', 'Befehle anwenden'),
        ('AM', 'TA', 'Training lesen'),
        ('AM', 'SEC', 'Darf die Person jetzt für dieses Training erfassen?'),
        ('AM', 'MA', 'Waren die Personen an diesem Tag aktiv?'),
        ('AM', 'TA', 'Einträge speichern, ohne Doppel; als durchgeführt markieren'),
        ('AM', 'AUD', 'Pro Befehl ein Eintrag: Serverzeit und gemeldete Handyzeit'),
        ('AM', 'EVT', 'Ereignis «Anwesenheit erfasst»'),
        ('AM', 'WA', 'Liste im neuen Stand, mit Einträgen anderer vereint'),
        ('WA', 'DEV', 'Gesendete Befehle entfernen'),
    ])

C6 = dict(
    parts=[('P', 'TK-Mitglied', 'client'), WA, API, SEC, ('KM', 'KnowledgeManager', 'manager'),
           ('NM', 'NotificationManager', 'manager'), ('COE', 'ContentEngine', 'engine'), ('AA', 'ArticleAccess', 'access'),
           ('SA', 'SearchAccess', 'access'), ('MSA', 'MessageAccess', 'access'), AUD, EVT],
    steps=[
        ('note', 'Lesen'),
        ('P', 'WA', 'Warteschlange öffnen, eine Fassung wählen'),
        ('WA', 'API', 'Wartende Fassung und Vergleich anfordern'),
        ('API', 'SEC', 'Wer ruft auf?'),
        ('API', 'KM', 'Prüfung vorbereiten'),
        ('KM', 'SEC', 'Darf die Person prüfen?'),
        ('KM', 'AA', 'Wartende und geprüfte Fassung lesen'),
        ('KM', 'COE', 'Fassungen vergleichen'),
        ('KM', 'WA', 'Beide Fassungen und die Unterschiede'),
        ('note', 'Entscheiden'),
        ('P', 'WA', 'Freigeben, oder mit Begründung zurückgeben'),
        ('WA', 'API', 'Entscheid senden, mit genauer Versionsnummer'),
        ('API', 'SEC', 'Wer ruft auf?'),
        ('API', 'KM', 'Entscheid anwenden'),
        ('KM', 'AA', 'Artikel und genau diese Fassung lesen'),
        ('KM', 'SEC', 'Darf die Person diese Fassung freigeben?'),
        ('KM', 'AA', 'Entscheid mit Person und Zeit festhalten'),
        ('KM', 'SA', 'Stand im Suchindex nachführen'),
        ('KM', 'AUD', 'Entscheid protokollieren'),
        ('KM', 'EVT', 'Ereignis «freigegeben» oder «zurückgegeben»'),
        ('KM', 'WA', 'Artikel im neuen Stand'),
        ('EVT', 'NM', 'Ereignis zustellen (Etappe M3)', 'later'),
        ('NM', 'MSA', 'Autorin oder Autor benachrichtigen (M3)'),
    ])

C8 = dict(
    parts=[('P', 'Person ohne Berechtigung', 'client'), API, SEC, ('TM', 'TrainingManager', 'manager'),
           ('AM', 'AttendanceManager', 'manager'), ('TA', 'TrainingAccess', 'access'), AUD],
    steps=[
        ('note', 'Ohne Anmeldung'),
        ('P', 'API', 'Leitung eines Trainings ändern, direkt an die API geschickt'),
        ('API', 'SEC', 'Wer ruft auf? Niemand'),
        ('API', 'P', 'Abgelehnt. Nichts weiter wurde erreicht'),
        ('note', 'Angemeldet, aber ohne die Berechtigung'),
        ('P', 'API', 'Dieselbe Anfrage, mit der eigenen Sitzung'),
        ('API', 'SEC', 'Wer ruft auf?'),
        ('API', 'TM', 'Leitung ändern'),
        ('TM', 'SEC', 'Darf die Person überhaupt Trainings besetzen? Nein'),
        ('TM', 'AUD', 'Abgelehnten Versuch festhalten'),
        ('TM', 'P', 'Abgelehnt. Gleiche Antwort, ob es das Training gibt oder nicht'),
        ('note', 'Darf erfassen, aber nicht für dieses Training'),
        ('P', 'API', 'Anwesenheit eines fremden Trainings ändern'),
        ('API', 'SEC', 'Wer ruft auf?'),
        ('API', 'AM', 'Befehle anwenden'),
        ('AM', 'SEC', 'Darf die Person überhaupt erfassen? Ja'),
        ('AM', 'TA', 'Training lesen'),
        ('AM', 'SEC', 'Auch für dieses Training? Nein'),
        ('AM', 'AUD', 'Abgelehnten Versuch festhalten'),
        ('AM', 'P', 'Abgelehnt. Nichts wurde geändert'),
    ])


def boundaries():
    W, H = 720, 372
    s = Svg()
    s.rect(0, 0, W, H, fill=SURF)

    def box(x, y, w, h, label, sub=None, fill=BG, bold=True):
        s.rect(x, y, w, h, fill=fill, stroke=LINE, r=7)
        s.text(x + w / 2, y + h / 2 + (0 if sub else 4), label, 11.5, 600 if bold else 400, INK, anchor='middle')
        if sub:
            s.text(x + w / 2, y + h / 2 + 15, sub, 9.5, 400, MUTED, anchor='middle')

    def zone(x, y, w, h, label):
        s.rect(x, y, w, h, fill='none', stroke=ACC, r=10, sw=1.3, dash='5 4')
        s.text(x + 12, y + 18, label, 10.5, 600, ACC)

    def link(x1, y1, x2, y2, no=None, off=(0, 0)):
        s.line(x1, y1, x2, y2, stroke=INK, sw=1.2)
        if no:
            mx, my = (x1 + x2) / 2 + off[0], (y1 + y2) / 2 + off[1]
            s.circle(mx, my, 9.5, fill=AMBL, stroke=AMB, sw=1.2)
            s.text(mx, my + 4, str(no), 11, 700, AMB, anchor='middle')

    zone(12, 40, 152, 190, 'Eigenes Gerät')
    box(28, 72, 120, 48, 'Web-App')
    box(28, 160, 120, 48, 'Handy-Speicher')
    zone(214, 14, 318, 300, 'Server des Vereins')
    box(232, 72, 110, 48, 'Reverse Proxy')
    box(374, 46, 142, 100, 'Backend', 'alle Bausteine, ein Prozess')
    box(374, 176, 112, 42, 'PostgreSQL')
    box(374, 232, 142, 42, 'Medien-Ablage')
    box(232, 232, 110, 42, 'Backup')
    box(580, 46, 128, 42, 'Mail-Anbieter')
    box(580, 112, 128, 42, 'Postfächer')
    box(580, 232, 128, 42, 'Externer Speicher')
    box(232, 326, 110, 36, 'Betreiber')
    link(148, 96, 232, 96, 1)
    link(88, 120, 88, 160, 2, off=(0, 0))
    link(342, 96, 374, 96)
    link(430, 146, 430, 176, 3, off=(20, 0))
    link(502, 146, 502, 232, 4, off=(0, 8))
    link(516, 67, 580, 67, 5)
    link(644, 88, 644, 112)
    link(342, 253, 374, 253)
    s.line(287, 232, 287, 197, stroke=INK, sw=1.2)
    s.line(287, 197, 374, 197, stroke=INK, sw=1.2)
    link(287, 274, 287, 300)
    s.line(287, 300, 644, 300, stroke=INK, sw=1.2)
    s.line(644, 300, 644, 274, stroke=INK, sw=1.2)
    s.circle(560, 300, 9.5, fill=AMBL, stroke=AMB, sw=1.2)
    s.text(560, 304, '6', 11, 700, AMB, anchor='middle')
    link(287, 326, 287, 314, None)
    s.circle(318, 320, 9.5, fill=AMBL, stroke=AMB, sw=1.2)
    s.text(318, 324, '7', 11, 700, AMB, anchor='middle')
    return s.out(W, H)


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    for name, c in [('kette-c3', C3), ('kette-c6', C6), ('kette-c8', C8)]:
        (OUT / f'{name}.svg').write_text(lanes(c['parts'], c['steps']), encoding='utf-8')
    (OUT / 'vertrauensgrenzen.svg').write_text(boundaries(), encoding='utf-8')
    print('wrote 4 figures to', OUT)
