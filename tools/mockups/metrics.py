"""Text widths from a TrueType font, read with the standard library only.

Used by generate.py to size chips and place text, and by lint.py to find overflows.
Falls back to an estimate when the font file is not there.
"""
import pathlib
import struct

CANDIDATES = [
    '/usr/share/fonts/truetype/ubuntu/UbuntuSans[wdth,wght].ttf',
    '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
]


class Font:
    def __init__(self, path):
        d = pathlib.Path(path).read_bytes()
        n = struct.unpack('>H', d[4:6])[0]
        tabs = {}
        for i in range(n):
            tag, _, off, length = struct.unpack('>4sIII', d[12 + 16 * i:28 + 16 * i])
            tabs[tag.decode()] = (off, length)
        self.upm = struct.unpack('>H', d[tabs['head'][0] + 18:tabs['head'][0] + 20])[0]
        nh = struct.unpack('>H', d[tabs['hhea'][0] + 34:tabs['hhea'][0] + 36])[0]
        ho = tabs['hmtx'][0]
        self.adv = [struct.unpack('>H', d[ho + 4 * i:ho + 4 * i + 2])[0] for i in range(nh)]
        self.cmap = {}
        co = tabs['cmap'][0]
        for i in range(struct.unpack('>H', d[co + 2:co + 4])[0]):
            pid, eid, sub = struct.unpack('>HHI', d[co + 4 + 8 * i:co + 12 + 8 * i])
            so = co + sub
            fmt = struct.unpack('>H', d[so:so + 2])[0]
            if fmt == 4 and pid in (0, 3):
                segx2 = struct.unpack('>H', d[so + 6:so + 8])[0]
                seg = segx2 // 2
                ends = struct.unpack(f'>{seg}H', d[so + 14:so + 14 + segx2])
                p = so + 16 + segx2
                starts = struct.unpack(f'>{seg}H', d[p:p + segx2])
                deltas = struct.unpack(f'>{seg}h', d[p + segx2:p + 2 * segx2])
                ro = p + 2 * segx2
                ranges = struct.unpack(f'>{seg}H', d[ro:ro + segx2])
                for s in range(seg):
                    for ch in range(starts[s], ends[s] + 1):
                        if ch == 0xFFFF:
                            continue
                        if ranges[s] == 0:
                            g = (ch + deltas[s]) & 0xFFFF
                        else:
                            a = ro + 2 * s + ranges[s] + 2 * (ch - starts[s])
                            g = struct.unpack('>H', d[a:a + 2])[0]
                            if g:
                                g = (g + deltas[s]) & 0xFFFF
                        if g:
                            self.cmap[ch] = g
                break

    def width(self, text, size, weight=400):
        total = 0
        for ch in text:
            g = self.cmap.get(ord(ch))
            a = self.adv[min(g, len(self.adv) - 1)] if g is not None else self.upm * 0.55
            total += a
        return total / self.upm * size * (1.06 if weight >= 600 else 1.0)


def load():
    for p in CANDIDATES:
        if pathlib.Path(p).exists():
            try:
                return Font(p)
            except Exception:
                pass
    return None


FONT = load()


def tw(text, size, weight=400):
    if FONT:
        return FONT.width(text, size, weight)
    return len(text) * size * (0.60 if weight >= 600 else 0.56)
