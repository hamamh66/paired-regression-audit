"""Figures for the extension analyses (contract, mechanism, verdicts).
Reads regimes.csv and verdicts.csv written by extensions.py. H. Hamam."""
import csv
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor

ink = '#142D45'; teal = '#00796F'; red = '#B54423'; grey = '#66798B'; grid = '#D5DFE5'; pale = '#EEF3F6'; gold = '#C28A1B'

def line(a, b, x, y, col=grid, w=1, dash=None):
    c.setStrokeColor(HexColor(col)); c.setLineWidth(w); c.setDash(dash or [])
    c.line(a, b, x, y); c.setDash([])

def t(x, y, v, size=11, col=ink, b=False, align=0, it=False):
    c.setFillColor(HexColor(col))
    c.setFont('Helvetica-Bold' if b else ('Helvetica-Oblique' if it else 'Helvetica'), size)
    [c.drawString, c.drawCentredString, c.drawRightString][align](x, y, str(v))

def dot(x, y, col, r=3):
    c.setFillColor(HexColor(col)); c.circle(x, y, r, fill=1, stroke=0)

def box(x, y, w, h, fill=pale, edge=None, r=6):
    c.setFillColor(HexColor(fill)); c.setStrokeColor(HexColor(edge or fill)); c.setLineWidth(1)
    c.roundRect(x, y, w, h, r, fill=1, stroke=1)

def arrow(x0, y, x1, col=ink):
    line(x0, y, x1 - 5, y, col, 1.6)
    c.setFillColor(HexColor(col)); p = c.beginPath()
    p.moveTo(x1, y); p.lineTo(x1 - 8, y + 4.5); p.lineTo(x1 - 8, y - 4.5); p.close(); c.drawPath(p, fill=1, stroke=0)

def read(name): return list(csv.DictReader(open(name + '.csv')))

def contract():
    """Schematic of the reporting contract with the digit 4 numbers of the opening example."""
    global c
    c = Canvas('contract.pdf', pagesize=(700, 208), invariant=True); c.setAuthor('H. Hamam')
    cols = [(6, 196, 'Paired evaluation', 'available only temporarily'),
            (252, 196, 'Retained report', 'what survives the update'),
            (498, 196, 'Later audit', 'no access to individual cases')]
    for x, w, head, sub in cols:
        box(x, 8, w, 192, pale)
        t(x + 12, 180, head, 13, ink, True); t(x + 12, 165, sub, 9.5, grey)
    arrow(206, 104, 248); arrow(452, 104, 494)
    # Left: paired outcomes for one class.
    x = 18
    t(x, 143, 'Digit 4, 181 cases', 10.5, ink, True)
    for j, (lab, v, col) in enumerate([('correct before and after', 165, teal), ('correct, now wrong', 4, red),
                                       ('wrong, now correct', 4, teal), ('wrong before and after', 8, grey)]):
        y = 124 - 19 * j
        dot(x + 5, y + 3.5, col, 4); t(x + 16, y, lab, 10); t(x + 172, y, v, 10.5, ink, True, 2)
    line(x, 56, x + 172, 56)
    t(x, 40, 'Old and new outputs exist', 9.5, grey); t(x, 27, 'side by side only here.', 9.5, grey)
    # Middle: the report.
    x = 264
    rows = [('Class sizes', 'n = 181', ink), ('Correct before, after', '169, 169', ink),
            ('Total of new errors', 'T = 84', teal), ('k class loss counts', 'selected', red)]
    for j, (lab, v, col) in enumerate(rows):
        y = 137 - 25 * j
        box(x, y - 7, 172, 21, '#FFFFFF', grid, 4)
        t(x + 7, y, lab, 9.5, col, True); t(x + 165, y, v, 9.5, col, False, 2)
    t(x, 40, 'One row per class for the margins,', 9.5, grey); t(x, 27, 'one total, and k selected counts.', 9.5, grey)
    # Right: what the auditor can conclude for digit 4.
    x = 510; scale = 172 / 12.0
    def rng(y, lo, hi, lab, col):
        t(x, y + 11, lab, 9.5, ink)
        line(x, y, x + 172, y, grid, 5)
        if hi > lo: line(x + lo * scale, y, x + hi * scale, y, col, 5)
        else: dot(x + lo * scale, y, col, 4.5)
    rng(128, 0, 12, 'Margins only: 0 to 12 losses', grey)
    rng(94, 0, 12, 'With the total: 0 to 12 losses', teal)
    rng(60, 4, 4, 'With its own count: exactly 4', red)
    for v in [0, 4, 8, 12]: t(x + v * scale, 40, v, 9, grey, False, 1)
    t(x, 22, 'Regressions in digit 4', 9.5, grey)
    c.save()

def mechanism():
    """Width profile of Proposition 1 and the regime of each benchmark comparison."""
    global c
    c = Canvas('mechanism.pdf', pagesize=(700, 262), invariant=True); c.setAuthor('H. Hamam')
    t(5, 242, 'A   Interval width as the total varies', 14, ink, True)
    t(366, 242, 'B   What the total achieves', 14, ink, True)
    t(5, 222, 'Three classes with capacities 4, 6 and 3  /  width in counts', 10.5)
    x0, y0, sx, sy = 44, 52, 22.0, 24.0
    w = [4, 6, 3]; V = sum(w)
    for v in range(0, 7):
        line(x0, y0 + sy * v, x0 + sx * V, y0 + sy * v); t(x0 - 8, y0 + sy * v - 4, v, 10, grey, False, 2)
    for z in range(0, V + 1): t(x0 + sx * z, y0 - 16, z, 10, grey, False, 1)
    t(x0 + sx * V, y0 - 32, 'Total of excess losses', 10, ink, False, 2)
    c.setFillColor(HexColor('#F6E9DF')); c.rect(x0 + sx * 5 - 5, y0, 10, sy * 6.3, fill=1, stroke=0)
    t(x0 + sx * 5, y0 + sy * 6.45, 'observed total', 9, red, False, 1)
    for i, col in [(0, grey), (2, gold), (1, teal)]:
        pts = [(x0 + sx * z, y0 + sy * min(w[i], V - w[i], z, V - z)) for z in range(V + 1)]
        for (a, b), (p, q) in zip(pts, pts[1:]): line(a, b, p, q, col, 2)
        for a, b in pts: dot(a, b, col, 2.6)
    for x, col, name in [(60, teal, 'Capacity 6'), (150, grey, 'Capacity 4'), (240, gold, 'Capacity 3')]:
        dot(x, 9, col, 4); t(x + 9, 5, name, 10.5)
    # Panel B: stacked bars of regimes.
    rows = read('regimes'); names = ['Iris', 'Wine', 'WDBC', 'Digits']
    t(366, 222, 'Share of accuracy-ordered comparisons (%)', 10.5)
    bx, bw = 424, 262
    for v in range(0, 101, 25):
        xx = bx + bw * v / 100; line(xx, 62, xx, 204); t(xx, 46, v, 10, grey, False, 1)
    for j, d in enumerate(names):
        r = [v for v in rows if v['dataset'] == d]; y = 176 - 36 * j; x = bx
        t(bx - 8, y + 6, d, 11, ink, True, 2)
        for g, col in [('identified', teal), ('tightened', '#7FBDB7'), ('unchanged', grey)]:
            k = sum(v['regime'] == g for v in r); ww = bw * k / len(r)
            c.setFillColor(HexColor(col)); c.rect(x, y, ww, 20, fill=1, stroke=0)
            if ww > 22: t(x + ww / 2, y + 6, k, 9.5, '#FFFFFF' if col != '#7FBDB7' else ink, True, 1)
            x += ww
    for x, col, name in [(372, teal, 'All counts identified'), (504, '#7FBDB7', 'Widest interval shorter'), (654, grey, 'No gain')]:
        dot(x, 9, col, 4); t(x + 9, 5, name, 10.5)
    c.save()

def verdicts():
    """Unresolved class verdicts against a regression ceiling."""
    global c
    rows = read('verdicts'); names = ['Iris', 'Wine', 'WDBC', 'Digits']
    def share(sel):
        z = [v for v in rows if sel(v)]
        return 100 * sum(float(v['unresolved']) for v in z) / sum(int(v['classes']) for v in z)
    c = Canvas('verdicts.pdf', pagesize=(710, 272), invariant=True); c.setAuthor('H. Hamam')
    t(5, 249, 'A   Verdicts left open at a 2% ceiling', 14, ink, True)
    t(356, 249, 'B   Verdicts left open as counts are retained', 14, ink, True)
    t(4, 229, 'Unresolved class verdicts (%)', 11); t(356, 229, 'Digits  /  unresolved class verdicts (%)', 11)
    for v in range(0, 81, 20):
        y = 46 + 2.1 * v
        for a, b in [(77, 316), (389, 693)]:
            line(a, y, b, y); t(a - 7, y - 4, v, 10, grey, False, 2)
    for i, d in enumerate(names):
        x = 106 + i * 60; t(x, 28, d, 11, ink, True, 1)
        for k, info in enumerate(['margins', '0']):
            v = share(lambda r: r['dataset'] == d and r['ceiling'] == '0.02' and r['info'] == info)
            c.setFillColor(HexColor([grey, teal][k])); c.rect(x - 18 + k * 19, 46, 17, v * 2.1, fill=1, stroke=0)
            t(x - 10 + k * 20, 50 + v * 2.1, '%.0f' % v, 9, ink, False, 1)
    for ceil, col, key in [('0.01', red, 'unresolved'), ('0.02', teal, 'unresolved'), ('0.05', gold, 'unresolved'), ('0.02', grey, 'uniform')]:
        for j in range(10):
            z = [v for v in rows if v['dataset'] == 'Digits' and v['ceiling'] == ceil and v['info'] == str(j)]
            v = 100 * sum(float(r[key]) for r in z) / sum(int(r['classes']) for r in z)
            x = 389 + 33.5 * j; y = 46 + 2.1 * v
            if j: line(a, b, x, y, col, 1.8, [4, 3] if key == 'uniform' else None)
            dot(x, y, col, 2.9); a, b = x, y
            if ceil == '0.01': t(x, 30, j, 10, ink, False, 1)
    for x, col, name in [(29, grey, 'Margins'), (120, teal, 'Plus total')]:
        dot(x, 10, col, 4); t(x + 9, 6, name, 11)
    for x, col, name in [(365, red, '1%'), (410, teal, '2%'), (455, gold, '5%'), (500, grey, '2%, uniform subsets')]:
        dot(x, 10, col, 4); t(x + 9, 6, name, 11)
    t(693, 229, 'Class counts retained', 10, ink, False, 2)
    c.save()

if __name__ == '__main__':
    contract(); mechanism(); verdicts()
