"""Draws the GUI mockups of Shotokai Connect as SVG files.

Usage: python3 tools/mockups/generate.py            (writes to docs/Mockups/)

The mockups are drawings, not software. Names, dates, times and places are fictitious.
The user interface is German; see docs/Glossary.md for the terms.
"""
import datetime
import html
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from metrics import tw  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parents[2] / 'docs' / 'Mockups'

INK, MUTED, LINE, BG, SURF = '#1F2328', '#6B7280', '#E4E1DB', '#F6F4F0', '#FFFFFF'
ACC, ACCL = '#1F4E5F', '#E3EEF1'
AMB, AMBL = '#9A6410', '#FBF1DC'
GRN, GRNL = '#2F7D4F', '#E3F1E8'
RED, REDL = '#B4483B', '#F8E7E4'
GREY, GREYL = '#9CA3AF', '#EEECE8'
FONT = "Inter, 'Ubuntu Sans', Ubuntu, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif"


def esc(s):
    return html.escape(str(s), quote=True)




class Canvas:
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

    def text(self, x, y, t, size=14, weight=400, fill=INK, anchor='start', spacing=None, deco=None):
        a = f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}"'
        if anchor != 'start':
            a += f' text-anchor="{anchor}"'
        if spacing:
            a += f' letter-spacing="{spacing}"'
        if deco:
            a += f' text-decoration="{deco}"'
        self.add(a + f'>{esc(t)}</text>')

    def rich(self, x, y, parts, size=14, fill=INK):
        """parts: list of (text, style) with style in '', 'b', 'hl', 'del', 'ins'."""
        cx = x
        for t, st in parts:
            # SVG drops a leading blank, so step over it instead of drawing it
            lead = len(t) - len(t.lstrip(' '))
            cx += tw(' ', size) * lead
            t = t.lstrip(' ')
            if not t:
                continue
            w = tw(t, size, 600 if st in ('b', 'hl') else 400)
            if st == 'hl':
                self.rect(cx - 2, y - size, w + 4, size + 6, fill=AMBL, r=3)
            if st == 'del':
                self.rect(cx - 2, y - size, w + 4, size + 6, fill=REDL, r=3)
            if st == 'ins':
                self.rect(cx - 2, y - size, w + 4, size + 6, fill=GRNL, r=3)
            self.text(cx, y, t, size, 600 if st in ('b', 'hl') else 400,
                      fill=RED if st == 'del' else (GRN if st == 'ins' else fill),
                      deco='line-through' if st == 'del' else None)
            cx += w
        return cx

    def line(self, x1, y1, x2, y2, stroke=LINE, sw=1):
        self.add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{sw}"/>')

    def circle(self, x, y, r, fill='none', stroke=None, sw=1.5):
        a = f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"'
        if stroke:
            a += f' stroke="{stroke}" stroke-width="{sw}"'
        self.add(a + '/>')

    def path(self, d, stroke=INK, sw=1.8, fill='none'):
        self.add(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>')

    # ---- components
    def marker(self, x, y, kind):
        """Status marker: a shape of its own per status, so it does not rely on colour."""
        if kind == 'open':
            self.circle(x, y, 7, fill=SURF, stroke=AMB, sw=2)
        elif kind == 'staffed':
            self.circle(x, y, 7, fill=ACC, stroke=ACC, sw=2)
        elif kind == 'cancelled':
            self.circle(x, y, 7, fill=GREYL, stroke=GREY, sw=2)
            self.path(f'M{x-3} {y-3} L{x+3} {y+3} M{x+3} {y-3} L{x-3} {y+3}', stroke=GREY, sw=1.8)
        elif kind == 'held':
            self.circle(x, y, 7, fill=GRN, stroke=GRN, sw=2)
            self.path(f'M{x-3.5} {y} L{x-1} {y+2.8} L{x+3.8} {y-2.8}', stroke=SURF, sw=1.8)
        elif kind == 'optional':
            self.circle(x, y, 7, fill=SURF, stroke=GREY, sw=1.5)
            self.add(f'<circle cx="{x}" cy="{y}" r="7" fill="none" stroke="{GREY}" stroke-width="1.5" stroke-dasharray="2.5 2.5"/>')

    STATUS = {'open': ('Offen', AMB), 'staffed': ('Besetzt', ACC), 'cancelled': ('Abgesagt', MUTED),
              'held': ('Durchgeführt', GRN), 'optional': ('Freiwillig', MUTED)}

    def status(self, x, y, kind, size=12, right=False):
        label, col = self.STATUS[kind]
        if right:
            self.text(x, y + 4, label, size, 600, col, anchor='end')
            self.marker(x - tw(label, size, 600) - 14, y, kind)
        else:
            self.marker(x + 7, y, kind)
            self.text(x + 22, y + 4, label, size, 600, col)

    def chip(self, x, y, label, active=False, size=13, fill=None, col=None, stroke=None):
        w = tw(label, size, 600 if active else 400) + 24
        f = fill or (ACC if active else SURF)
        self.rect(x, y, w, 28, fill=f, stroke=stroke or (ACC if active else LINE), r=14)
        self.text(x + w / 2, y + 19, label, size, 600 if active else 400, col or (SURF if active else INK), anchor='middle')
        return x + w + 8

    def badge(self, x, y, label, kind):
        fg, bg = {'ok': (GRN, GRNL), 'warn': (AMB, AMBL), 'info': (ACC, ACCL), 'off': (MUTED, GREYL), 'bad': (RED, REDL)}[kind]
        w = tw(label, 11.5, 600) + 16
        self.rect(x, y, w, 22, fill=bg, r=11)
        self.text(x + w / 2, y + 15.5, label, 11.5, 600, fg, anchor='middle')
        return x + w + 6

    def button(self, x, y, w, h, label, primary=True, size=15, danger=False):
        if primary:
            self.rect(x, y, w, h, fill=ACC, r=8)
            self.text(x + w / 2, y + h / 2 + size * 0.36, label, size, 600, SURF, anchor='middle')
        else:
            self.rect(x, y, w, h, fill=SURF, stroke=RED if danger else ACC, r=8, sw=1.5)
            self.text(x + w / 2, y + h / 2 + size * 0.36, label, size, 600, RED if danger else ACC, anchor='middle')

    def checkbox(self, x, y, checked):
        if checked:
            self.rect(x, y, 22, 22, fill=ACC, r=5)
            self.path(f'M{x+5} {y+11.5} L{x+9.5} {y+16} L{x+17} {y+6.5}', stroke=SURF, sw=2.2)
        else:
            self.rect(x, y, 22, 22, fill=SURF, stroke=GREY, r=5, sw=1.5)

    def field(self, x, y, w, label, value='', h=44, placeholder=False):
        self.rect(x, y, w, h, fill=SURF, stroke=LINE, r=8, sw=1.5)
        self.text(x + 14, y + h / 2 + 5, value or label, 14.5, 400, MUTED if (placeholder or not value) else INK)

    def section(self, x, y, label):
        self.text(x, y, label.upper(), 11.5, 600, MUTED, spacing='0.6')

    def svg(self, w, h):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
                f'font-family="{FONT}">\n' + '\n'.join(self.o) + '\n</svg>\n')


# ---------------------------------------------------------------- frames
PW, PH = 360, 780   # phone screen


class Phone(Canvas):
    def __init__(self, title, back=None, action=None, nav='start', sub=None):
        super().__init__()
        self.nav = nav
        self.add('<defs><clipPath id="scr"><rect x="0" y="0" width="360" height="780" rx="30"/></clipPath></defs>')
        self.rect(0, 0, PW + 24, PH + 24, fill='#16181B', r=42)
        self.add('<g transform="translate(12,12)" clip-path="url(#scr)">')
        self.rect(0, 0, PW, PH, fill=BG)
        self.rect(0, 0, PW, 60, fill=SURF)
        self.line(0, 60, PW, 60)
        x = 20
        if back:
            self.path('M24 22 L16 30 L24 38', stroke=ACC, sw=2.2)
            self.text(32, 35, back, 14, 400, ACC)
            self.text(PW / 2 + 20, 30 if sub else 36, title, 16, 600, anchor='middle')
            if sub:
                self.text(PW / 2 + 20, 47, sub, 12, 400, MUTED, anchor='middle')
        else:
            self.text(x, 37, title, 19, 600)
        if action:
            self.text(PW - 20, 36, action, 14, 600, ACC, anchor='end')

    def row(self, y, h=64):
        self.rect(0, y, PW, h, fill=SURF)
        self.line(16, y + h, PW, y + h)

    def done(self):
        if self.nav:
            self.rect(0, PH - 64, PW, 64, fill=SURF)
            self.line(0, PH - 64, PW, PH - 64)
            items = [('start', 'Start'), ('kalender', 'Kalender'), ('wiki', 'Wiki'), ('mehr', 'Mehr')]
            for i, (key, label) in enumerate(items):
                cx = 45 + i * 90
                col = ACC if key == self.nav else MUTED
                y = PH - 44
                if key == 'start':
                    self.path(f'M{cx-9} {y+1} L{cx} {y-7} L{cx+9} {y+1} M{cx-6} {y-1} V{y+8} H{cx+6} V{y-1}', stroke=col)
                elif key == 'kalender':
                    self.path(f'M{cx-8} {y-5} H{cx+8} V{y+8} H{cx-8} Z M{cx-8} {y-1} H{cx+8} M{cx-4} {y-8} V{y-4} M{cx+4} {y-8} V{y-4}', stroke=col)
                elif key == 'wiki':
                    self.path(f'M{cx-8} {y-6} H{cx+5} A3 3 0 0 1 {cx+8} {y-3} V{y+8} H{cx-8} Z M{cx-4} {y-1} H{cx+4} M{cx-4} {y+3} H{cx+2}', stroke=col)
                else:
                    for dx in (-7, 0, 7):
                        self.circle(cx + dx, y + 1, 1.8, fill=col)
                self.text(cx, PH - 16, label, 11, 600 if key == self.nav else 400, col, anchor='middle')
        self.add('</g>')
        return self.svg(PW + 24, PH + 24)


DW, DH = 1200, 760
SIDE = 208


class Desk(Canvas):
    NAV = [('start', 'Start'), ('kalender', 'Kalender'), ('auswertung', 'Auswertung'), ('wiki', 'Wiki'),
           ('pruefung', 'Prüfung'), ('verwaltung', 'Verwaltung')]

    def __init__(self, title, nav, crumb=None, user='Eva Steiner'):
        super().__init__()
        self.add('<defs><clipPath id="win"><rect x="0" y="0" width="1200" height="760" rx="12"/></clipPath></defs>')
        self.add('<g transform="translate(12,12)" clip-path="url(#win)">')
        self.rect(0, 0, DW, DH, fill=BG)
        self.rect(0, 0, DW, 34, fill='#E9E6E0')
        for i, col in enumerate(('#D9D5CD', '#D9D5CD', '#D9D5CD')):
            self.circle(20 + i * 18, 17, 5.5, fill=col)
        self.rect(380, 7, 440, 20, fill=SURF, r=10)
        self.text(600, 21.5, 'Shotokai Connect', 11.5, 400, MUTED, anchor='middle')
        self.rect(0, 34, SIDE, DH - 34, fill=SURF)
        self.line(SIDE, 34, SIDE, DH)
        self.text(24, 74, 'Shotokai', 18, 700, ACC)
        self.text(24, 94, 'Connect', 13, 400, MUTED)
        y = 126
        for key, label in self.NAV:
            if key == nav:
                self.rect(12, y - 21, SIDE - 24, 34, fill=ACCL, r=8)
            self.text(28, y, label, 14.5, 600 if key == nav else 400, ACC if key == nav else INK)
            y += 40
        self.line(16, DH - 62, SIDE - 16, DH - 62)
        self.circle(34, DH - 32, 13, fill=ACCL)
        self.text(34, DH - 27.5, ''.join(p[0] for p in user.split()), 11.5, 600, ACC, anchor='middle')
        self.text(56, DH - 27, user, 13, 400)
        if crumb:
            self.text(SIDE + 32, 68, crumb, 12.5, 400, MUTED)
        self.text(SIDE + 32, 98 if crumb else 84, title, 24, 700)

    def card(self, x, y, w, h):
        self.rect(x, y, w, h, fill=SURF, stroke=LINE, r=10)

    def done(self):
        self.add('</g>')
        self.add(f'<rect x="12" y="12" width="{DW}" height="{DH}" rx="12" fill="none" stroke="#CFCAC1" stroke-width="1.5"/>')
        return self.svg(DW + 24, DH + 24)


# ---------------------------------------------------------------- screens
def m01_start():
    c = Phone('Start', action='Marco Frei', nav='start')
    c.text(20, 86, 'Donnerstag, 14. Januar 2027', 13, 400, MUTED)
    c.rect(16, 100, 328, 150, fill=SURF, stroke=LINE, r=14)
    c.section(32, 126, 'Heute · du leitest')
    c.text(32, 152, 'Training Erwachsene', 18, 600)
    c.text(32, 174, '19:00–20:30 · Turnhalle A', 14, 400, MUTED)
    c.button(32, 192, 296, 44, 'Anwesenheit erfassen')
    c.section(20, 282, 'Meine nächsten Trainings')
    for i, (d, t) in enumerate([('Di 19. Januar', '19:00 · Turnhalle A · mit Eva Steiner'), ('Do 28. Januar', '19:00 · Turnhalle A')]):
        y = 294 + i * 60
        c.row(y, 60)
        c.text(20, y + 25, d, 15, 600)
        c.text(20, y + 45, t, 13, 400, MUTED)
        c.status(PW - 20, y + 30, 'staffed', right=True)
    c.section(20, 446, 'Noch ohne Leitung')
    for i, d in enumerate(['Mo 18. Januar', 'Mo 25. Januar']):
        y = 458 + i * 60
        c.row(y, 60)
        c.marker(27, y + 30, 'open')
        c.text(44, y + 25, d, 15, 600)
        c.text(44, y + 45, '19:00 · Turnhalle A', 13, 400, MUTED)
        c.button(PW - 128, y + 13, 112, 34, 'Übernehmen', primary=False, size=13)
    c.section(20, 610, 'Dieses Halbjahr')
    for i, (n, l) in enumerate([('3', 'Besuche'), ('2', 'geleitet')]):
        x = 16 + i * 168
        c.rect(x, 622, 160, 70, fill=SURF, stroke=LINE, r=12)
        c.text(x + 16, 656, n, 24, 700, ACC)
        c.text(x + 16, 678, l, 13, 400, MUTED)
    return c.done()


def m02_kalender():
    c = Phone('Kalender', action='Monat', nav='kalender')
    x = 16
    for label, act in [('Alle', True), ('Offen', False), ('Meine', False), ('Abgesagt', False)]:
        x = c.chip(x, 72, label, act)
    c.section(20, 128, 'Januar 2027')
    rows = [('Mo', '11', 'held', 'Eva Steiner · 14 anwesend', False),
            ('Di', '12', 'held', 'Peter Graf · 11 anwesend', False),
            ('Do', '14', 'staffed', 'Marco Frei', True),
            ('Mo', '18', 'open', 'Noch keine Leitung', False),
            ('Di', '19', 'staffed', 'Marco Frei, Eva Steiner', False),
            ('Do', '21', 'cancelled', 'Halle gesperrt', False),
            ('Mo', '25', 'open', 'Noch keine Leitung', False),
            ('Di', '26', 'staffed', 'Peter Graf', False),
            ('Do', '28', 'staffed', 'Marco Frei', False)]
    for i, (wd, day, st, info, today) in enumerate(rows):
        y = 140 + i * 62
        c.row(y, 62)
        if today:
            c.rect(0, y, 4, 62, fill=ACC)
        c.text(36, y + 24, wd, 12, 600, ACC if today else MUTED, anchor='middle')
        c.text(36, y + 46, day, 19, 700, ACC if today else INK, anchor='middle')
        c.text(68, y + 26, '19:00–20:30 · Turnhalle A', 14.5, 600 if st != 'cancelled' else 400,
               MUTED if st == 'cancelled' else INK, deco='line-through' if st == 'cancelled' else None)
        c.text(68, y + 46, info, 13, 400, MUTED)
        c.status(PW - 16, y + 42, st, size=11.5, right=True)
    return c.done()


def m03_training():
    c = Phone('Mo 18. Januar', back='Kalender', nav='kalender')
    c.rect(16, 76, 328, 104, fill=SURF, stroke=LINE, r=14)
    c.text(32, 106, 'Training Erwachsene', 18, 600)
    c.text(32, 128, 'Montag, 18. Januar 2027', 14, 400, MUTED)
    c.text(32, 148, '19:00–20:30 · Turnhalle A', 14, 400, MUTED)
    c.status(32, 164, 'open')
    c.section(20, 212, 'Leitung')
    c.rect(16, 224, 328, 150, fill=SURF, stroke=LINE, r=14)
    c.text(32, 252, 'Noch keine Leitung eingetragen.', 14, 400, MUTED)
    c.button(32, 268, 296, 44, 'Ich übernehme')
    c.button(32, 320, 296, 40, 'Andere Person eintragen', primary=False, size=14)
    c.section(20, 406, 'Termin ändern')
    for i, (label, danger) in enumerate([('Verschieben', False), ('Absagen', True)]):
        y = 418 + i * 50
        c.row(y, 50)
        c.text(20, y + 31, label, 15, 400, RED if danger else INK)
        c.path(f'M{PW-28} {y+19} L{PW-21} {y+25} L{PW-28} {y+31}', stroke=GREY, sw=2)
    c.section(20, 550, 'Verlauf')
    hist = [('08.01.2027, 18:40 · Peter Graf', 'Leitung entfernt: Peter Graf'),
            ('13.12.2026, 14:02 · Eva Steiner', 'Erzeugt mit Halbjahr 1/2027')]
    for i, (who, what) in enumerate(hist):
        y = 562 + i * 56
        c.row(y, 56)
        c.text(20, y + 23, what, 14, 400)
        c.text(20, y + 43, who, 12.5, 400, MUTED)
    return c.done()


def m04_anwesenheit():
    c = Phone('Anwesenheit', back='Start', nav=None, sub='Do 14. Januar · 19:00')
    c.rect(0, 61, PW, 34, fill=AMBL)
    c.path('M22 72 L29 84 H15 Z', stroke=AMB, sw=1.8)
    c.text(40, 83, 'Keine Verbindung · 6 Einträge warten auf Versand', 12.5, 600, AMB)
    c.section(20, 120, 'Geleitet von')
    x = c.chip(16, 130, 'Marco Frei', True)
    c.chip(x, 130, '+ Co-Leitung')
    c.field(16, 172, 328, 'Name suchen', placeholder=True, h=42)
    c.circle(PW - 40, 192, 6, stroke=GREY, sw=1.8)
    c.path(f'M{PW-35.5} {196.5} L{PW-31} {201}', stroke=GREY, sw=1.8)
    members = [('Anna Keller', True), ('David Wyss', False), ('Eva Steiner', True), ('Jonas Meier', True),
               ('Lena Huber', False), ('Luca Brunner', True), ('Mia Suter', True), ('Sara Vogel', False), ('Tim Baumann', False)]
    for i, (n, ch) in enumerate(members):
        y = 226 + i * 44
        c.row(y, 44)
        c.checkbox(18, y + 11, ch)
        c.text(54, y + 28, n, 15, 600 if ch else 400)
    c.section(20, 644, 'Gäste und Schnuppernde')
    x = c.chip(16, 654, 'Luca (Schnuppern)  ×', fill=ACCL, col=ACC, stroke=ACCL)
    c.chip(x, 654, '+ Gast')
    c.rect(0, 694, PW, 86, fill=SURF)
    c.line(0, 694, PW, 694)
    c.text(20, 716, '5 Mitglieder · 1 Gast', 13, 400, MUTED)
    c.text(PW - 20, 716, 'wird gesendet, sobald online', 12, 400, MUTED, anchor='end')
    c.button(16, 726, 328, 42, 'Speichern')
    return c.done()


def m05_auswertung():
    c = Phone('Auswertung', nav='mehr')
    x = 16
    for label, act in [('Quartal', True), ('Halbjahr', False), ('Jahr', False), ('Von–Bis', False)]:
        x = c.chip(x, 72, label, act)
    c.rect(16, 112, 328, 44, fill=SURF, stroke=LINE, r=10)
    c.path('M34 127 L27 134 L34 141', stroke=ACC, sw=2)
    c.path(f'M{PW-34} 127 L{PW-27} 134 L{PW-34} 141', stroke=ACC, sw=2)
    c.text(PW / 2, 139, '4. Quartal 2026', 15, 600, anchor='middle')
    c.text(20, 180, '34 durchgeführte Trainings', 13.5, 600)
    c.text(20, 199, '3 abgesagte Trainings sind nicht gezählt.', 12.5, 400, MUTED)
    c.rect(0, 212, PW, 32, fill=GREYL)
    c.text(20, 233, 'PERSON', 11, 600, MUTED, spacing='0.6')
    c.text(250, 233, 'BESUCHE', 11, 600, MUTED, anchor='end', spacing='0.6')
    c.text(PW - 20, 233, 'GELEITET', 11, 600, MUTED, anchor='end', spacing='0.6')
    rows = [('Anna Keller', '28', '–', None), ('David Wyss', '19', '–', None), ('Eva Steiner', '12', '11', None),
            ('Jonas Meier', '25', '–', None), ('Lena Huber', '8', '–', None), ('Marco Frei', '14', '12', None),
            ('Mia Suter', '22', '–', None), ('Nina Roth', '6', '–', 'ausgetreten'), ('Peter Graf', '9', '11', None)]
    for i, (n, v, l, note) in enumerate(rows):
        y = 244 + i * 44
        c.row(y, 44)
        c.text(20, y + 28, n, 14.5, 400)
        if note:
            c.badge(20 + tw(n, 14.5) + 8, y + 12, note, 'off')
        c.text(250, y + 28, v, 15, 600, ACC, anchor='end')
        c.text(PW - 20, y + 28, l, 15, 600 if l != '–' else 400, ACC if l != '–' else GREY, anchor='end')
    c.text(20, 664, 'Leiten zählt nicht als Besuch.', 12.5, 400, MUTED)
    c.text(20, 683, 'Zahl antippen: die Trainings dahinter anzeigen.', 12.5, 400, MUTED)
    return c.done()


def m06_anmelden():
    c = Phone('', nav=None)
    c.rect(0, 0, PW, 62, fill=BG)
    c.text(PW / 2, 190, 'Shotokai', 30, 700, ACC, anchor='middle')
    c.text(PW / 2, 216, 'Connect', 16, 400, MUTED, anchor='middle')
    c.text(28, 286, 'E-Mail', 13, 600, MUTED)
    c.field(24, 296, 312, '', 'marco.frei@beispiel.ch', h=48)
    c.text(28, 376, 'Passwort', 13, 600, MUTED)
    c.field(24, 386, 312, '', '••••••••••', h=48)
    c.button(24, 458, 312, 48, 'Anmelden')
    c.text(PW / 2, 544, 'Zugang verloren? Link per E-Mail senden', 13.5, 600, ACC, anchor='middle')
    c.text(PW / 2, 716, 'Nur für Mitglieder. Konten erstellt die Administration.', 12, 400, MUTED, anchor='middle')
    return c.done()


def m07_artikel():
    c = Phone('', back='Wiki', action='Bearbeiten', nav='wiki')
    c.text(20, 96, 'Mae-Geri: Hüfte und', 21, 700)
    c.text(20, 122, 'Standbein', 21, 700)
    x = c.badge(20, 136, 'Geprüft', 'ok')
    c.text(x + 2, 151.5, 'Version 3 · Freigabe TK, 02.12.2026', 12, 400, MUTED)
    c.rect(16, 168, 328, 52, fill=AMBL, r=10)
    c.text(30, 190, 'Version 4 wartet auf Prüfung.', 12.5, 600, AMB)
    c.text(30, 208, 'Ungeprüfte Fassung ansehen', 12.5, 600, ACC)
    c.text(20, 244, 'Anna Keller · erstellt 12.10.2026', 12.5, 400, MUTED)
    c.text(20, 262, 'zuletzt geändert 09.01.2027 von Jonas Meier', 12.5, 400, MUTED)
    c.line(20, 277, PW - 20, 277)
    c.text(20, 306, 'Ausgangslage', 17, 700)
    para = ['Der Mae-Geri ist ein gerader Fusstritt nach vorne.', 'In diesem Beitrag beschreibe ich, worauf ich beim',
            'Standbein und bei der Hüfte achte, und welche', 'Fehler ich bei mir selbst oft beobachte.']
    for i, l in enumerate(para):
        c.text(20, 332 + i * 21, l, 14, 400)
    c.rect(20, 424, 320, 150, fill='#DAD6CE', r=10)
    c.circle(180, 499, 24, fill=SURF)
    c.path('M173 487 L192 499 L173 511 Z', stroke=ACC, sw=1.5, fill=ACC)
    c.text(32, 562, 'Video · 0:42', 12, 600, SURF)
    c.text(20, 606, 'Standbein', 17, 700)
    c.text(20, 632, 'Das Knie des Standbeins bleibt leicht gebeugt …', 14, 400)
    x = 20
    for t in ['Mae-Geri', 'Kihon', 'Beinarbeit']:
        x = c.chip(x, 660, t, fill=ACCL, col=ACC, stroke=ACCL)
    c.text(PW - 20, 679, 'Versionen', 13, 600, ACC, anchor='end')
    return c.done()


def m08_suche():
    c = Phone('Wiki', action='Neuer Artikel', nav='wiki')
    c.rect(16, 72, 328, 44, fill=SURF, stroke=ACC, r=10, sw=1.5)
    c.circle(36, 93, 6, stroke=MUTED, sw=1.8)
    c.path('M40.5 97.5 L45 102', stroke=MUTED, sw=1.8)
    c.text(56, 99, 'Mae-Geri', 15, 400)
    x = 16
    for label, act in [('Alle', True), ('Geprüft', False), ('Ungeprüft', False)]:
        x = c.chip(x, 128, label, act)
    c.section(20, 184, 'Schlagwörter')
    x = c.chip(16, 194, 'Mae-Geri · 7 Artikel', fill=ACCL, col=ACC, stroke=ACCL)
    c.chip(x, 194, 'Mae-Geri Keage · 2', fill=ACCL, col=ACC, stroke=ACCL)
    c.text(20, 242, 'Auch gefunden für «Mae Geri» und «maegeri».', 12.5, 400, MUTED)
    c.section(20, 274, '9 Artikel')
    res = [('Mae-Geri: Hüfte und Standbein', 'ok', 'Geprüft', [('Der ', ''), ('Mae-Geri', 'hl'), (' ist ein gerader Fusstritt …', '')], 'Anna Keller · 09.01.2027'),
           ('Kihon für Erwachsene', 'ok', 'Geprüft', [('… danach zehnmal ', ''), ('Mae Geri', 'hl'), (' pro Seite, langsam …', '')], 'Eva Steiner · 21.11.2026'),
           ('Kumite: Distanz finden', 'warn', 'Ungeprüft', [('… kontern mit ', ''), ('Mae-Geri', 'hl'), (' oder Gyaku-Zuki …', '')], 'Jonas Meier · 03.01.2027'),
           ('Aufwärmen vor Beintechniken', 'warn', 'In Prüfung', [('… bevor wir ', ''), ('Mae-Geri', 'hl'), (' üben, die Hüfte …', '')], 'Mia Suter · 11.01.2027')]
    for i, (title, kind, badge, parts, meta) in enumerate(res):
        y = 286 + i * 98
        c.row(y, 98)
        c.text(20, y + 26, title, 15, 600)
        c.badge(PW - 16 - (tw(badge, 11.5, 600) + 16), y + 10, badge, kind)
        c.rich(20, y + 52, parts, 13.5)
        c.text(20, y + 78, meta, 12, 400, MUTED)
    return c.done()


def sessions_of(year, half):
    a, b = (datetime.date(year, 1, 1), datetime.date(year, 6, 30)) if half == 1 else (datetime.date(year, 7, 1), datetime.date(year, 12, 31))
    d, out = a, []
    while d <= b:
        if d.weekday() in (0, 1, 3):
            out.append(d)
        d += datetime.timedelta(days=1)
    return out


def m09_halbjahr():
    D = datetime.date
    holidays = {D(2027, 3, 29): 'Ostermontag', D(2027, 5, 6): 'Auffahrt', D(2027, 5, 17): 'Pfingstmontag'}
    breaks = [(D(2027, 2, 8), D(2027, 2, 19), 'Sportferien'), (D(2027, 4, 19), D(2027, 4, 30), 'Frühlingsferien')]
    all_s = sessions_of(2027, 1)
    in_break = [d for d in all_s if any(a <= d <= b for a, b, _ in breaks)]
    active = [d for d in all_s if d not in holidays and d not in in_break]
    c = Desk('Halbjahr planen', 'kalender', crumb='Kalender  ›  Halbjahr planen')
    X = SIDE + 32
    steps = [('1', 'Zeitraum', 'done'), ('2', 'Vorschau', 'now'), ('3', 'Erzeugen', 'todo')]
    x = X
    for n, label, st in steps:
        col = ACC if st != 'todo' else GREY
        c.circle(x + 12, 136, 12, fill=ACC if st == 'now' else SURF, stroke=col, sw=1.8)
        c.text(x + 12, 141, n, 12.5, 600, SURF if st == 'now' else col, anchor='middle')
        c.text(x + 32, 141, label, 14, 600 if st == 'now' else 400, INK if st != 'todo' else MUTED)
        x += 60 + tw(label, 14, 600)
        if n != '3':
            c.line(x - 18, 136, x + 6, 136, stroke=GREY, sw=1.5)
            x += 24
    # summary tiles
    tiles = [(str(len(active)), 'Trainings werden erzeugt', ACC), (str(len(holidays)), 'Feiertage ausgelassen', INK),
             (str(len(in_break)), 'Termine in Trainingspausen', INK), ('0', 'bestehende Trainings verändert', INK)]
    for i, (n, l, col) in enumerate(tiles):
        tx = X + i * 232
        c.card(tx, 172, 216, 84)
        c.text(tx + 18, 212, n, 28, 700, col)
        c.text(tx + 18, 238, l, 13, 400, MUTED)
    # left: rules
    c.card(X, 276, 448, 232)
    c.section(X + 20, 304, '1. Halbjahr 2027 · 1. Januar bis 30. Juni')
    c.text(X + 20, 334, 'Regelmässige Termine', 15, 600)
    for i, (wd, t, p) in enumerate([('Montag', '19:00–20:30', 'Turnhalle A'), ('Dienstag', '19:00–20:30', 'Turnhalle A'), ('Donnerstag', '19:00–20:30', 'Turnhalle B')]):
        y = 366 + i * 34
        c.marker(X + 28, y - 5, 'open')
        c.text(X + 46, y, wd, 14, 600)
        c.text(X + 170, y, t, 14, 400)
        c.text(X + 290, y, p, 14, 400, MUTED)
    c.line(X + 20, 448, X + 428, 448)
    c.text(X + 20, 472, 'Alle Trainings entstehen ohne Leitung und sind danach', 13, 400, MUTED)
    c.text(X + 20, 490, 'einzeln änderbar. Nochmals erzeugen verdoppelt nichts.', 13, 400, MUTED)
    # right: exceptions
    RX = X + 464
    c.card(RX, 276, 464, 232)
    c.section(RX + 20, 304, 'Ausgelassen und freiwillig')
    ex = [('Mo 29. März', 'Ostermontag', 'kein Training', 'cancelled'), ('Do 6. Mai', 'Auffahrt', 'kein Training', 'cancelled'),
          ('Mo 17. Mai', 'Pfingstmontag', 'kein Training', 'cancelled'),
          ('8.–19. Februar', 'Sportferien', '6 Termine freiwillig', 'optional'), ('19.–30. April', 'Frühlingsferien', '6 Termine freiwillig', 'optional')]
    for i, (d, why, res, kind) in enumerate(ex):
        y = 338 + i * 34
        c.marker(RX + 28, y - 5, kind)
        c.text(RX + 46, y, d, 14, 600)
        c.text(RX + 180, y, why, 14, 400)
        c.text(RX + 444, y, res, 13, 400, MUTED, anchor='end')
    # month strip
    c.card(X, 528, 928, 128)
    c.section(X + 20, 556, 'Trainings pro Monat')
    months = ['Januar', 'Februar', 'März', 'April', 'Mai', 'Juni']
    for i, mname in enumerate(months):
        mx = X + 20 + i * 150
        n = len([d for d in active if d.month == i + 1])
        opt = len([d for d in in_break if d.month == i + 1])
        c.text(mx, 588, mname, 14, 600)
        c.rect(mx, 600, 130, 10, fill=GREYL, r=5)
        c.rect(mx, 600, 130 * n / 14, 10, fill=ACC, r=5)
        c.text(mx, 634, f'{n} Trainings' + (f' · {opt} freiwillig' if opt else ''), 12.5, 400, MUTED)
    c.button(X, 684, 120, 44, 'Zurück', primary=False)
    c.button(X + 928 - 260, 684, 260, 44, f'{len(active)} Trainings erzeugen')
    c.text(X + 928 - 276, 711, 'Es wird noch nichts gespeichert.', 13, 400, MUTED, anchor='end')
    return c.done(), len(active), len(in_break)


def m10_monat():
    c = Desk('Januar 2027', 'kalender', crumb='Kalender')
    X = SIDE + 32
    x = X + 300
    for label, act in [('Monat', True), ('Liste', False)]:
        x = c.chip(x, 76, label, act)
    c.button(X + 470, 72, 150, 34, 'Halbjahr planen', primary=False, size=13)
    GX, GY, CW, CH = X, 124, 92, 104
    for i, wd in enumerate(['Mo', 'Di', 'Mi', 'Do', 'Fr', 'Sa', 'So']):
        c.text(GX + i * CW + 10, GY + 16, wd, 12, 600, MUTED)
    first = datetime.date(2026, 12, 28)
    S = {4: ('held', 'Eva S. · 13'), 5: ('held', 'Marco F. · 12'), 7: ('held', 'Peter G. · 15'),
         11: ('held', 'Eva S. · 14'), 12: ('held', 'Peter G. · 11'), 14: ('staffed', 'Marco F.'),
         18: ('open', 'offen'), 19: ('staffed', 'Marco F., Eva S.'), 21: ('cancelled', 'abgesagt'),
         25: ('open', 'offen'), 26: ('staffed', 'Peter G.'), 28: ('staffed', 'Marco F.')}
    for w in range(5):
        for dcol in range(7):
            d = first + datetime.timedelta(days=w * 7 + dcol)
            cx, cy = GX + dcol * CW, GY + 26 + w * CH
            inm = d.month == 1
            sel = inm and d.day == 18
            c.rect(cx, cy, CW - 6, CH - 6, fill=SURF if inm else BG, stroke=ACC if sel else LINE, r=8, sw=2 if sel else 1)
            today = inm and d.day == 14
            if today:
                c.circle(cx + 18, cy + 18, 12, fill=ACC)
            c.text(cx + 18, cy + 23, str(d.day), 13, 600 if today else 400, SURF if today else (INK if inm else GREY), anchor='middle')
            if inm and d.day in S:
                st, lab = S[d.day]
                c.marker(cx + 16, cy + 50, st)
                c.text(cx + 30, cy + 54, '19:00', 12.5, 600, MUTED if st == 'cancelled' else INK, deco='line-through' if st == 'cancelled' else None)
                for k, part in enumerate(lab.split(', ')):
                    c.text(cx + 10, cy + 73 + k * 15, part, 11.5, 400, AMB if st == 'open' else MUTED)
    # legend
    lx = GX
    for kind in ('open', 'staffed', 'held', 'cancelled'):
        c.status(lx, GY + 26 + 5 * CH + 14, kind, size=12.5)
        lx += 40 + tw(Canvas.STATUS[kind][0], 12.5, 600) + 24
    # side panel
    PX = X + 668
    c.card(PX, 124, 260, 604)
    c.text(PX + 20, 156, 'Mo 18. Januar', 18, 700)
    c.text(PX + 20, 178, '19:00–20:30 · Turnhalle A', 13.5, 400, MUTED)
    c.status(PX + 20, 200, 'open', size=12.5)
    c.line(PX + 20, 222, PX + 240, 222)
    c.section(PX + 20, 248, 'Leitung zuordnen')
    c.text(PX + 240, 248, 'GEPLANT', 10.5, 600, MUTED, anchor='end', spacing='0.6')
    leaders = [('Eva Steiner', '9', False, None), ('Marco Frei', '11', False, None), ('Peter Graf', '8', True, None),
               ('Tim Baumann', '2', False, 'Assistenz'), ('Sara Vogel', '0', False, 'abwesend')]
    for i, (n, cnt, ch, note) in enumerate(leaders):
        y = 262 + i * 50
        off = note == 'abwesend'
        c.checkbox(PX + 20, y + 10, ch)
        c.text(PX + 54, y + 22, n, 14.5, 600 if ch else 400, GREY if off else INK)
        if note:
            c.text(PX + 54, y + 39, note, 11.5, 400, MUTED)
        c.text(PX + 240, y + 27, cnt, 14.5, 600, GREY if off else ACC, anchor='end')
        c.line(PX + 20, y + 50, PX + 240, y + 50)
    c.text(PX + 20, 540, 'Geplant: Trainings als Leitung', 12, 400, MUTED)
    c.text(PX + 20, 557, 'in diesem Halbjahr.', 12, 400, MUTED)
    c.button(PX + 20, 584, 220, 42, 'Speichern')
    c.button(PX + 20, 634, 220, 38, 'Verschieben', primary=False, size=14)
    c.button(PX + 20, 680, 220, 38, 'Absagen', primary=False, size=14, danger=True)
    return c.done()


def m11_editor():
    c = Desk('Artikel bearbeiten', 'wiki', crumb='Wiki  ›  Mae-Geri: Hüfte und Standbein', user='Jonas Meier')
    X = SIDE + 32
    c.card(X, 124, 640, 604)
    c.text(X + 24, 166, 'Mae-Geri: Hüfte und Standbein', 22, 700)
    c.line(X + 24, 184, X + 616, 184)
    tx = X + 24
    for lab, w in [('F', 600), ('K', 400), ('H1', 600), ('H2', 600), ('• Liste', 400), ('Tabelle', 400), ('Link', 400), ('Bild', 400), ('Video', 400)]:
        ww = tw(lab, 13, 600) + 18
        c.rect(tx, 196, ww, 30, fill=GREYL, r=6)
        c.text(tx + ww / 2, 216, lab, 13, w, anchor='middle')
        tx += ww + 6
    c.line(X + 24, 238, X + 616, 238)
    c.text(X + 24, 274, 'Ausgangslage', 18, 700)
    lines = ['Der Mae-Geri ist ein gerader Fusstritt nach vorne. In diesem Beitrag beschreibe ich,',
             'worauf ich beim Standbein und bei der Hüfte achte, und welche Fehler ich bei mir',
             'selbst oft beobachte.']
    for i, l in enumerate(lines):
        c.text(X + 24, 302 + i * 22, l, 14.5, 400)
    c.rect(X + 24, 370, 280, 150, fill='#DAD6CE', r=10)
    c.circle(X + 164, 445, 24, fill=SURF)
    c.path(f'M{X+157} 433 L{X+176} 445 L{X+157} 457 Z', stroke=ACC, sw=1.5, fill=ACC)
    c.text(X + 36, 508, 'mae-geri-seitlich.mp4 · 0:42 · 18 MB', 12, 600, SURF)
    c.text(X + 324, 396, 'Bild oder Video hier ablegen,', 13, 400, MUTED)
    c.text(X + 324, 414, 'oder einen Link einfügen.', 13, 400, MUTED)
    c.text(X + 324, 444, 'Erlaubt: JPG, PNG, MP4 bis 50 MB.', 12.5, 400, MUTED)
    c.text(X + 324, 462, 'Lange Videos bitte verlinken.', 12.5, 400, MUTED)
    c.text(X + 24, 556, 'Standbein', 18, 700)
    c.text(X + 24, 584, 'Das Knie des Standbeins bleibt leicht gebeugt. Siehe auch', 14.5, 400)
    c.text(X + 24 + tw('Das Knie des Standbeins bleibt leicht gebeugt. Siehe auch ', 14.5), 584, 'Kihon für Erwachsene', 14.5, 600, ACC, deco='underline')
    c.rect(X + 24, 606, 2, 20, fill=ACC)
    c.text(X + 24, 690, 'Automatisch gespeichert um 20:14 · basiert auf Version 3', 12.5, 400, MUTED)
    # right column
    RX = X + 664
    c.card(RX, 124, 264, 148)
    c.section(RX + 20, 152, 'Stand')
    c.badge(RX + 20, 164, 'In Änderung', 'warn')
    c.text(RX + 20, 210, 'Version 4, ungeprüft', 14, 600)
    c.text(RX + 20, 232, 'Die freigegebene Version 3', 12.5, 400, MUTED)
    c.text(RX + 20, 250, 'bleibt für alle sichtbar.', 12.5, 400, MUTED)
    c.card(RX, 288, 264, 196)
    c.section(RX + 20, 316, 'Schlagwörter')
    x = RX + 20
    for t in ['Mae-Geri  ×', 'Kihon  ×']:
        x = c.chip(x, 328, t, fill=ACCL, col=ACC, stroke=ACCL)
    c.chip(RX + 20, 364, 'Beinarbeit  ×', fill=ACCL, col=ACC, stroke=ACCL)
    c.rect(RX + 20, 404, 224, 36, fill=SURF, stroke=ACC, r=8, sw=1.5)
    c.text(RX + 32, 427, 'mae geri', 14, 400)
    c.rect(RX + 20, 442, 224, 34, fill=ACCL, r=8)
    c.text(RX + 32, 464, 'Mae-Geri · schon vergeben', 12.5, 600, ACC)
    c.card(RX, 500, 264, 96)
    c.checkbox(RX + 20, 518, True)
    c.text(RX + 52, 534, 'Ich darf dieses Material', 12.5, 400)
    c.text(RX + 52, 552, 'verwenden. Abgebildete', 12.5, 400)
    c.text(RX + 52, 570, 'Personen sind einverstanden.', 12.5, 400)
    c.button(RX, 616, 264, 44, 'Zur Prüfung einreichen')
    c.button(RX, 670, 264, 40, 'Speichern', primary=False, size=14)
    return c.done()


def m12_review():
    c = Desk('Prüfung', 'pruefung', crumb='Technische Kommission')
    X = SIDE + 32
    c.card(X, 124, 272, 604)
    c.section(X + 20, 152, '3 warten auf Prüfung')
    q = [('Mae-Geri: Hüfte und Standbein', 'Version 4 · Jonas Meier', 'seit 5 Tagen', True),
         ('Kata Heian Shodan: Ablauf', 'neu · David Wyss', 'seit 12 Tagen', False),
         ('Aufwärmen vor Beintechniken', 'neu · Mia Suter', 'seit 3 Tagen', False)]
    for i, (t, m, age, sel) in enumerate(q):
        y = 166 + i * 84
        if sel:
            c.rect(X + 8, y, 256, 76, fill=ACCL, r=8)
        c.text(X + 20, y + 26, t, 13.5, 600)
        c.text(X + 20, y + 46, m, 12.5, 400, MUTED)
        c.text(X + 20, y + 64, age, 12, 600, AMB if 'seit 12' in age else MUTED)
        if not sel:
            c.line(X + 20, y + 80, X + 252, y + 80)
    MX = X + 288
    c.card(MX, 124, 640, 396)
    c.text(MX + 24, 160, 'Mae-Geri: Hüfte und Standbein', 19, 700)
    c.text(MX + 24, 184, 'Vergleich: Version 3 (freigegeben am 02.12.2026) mit Version 4 von Jonas Meier, 09.01.2027', 12.5, 400, MUTED)
    c.line(MX + 24, 200, MX + 616, 200)
    c.text(MX + 24, 232, 'Standbein', 16, 700)
    c.rich(MX + 24, 262, [('Das Knie des Standbeins bleibt ', ''), ('gestreckt', 'del'), (' ', ''), ('leicht gebeugt', 'ins'), ('. Die Ferse bleibt', '')], 14)
    c.rich(MX + 24, 286, [('am Boden. ', ''), ('Siehe auch Kihon für Erwachsene.', 'ins')], 14)
    c.text(MX + 24, 328, 'Hüfte', 16, 700)
    c.rich(MX + 24, 358, [('Die Hüfte schiebt nach vorne, bevor das Bein streckt. ', '')], 14)
    c.rich(MX + 24, 382, [('Ich stelle mir dabei vor, eine Tür mit dem Fuss aufzustossen.', 'ins')], 14)
    c.rect(MX + 24, 412, 280, 84, fill='#DAD6CE', r=10)
    c.badge(MX + 36, 424, 'Neu in Version 4', 'ok')
    c.text(MX + 36, 482, 'mae-geri-seitlich.mp4 · 0:42', 12, 600, SURF)
    c.text(MX + 324, 446, '2 Stellen geändert, 2 ergänzt,', 13, 400, MUTED)
    c.text(MX + 324, 464, '1 Video neu.', 13, 400, MUTED)
    # decision
    c.card(MX, 536, 640, 192)
    c.rect(MX + 20, 552, 600, 44, fill=ACCL, r=8)
    c.text(MX + 36, 571, 'Grundsatz: nur grobe technische Fehler korrigieren.', 13, 600, ACC)
    c.text(MX + 36, 588, 'Persönliche Sichtweisen, Trainingsansätze und Stil bleiben.', 12.5, 400, ACC)
    c.field(MX + 20, 610, 600, 'Begründung (nötig, wenn du zurückgibst)', placeholder=True, h=48)
    c.button(MX + 20, 672, 200, 42, 'Version 4 freigeben')
    c.button(MX + 232, 672, 230, 42, 'Mit Begründung zurückgeben', primary=False, size=14)
    c.text(MX + 478, 689, 'Der Entscheid wird mit', 12, 400, MUTED)
    c.text(MX + 478, 705, 'Name und Zeit gespeichert.', 12, 400, MUTED)
    return c.done()


def m13_personen():
    c = Desk('Personen und Rollen', 'verwaltung', crumb='Verwaltung', user='Peter Graf')
    X = SIDE + 32
    x = X
    for label, act in [('Alle · 142', True), ('Aktiv · 131', False), ('Ausgetreten · 11', False), ('Mit Rollen · 14', False)]:
        x = c.chip(x, 124, label, act)
    c.button(X + 928 - 300, 120, 130, 36, 'Importieren', primary=False, size=13.5)
    c.button(X + 928 - 160, 120, 160, 36, 'Person hinzufügen', size=13.5)
    c.card(X, 172, 928, 556)
    cols = [(X + 24, 'NAME'), (X + 230, 'STATUS'), (X + 400, 'ROLLEN'), (X + 760, 'LETZTE ANMELDUNG')]
    for cx, lab in cols:
        c.text(cx, 202, lab, 11, 600, MUTED, spacing='0.6')
    c.line(X, 216, X + 928, 216)
    rows = [('Anna Keller', 'Aktiv', ['Mitglied'], '12.01.2027'),
            ('David Wyss', 'Aktiv', ['Mitglied'], '10.01.2027'),
            ('Eva Steiner', 'Aktiv', ['Mitglied', 'Trainingsleitung', 'Gremium', 'TK'], '14.01.2027'),
            ('Jonas Meier', 'Aktiv', ['Mitglied', 'TK'], '09.01.2027'),
            ('Marco Frei', 'Aktiv', ['Mitglied', 'Trainingsleitung', 'Gremium'], '14.01.2027'),
            ('Nina Roth', 'Ausgetreten', [], 'gesperrt'),
            ('Peter Graf', 'Aktiv', ['Mitglied', 'Trainingsleitung', 'Gremium', 'Administration'], '14.01.2027'),
            ('Sara Vogel', 'Aktiv', ['Mitglied', 'Trainingsleitung'], 'vor 7 Monaten'),
            ('Tim Baumann', 'Aktiv', ['Mitglied', 'TL-Assistenz', 'Gremium'], '11.01.2027')]
    for i, (n, st, roles, last) in enumerate(rows):
        y = 216 + i * 52
        c.text(X + 24, y + 32, n, 14.5, 600)
        if st == 'Aktiv':
            c.badge(X + 230, y + 16, 'Aktiv', 'ok')
        else:
            c.badge(X + 230, y + 16, st, 'off')
        rx = X + 400
        if not roles:
            c.text(rx, y + 32, 'keine · Austritt 31.12.2026 · bleibt in Auswertungen', 12.5, 400, MUTED)
        for r in roles:
            kind = 'info' if r != 'Administration' else 'warn'
            rx = c.badge(rx, y + 16, r, kind if r != 'Mitglied' else 'off')
        warn = last == 'vor 7 Monaten'
        c.text(X + 760, y + 32, last, 13.5, 600 if warn else 400, AMB if warn else (MUTED if last == 'gesperrt' else INK))
        if warn:
            c.text(X + 760 + tw(last, 13.5, 600) + 8, y + 32, 'prüfen', 12, 600, AMB)
        c.line(X + 24, y + 52, X + 904, y + 52)
    c.text(X + 24, 708, 'Rollen lassen sich kombinieren. Jede Änderung wird mit Name und Zeit gespeichert.', 12.5, 400, MUTED)
    return c.done()


SCREENS = [
    ('01-anmelden', m06_anmelden), ('02-start', m01_start), ('03-kalender-liste', m02_kalender),
    ('04-training', m03_training), ('05-anwesenheit', m04_anwesenheit), ('06-auswertung', m05_auswertung),
    ('07-kalender-monat', m10_monat), ('08-halbjahr-planen', m09_halbjahr),
    ('09-wiki-suche', m08_suche), ('10-wiki-artikel', m07_artikel), ('11-wiki-editor', m11_editor),
    ('12-wiki-pruefung', m12_review), ('13-personen-rollen', m13_personen),
]

if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    for name, fn in SCREENS:
        res = fn()
        svg = res[0] if isinstance(res, tuple) else res
        (OUT / f'{name}.svg').write_text(svg, encoding='utf-8')
        if isinstance(res, tuple):
            print(name, 'active sessions', res[1], 'in breaks', res[2])
    print('wrote', len(SCREENS), 'mockups to', OUT)
