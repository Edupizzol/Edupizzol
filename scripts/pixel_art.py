"""Gera os SVGs em pixel art do README (header, inventario e separador).

Uso: python scripts/pixel_art.py PASTA_COM_ICONES_DEVICON
A pasta deve ter python.svg, java.svg, cplusplus.svg, pytorch.svg, docker.svg e archlinux.svg.
"""
import random
import re
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"

INK, NIGHT, PANEL = "#14121f", "#1e1b2e", "#282a36"
WHITE, SHELL, SHADE = "#f8f8f2", "#d9d6f5", "#a9a3d6"
PURPLE, DPURPLE = "#bd93f9", "#7a55c7"
CYAN, GREEN, DGREEN = "#8be9fd", "#50fa7b", "#2aa850"
PINK, RED = "#ff79c6", "#ff5555"
GOLD, DGOLD, LGOLD = "#f1c84b", "#b07a1e", "#fff0a8"
WOOD, DWOOD, LWOOD = "#9a6236", "#5c3820", "#c08850"

FONT = {
    "A": ".###. #...# #...# ##### #...# #...# #...#",
    "C": ".#### #.... #.... #.... #.... #.... .####",
    "D": "####. #...# #...# #...# #...# #...# ####.",
    "E": "##### #.... #.... ####. #.... #.... #####",
    "H": "#...# #...# #...# ##### #...# #...# #...#",
    "I": "### .#. .#. .#. .#. .#. ###",
    "J": "..### ...#. ...#. ...#. ...#. #..#. .##..",
    "L": "#... #... #... #... #... #... ####",
    "M": "#...# ##.## #.#.# #.#.# #...# #...# #...#",
    "O": ".###. #...# #...# #...# #...# #...# .###.",
    "P": "####. #...# #...# ####. #.... #.... #....",
    "R": "####. #...# #...# ####. #.#.. #..#. #...#",
    "T": "##### ..#.. ..#.. ..#.. ..#.. ..#.. ..#..",
    "U": "#...# #...# #...# #...# #...# #...# .###.",
    "a": ".... .... .##. ...# .### #..# .###",
    "\u00e1": "..#. .#.. .##. ...# .### #..# .###",
    "c": ".... .... .### #... #... #... .###",
    "d": "...# ...# .### #..# #..# #..# .###",
    "e": ".... .... .##. #..# #### #... .###",
    "g": ".... .... .### #..# #..# #..# .### ...# .##.",
    "h": "#... #... ###. #..# #..# #..# #..#",
    "i": "# . # # # # #",
    "k": "#... #... #..# #.#. ##.. #.#. #..#",
    "l": "# # # # # # #",
    "n": ".... .... ###. #..# #..# #..# #..#",
    "o": ".... .... .##. #..# #..# #..# .##.",
    "r": "... ... #.# ##. #.. #.. #..",
    "s": ".... .... .### #... .##. ...# ###.",
    "t": ".#. .#. ### .#. .#. .#. .##",
    "u": ".... .... #..# #..# #..# #..# .###",
    "v": "..... ..... #...# #...# #...# .#.#. ..#..",
    "x": "..... ..... #...# .#.#. ..#.. .#.#. #...#",
    "y": ".... .... #..# #..# #..# #..# .### ...# .##.",
    "!": "# # # # # . #",
    "+": "..... ..... ..#.. ..#.. ##### ..#.. ..#..",
    "\u00b7": ".. .. .. ## ## .. ..",
    " ": "..",
}


class Grid:
    """Camada de pixels; cada celula tem uma unica cor chapada."""

    def __init__(self):
        self.px = {}

    def rect(self, x, y, w, h, c):
        for j in range(y, y + h):
            for i in range(x, x + w):
                self.px[i, j] = c

    def blob(self, x, y, w, h, cut, c):
        """Retangulo com cantos em degraus; cut[i] = recuo da linha i."""
        for j in range(h):
            k = min(j, h - 1 - j)
            r = cut[k] if k < len(cut) else 0
            self.rect(x + r, y + j, w - 2 * r, 1, c)

    def art(self, x, y, rows, colors):
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch in colors:
                    self.px[x + i, y + j] = colors[ch]

    def text(self, s, x, y, c, k=1, gap=1):
        for ch in s:
            rows = FONT[ch].split()
            for j, row in enumerate(rows):
                for i, v in enumerate(row):
                    if v == "#":
                        self.rect(x + i * k, y + j * k, k, k, c)
            x += (len(rows[0]) + gap) * k

    def svg(self):
        left, by = dict(self.px), {}
        for x, y in sorted(left, key=lambda p: (p[1], p[0])):
            c = left.get((x, y))
            if c is None:
                continue
            w = h = 1
            while left.get((x + w, y)) == c:
                w += 1
            while all(left.get((x + i, y + h)) == c for i in range(w)):
                h += 1
            for j in range(h):
                for i in range(w):
                    del left[x + i, y + j]
            by.setdefault(c, []).append(f"M{x} {y}h{w}v{h}h-{w}z")
        return "".join(f'<path fill="{c}" d="{"".join(d)}"/>' for c, d in by.items())


def width(s, k=1, gap=1):
    return sum((len(FONT[c].split()[0]) + gap) * k for c in s) - gap * k


def document(w, h, title, body, style=""):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w * 4}" height="{h * 4}" '
        f'shape-rendering="crispEdges" style="image-rendering:pixelated" role="img">'
        f"<title>{title}</title>{f'<style>{style}</style>' if style else ''}{body}</svg>\n"
    )


COIN = ["..####..", ".#gggg#.", "#gLggdg#", "#gLggdg#", "#gLggdg#", "#gLggdg#", ".#gggg#.", "..####.."]
COIN_C = {"#": DGOLD, "g": GOLD, "L": LGOLD, "d": DGOLD}
HEART = [".##.##.", "#rr#rr#", "#rwrrr#", "#rrrrr#", ".#rrr#.", "..#r#..", "...#..."]
HEART_C = {"#": INK, "r": RED, "w": WHITE}


def robot(x, y):
    """Mascote cabecudo, 44x46 celulas: corpo e olhos (camada separada, para piscar)."""
    g, eyes = Grid(), Grid()
    # antena
    g.rect(x + 21, y + 4, 2, 5, INK)
    g.blob(x + 19, y, 6, 6, [1], INK)
    g.rect(x + 20, y + 1, 4, 4, GREEN)
    g.rect(x + 20, y + 1, 2, 1, WHITE)
    g.rect(x + 22, y + 4, 2, 1, DGREEN)
    # braco esquerdo, descansando
    g.blob(x + 7, y + 31, 7, 9, [2, 1], INK)
    g.rect(x + 9, y + 32, 3, 4, SHELL)
    g.rect(x + 8, y + 36, 4, 3, PURPLE)
    # pes
    for fx in (x + 12, x + 23):
        g.blob(fx, y + 40, 9, 6, [2, 1], INK)
        g.rect(fx + 2, y + 41, 5, 2, PURPLE)
        g.rect(fx + 1, y + 43, 7, 2, DPURPLE)
    # corpo
    g.blob(x + 12, y + 28, 20, 14, [2, 1], INK)
    g.blob(x + 13, y + 29, 18, 12, [2, 1], SHELL)
    g.rect(x + 15, y + 39, 14, 2, SHADE)
    g.rect(x + 29, y + 31, 2, 8, SHADE)
    # coracao no peito
    g.art(x + 19, y + 33, ["pp.pp", "ppppp", ".ppp.", "..p.."], {"p": PINK})
    # orelhas
    for ex, hi in ((x + 1, x + 2), (x + 38, x + 39)):
        g.blob(ex, y + 13, 5, 11, [1], INK)
        g.rect(hi, y + 14, 3, 9, PURPLE)
        g.rect(hi, y + 20, 3, 3, DPURPLE)
    # cabeca
    g.blob(x + 4, y + 7, 36, 24, [4, 2, 1, 1], INK)
    g.blob(x + 5, y + 8, 34, 22, [4, 2, 1, 1], SHELL)
    g.blob(x + 5, y + 26, 34, 4, [0], SHELL)
    for j, r in ((27, 1), (28, 2), (29, 4)):
        g.rect(x + 5 + r, y + j, 34 - 2 * r, 1, SHADE)
    for cx in (x + 5, x + 38):
        g.px.pop((cx, y + 28), None)
    for j, r in ((27, 1), (28, 2), (29, 4)):
        for i in range(r):
            g.px[x + 5 + i, y + j] = INK
            g.px[x + 38 - i, y + j] = INK
    for j, r in ((28, 1), (29, 2)):
        for i in range(-1, r - 1):
            g.px.pop((x + 5 + i, y + j), None)
            g.px.pop((x + 38 - i, y + j), None)
    g.rect(x + 10, y + 9, 8, 1, WHITE)
    g.rect(x + 8, y + 10, 3, 1, WHITE)
    # visor
    g.blob(x + 8, y + 12, 28, 15, [2, 1], INK)
    g.blob(x + 9, y + 13, 26, 13, [2, 1], NIGHT)
    # bochechas e sorriso
    g.rect(x + 11, y + 22, 3, 2, PINK)
    g.rect(x + 30, y + 22, 3, 2, PINK)
    g.art(x + 19, y + 22, ["w....w", ".wwww."], {"w": CYAN})
    # olhos
    for ex in (x + 13, x + 26):
        eyes.blob(ex, y + 15, 5, 7, [1], CYAN)
        eyes.rect(ex + 1, y + 16, 2, 2, WHITE)
    # braco direito, acenando na frente da cabeca
    g.blob(x + 31, y + 30, 11, 6, [1], INK)
    g.rect(x + 31, y + 31, 9, 3, SHELL)
    g.blob(x + 37, y + 23, 10, 11, [2, 1], INK)
    g.blob(x + 38, y + 24, 8, 9, [2, 1], PURPLE)
    g.rect(x + 40, y + 24, 3, 1, WHITE)
    g.rect(x + 39, y + 31, 6, 1, DPURPLE)
    return g, eyes


def header():
    W, H, GROUND = 288, 120, 98
    rnd = random.Random(7)
    body = ""
    # ceu: degrade em faixas com dithering, sem blur
    sky = ["#0d0b1a", "#141028", "#1b1536", "#241b45", "#2f2256", "#3b2a66"]
    band = GROUND // len(sky) + 1
    for i, c in enumerate(sky):
        body += f'<path fill="{c}" d="M0 {i * band}h{W}v{band}h-{W}z"/>'
        if i:
            for r, off in ((1, 0), (2, 1)):
                body += (f'<path stroke="{c}" stroke-dasharray="1 {1 if r == 1 else 3}" '
                         f'd="M{off} {i * band - r + .5}H{W}"/>')
    stars, twinkle = Grid(), Grid()
    for n in range(70):
        layer = twinkle if n % 5 == 0 else stars
        sx, sy = rnd.randrange(W), rnd.randrange(72)
        if 92 < sx < 264 and sy > 38:  # deixa o titulo limpo
            continue
        layer.px[sx, sy] = rnd.choice([WHITE, SHADE, SHADE, CYAN, PURPLE])
    for sx, sy in ((72, 36), (268, 40), (8, 20)):
        twinkle.rect(sx - 1, sy, 3, 1, CYAN)
        twinkle.rect(sx, sy - 1, 1, 3, CYAN)
    body += stars.svg() + f'<g class="t">{twinkle.svg()}</g>'
    # montanhas em degraus
    hills = Grid()
    for base, amp, step, c in ((80, 9, 5, "#2a1f4d"), (89, 6, 4, "#1d1738")):
        top = base
        for hx in range(0, W, step):
            top = max(base - amp, min(base + 4, top + rnd.choice([-3, -2, 0, 2, 3])))
            hills.rect(hx, top, min(step, W - hx), GROUND - top, c)
    body += hills.svg()
    # chao quadriculado
    ground = Grid()
    ground.rect(0, GROUND, W, 2, GREEN)
    ground.rect(0, GROUND + 2, W, 1, DGREEN)
    for gy in range(GROUND + 3, H):
        for gx in range(W):
            ground.px[gx, gy] = "#3a3158" if (gx // 8 + (gy - GROUND - 3) // 8) % 2 else "#2b2445"
    for gx in range(3, W, 11):
        ground.rect(gx + rnd.randrange(5), GROUND - 1, 2, 1, GREEN)
    body += ground.svg()
    # mascote
    g, eyes = robot(14, GROUND - 45)
    shadow = Grid()
    shadow.rect(24, GROUND + 1, 26, 2, DGREEN)
    body += shadow.svg() + g.svg() + f'<g class="b">{eyes.svg()}</g>'
    # balao
    b = Grid()
    lines = ["Ol\u00e1! Eu construo", "agentes de IA"]
    bw = max(map(width, lines)) + 12
    b.blob(44, 6, bw, 27, [2, 1], INK)
    b.blob(45, 7, bw - 2, 25, [2, 1], WHITE)
    for j in range(7):
        b.rect(50, 32 + j, 8 - j, 1, INK)
        if j < 6:
            b.rect(51, 31 + j, 6 - j, 1, WHITE)
    for n, line in enumerate(lines):
        b.text(line, 50, 10 + n * 11, INK)
    body += b.svg()
    # titulo
    t = Grid()
    name = "EDUARDO"
    k, cx = 4, 178
    tx, ty = cx - width(name, k) // 2, 43
    for dx, dy, c in ((2, 3, INK), (1, 2, DPURPLE), (0, 1, DPURPLE), (0, 0, PURPLE)):
        t.text(name, tx + dx, ty + dy, c, k)
    for (px, py), c in list(t.px.items()):
        if c == PURPLE and py < ty + 8:
            t.px[px, py] = CYAN if py < ty + 4 else "#a4bdfb"
    sub = "AI Engineering \u00b7 Agentes \u00b7 ML \u00b7 LLMs"
    sx = cx - width(sub) // 2
    t.text(sub, sx + 1, 81, INK)
    t.text(sub, sx, 80, GREEN)
    body += t.svg()
    # HUD: HP e coracoes
    hud = Grid()
    hud.text("HP", 212, 9, WHITE)
    for n in range(3):
        hud.art(227 + n * 9, 9, HEART, HEART_C)
    hud.rect(212, 19, 66, 6, INK)
    hud.rect(213, 20, 64, 4, GREEN)
    hud.rect(213, 23, 64, 1, DGREEN)
    body += hud.svg()
    coins = Grid()
    for mx in (70, 80):
        coins.art(mx, 86, COIN, COIN_C)
    body += f'<g class="c">{coins.svg()}</g>'
    style = (
        "@media (prefers-reduced-motion:no-preference){"
        ".t{animation:t 3s step-end infinite}.b{animation:b 4s step-end infinite}.c{animation:c 1.2s step-end infinite}}"
        "@keyframes t{50%{opacity:.35}}@keyframes b{94%{opacity:0}}@keyframes c{50%{transform:translateY(-1px)}}"
    )
    title = "Tela de titulo em pixel art: robozinho mascote acenando ao lado do nome EDUARDO"
    return document(W, H, title, body, style)


def inventory(icons):
    W, H = 288, 62
    items = [("python", "Python"), ("java", "Java"), ("cplusplus", "C++"),
             ("pytorch", "PyTorch"), ("docker", "Docker"), ("archlinux", "Arch Linux")]
    g, extra = Grid(), ""
    g.blob(0, 0, W, H, [2, 1], INK)
    g.blob(1, 1, W - 2, H - 2, [2, 1], DPURPLE)
    g.blob(2, 2, W - 4, H - 4, [2, 1], PANEL)
    for n, (slug, label) in enumerate(items):
        cx = 29 + n * 46
        x, y = cx - 18, 7
        g.rect(x, y, 36, 36, INK)
        g.rect(x + 1, y + 1, 34, 34, "#6272a4")
        g.rect(x + 3, y + 3, 32, 32, "#565b78")
        g.rect(x + 3, y + 3, 30, 30, "#44475a")
        g.text(label, cx - width(label) // 2, 47, WHITE)
        src = (icons / f"{slug}.svg").read_text()
        src = re.sub(r"<\?xml.*?\?>|<!--.*?-->|<!DOCTYPE.*?>", "", src, flags=re.S)
        view = re.search(r'viewBox="([^"]+)"', src).group(1)
        inner = re.search(r"<svg[^>]*>(.*)</svg>", src, re.S).group(1).strip()
        for i in set(re.findall(r'\bid="([^"]+)"', inner)):  # evita ids repetidos entre icones
            inner = inner.replace(f'id="{i}"', f'id="{slug}-{i}"')
            inner = inner.replace(f"url(#{i})", f"url(#{slug}-{i})").replace(f'href="#{i}"', f'href="#{slug}-{i}"')
        extra += (f'<svg x="{x + 6}" y="{y + 6}" width="24" height="24" viewBox="{view}" '
                  f'shape-rendering="auto">{inner}</svg>')
    out = document(W, H, "Inventario: " + ", ".join(l for _, l in items), g.svg() + extra)
    if "xlink:" in out:
        out = out.replace("<svg ", '<svg xmlns:xlink="http://www.w3.org/1999/xlink" ', 1)
    return out


def divider():
    W, H = 288, 14
    g = Grid()
    g.rect(0, 5, W, 5, DWOOD)
    g.rect(1, 6, W - 2, 3, WOOD)
    g.rect(1, 6, W - 2, 1, LWOOD)
    for x in range(22, W, 31):
        if not 120 < x < 166:
            g.rect(x, 6, 1, 3, DWOOD)
            g.rect(x + 9, 8, 7, 1, DWOOD)
    g.blob(126, 0, 36, 14, [1], DWOOD)
    g.blob(127, 1, 34, 12, [1], WOOD)
    g.rect(128, 1, 32, 1, LWOOD)
    g.rect(131, 10, 6, 1, DWOOD)
    g.rect(151, 4, 6, 1, DWOOD)
    for x in (129, 158):
        g.rect(x, 6, 1, 1, LGOLD)
    g.art(140, 3, COIN, COIN_C)
    return document(W, H, "Placa de madeira separando as secoes", g.svg())


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for name, data in (("header.svg", header()), ("inventario.svg", inventory(Path(sys.argv[1]))),
                       ("separador.svg", divider())):
        (OUT / name).write_text(data)
        print(name, len(data), "bytes")
