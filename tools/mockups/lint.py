"""Checks the generated mockups for text that overflows its container or collides with a neighbour.

Usage: python3 tools/mockups/lint.py     (exit code 1 when something is flagged)
"""
import pathlib
import re
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from metrics import tw  # noqa: E402

NS = '{http://www.w3.org/2000/svg}'
MOCK = pathlib.Path(__file__).resolve().parents[2] / 'docs' / 'Mockups'
SLACK = 1.04   # other fonts run a little wider


def boxes(svg):
    root = ET.parse(svg).getroot()
    g = root.find(f'{NS}g')
    texts, rects = [], []
    for el in g:
        if el.tag == f'{NS}text':
            x, y, size = float(el.get('x')), float(el.get('y')), float(el.get('font-size'))
            w = tw(el.text or '', size, int(el.get('font-weight', 400))) * SLACK
            if el.get('letter-spacing'):
                w += float(el.get('letter-spacing')) * len(el.text or '')
            a = el.get('text-anchor', 'start')
            x0 = x if a == 'start' else (x - w if a == 'end' else x - w / 2)
            texts.append(dict(t=el.text or '', x0=x0, x1=x0 + w, raw=x0 + w / SLACK, y=y, size=size, anchor=a, ax=x))
        elif el.tag == f'{NS}rect':
            rects.append(tuple(float(el.get(k)) for k in ('x', 'y', 'width', 'height')))
    return texts, rects


def check(svg):
    texts, rects = boxes(svg)
    frame = max(rects, key=lambda r: r[2] * r[3])
    out = []
    for t in texts:
        if t['x0'] < frame[0] + 6 or t['x1'] > frame[0] + frame[2] - 6:
            out.append(f'outside the screen: "{t["t"]}" ({t["x0"]:.0f}..{t["x1"]:.0f})')
        # tightest rect around the text's anchor point
        cy = t['y'] - t['size'] * 0.35
        # highlight boxes behind single words are not containers
        inside = [r for r in rects if r[0] <= t['ax'] <= r[0] + r[2] and r[1] <= cy <= r[1] + r[3] and r[3] > t['size'] * 1.6]
        if inside:
            r = min(inside, key=lambda r: r[2] * r[3])
            if r[2] < frame[2] and (t['x0'] < r[0] - 0.5 or t['x1'] > r[0] + r[2] + 0.5) and r[3] > t['size']:
                out.append(f'wider than its box: "{t["t"]}" ({t["x1"] - t["x0"]:.0f} in {r[2]:.0f})')
    for i, a in enumerate(texts):
        for b in texts[i + 1:]:
            if abs(a['y'] - b['y']) < min(a['size'], b['size']) * 0.8 and a['x0'] < b['x1'] - 1 and b['x0'] < a['x1'] - 1:
                # sequential parts of one rich line touch on purpose
                if b['x0'] >= a['raw'] - 1 or a['x0'] >= b['raw'] - 1:
                    continue
                out.append(f'collide: "{a["t"]}" and "{b["t"]}"')
    return out


if __name__ == '__main__':
    bad = 0
    for svg in sorted(MOCK.glob('*.svg')):
        for msg in check(svg):
            bad += 1
            print(f'{svg.name}: {msg}')
    print('checked', len(list(MOCK.glob("*.svg"))), 'mockups,', bad, 'flagged')
    sys.exit(1 if bad else 0)
