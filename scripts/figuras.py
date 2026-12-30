"""Desenha os SVGs do README a partir da rede treinada por rede_nome.py.

Uso: python scripts/figuras.py REDE.npz   (numpy e contourpy)
"""
import sys
from pathlib import Path

import numpy as np
from contourpy import FillType, contour_generator

OUT = Path(__file__).resolve().parent.parent / "assets" / "perfil"
FUNDO, AZUL, AZUL2, CREME, SUAVE = "#0f1b3d", "#17305f", "#4a86b8", "#f6ead0", "#a9bfd6"
LARANJA, AMBAR = "#f0803c", "#f9b868"
NIVEIS = [(-14, "#13244d"), (-9, "#17305f"), (-6, "#1f4479"), (-3.5, "#2f6699"), (-1.6, "#6aa3c4"),
          (-0.4, CREME), (0.6, AMBAR), (2, LARANJA), (4.5, "#e2602f"),
          (9, "#cf4f22"), (14, "#b8411a")]
NIVEIS_INICIO = [(-1.2, "#17305f"), (-.7, "#1f4479"), (-.4, "#2f6699"), (-.2, "#6aa3c4"), (0, CREME),
                 (.2, AMBAR), (.5, LARANJA), (.9, "#e2602f")]
SANS = "font-family=\"-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif\""
MONO = "font-family=\"ui-monospace,SFMono-Regular,Menlo,Consolas,'DejaVu Sans Mono',monospace\""


def num(v, casas):
    return f"{v:.{casas}f}".replace(".", ",")


def texto(x, y, s, tam=22, cor=CREME, peso=400, fam=SANS, ancora="start"):
    return f'<text x="{x}" y="{y}" font-size="{tam}" font-weight="{peso}" fill="{cor}" text-anchor="{ancora}" {fam}>{s}</text>'


def svg(nome, h, titulo, desc, corpo, estilo=""):
    st = f"<style>{estilo}</style>" if estilo else ""
    doc = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 {h}" width="1200" height="{h}" role="img" '
           f'aria-labelledby="t d"><title id="t">{titulo}</title><desc id="d">{desc}</desc>{st}{corpo}</svg>\n')
    (OUT / nome).write_text(doc)
    print(nome, len(doc) // 1024, "KB")


def curvas(z, niveis):
    ny, nx = z.shape
    cg = contour_generator(np.linspace(0, 1200, nx), np.linspace(0, 300, ny), z, fill_type=FillType.OuterOffset)
    out = ""
    for nivel, cor in niveis:
        d = ""
        for pts, offs in zip(*cg.filled(nivel, 1e9)):
            for a, b in zip(offs[:-1], offs[1:]):
                p = np.rint(pts[a:b]).astype(int)
                if np.ptp(p[:, 0]) < 5 and np.ptp(p[:, 1]) < 5:
                    continue
                dp = [q for q in np.diff(p, axis=0) if q.any()]
                d += f"M{p[0][0]} {p[0][1]}l" + " ".join(f"{u} {v}" for u, v in dp) + "z"
        out += f'<path fill="{cor}" fill-rule="evenodd" d="{d}"/>'
    return out


def topo(r):
    q, passos, perdas = r["quadros"], r["passos"], r["perdas"]
    n = len(passos)
    defs = "".join(f'<g id="q{i}"><path fill="{FUNDO}" d="M0 0h1200v300H0z"/>'
                   f'{curvas(q[i], NIVEIS_INICIO if i == 0 else NIVEIS)}</g>' for i in range(n))
    b = f'<defs><clipPath id="c"><rect width="1200" height="492" rx="20"/></clipPath>{defs}</defs>'
    b += f'<g clip-path="url(#c)"><path fill="#0a1230" d="M0 0h1200v492H0z"/><use href="#q{n - 1}"/>'
    b += "".join(f'<use href="#q{i}" class="f f{i}" opacity="0"/>' for i in reversed(range(n - 1)))  # o ruido inicial fica por cima
    params = f"{int(r['params']):,}".replace(",", ".")
    b += texto(48, 343, f"Uma rede neural de {params} parâmetros aprendendo a desenhar meu nome", 25, CREME, 600)
    vistos = [0, 1, 2, 3, n - 1]
    for k, i in enumerate(vistos):
        x = 48 + k * 225
        perda = perdas[0] if i == 0 else float(np.mean(perdas[max(0, passos[i] - 5):passos[i] + 5]))
        b += (f'<svg x="{x}" y="366" width="204" height="51" viewBox="0 0 1200 300"><use href="#q{i}"/></svg>'
              + texto(x, 444, f"passo {passos[i]}", 20, CREME, 600, MONO)
              + texto(x, 468, f"perda {num(perda, 2)}", 18, SUAVE, 400, MONO))
    b += "</g>"
    # a animacao toca uma vez e para na rede treinada; sem animacao, aparece so o resultado
    dur = 0.75
    est = "@media (prefers-reduced-motion:no-preference){"
    est += "".join(f".f{i}{{animation:v {dur}s step-end {i * dur:.2f}s 1 both}}" for i in range(1, n - 1))
    est += f".f0{{animation:v {dur}s step-end 0s 1 both}}}}@keyframes v{{0%{{opacity:1}}100%{{opacity:0}}}}"
    svg("topo.svg", 492, "Rede neural aprendendo a desenhar o nome EDUARDO",
        "Curvas de nível da saída de uma rede neural, do ruído inicial até formar um robô e o nome EDUARDO.", b, est)


def resultados():
    b = f'<rect width="1200" height="372" rx="20" fill="{FUNDO}"/><path d="M600 48V324" stroke="{AZUL2}" stroke-opacity=".4"/>'
    # CounterSpec: um ponto por requisito
    b += texto(48, 70, "CounterSpec", 30, CREME, 700)
    b += texto(48, 102, "Requisitos interpretados corretamente", 22, SUAVE)
    for y, rotulo, acertos, cor in ((152, "Com o CounterSpec", 15, LARANJA), (252, "Mesmo modelo, sozinho", 4, AZUL2)):
        b += texto(48, y, rotulo, 22, CREME) + texto(552, y, f"{acertos} de 30", 24, cor if cor == LARANJA else SUAVE, 700, SANS, "end")
        for k in range(30):
            cx, cy = 58 + (k % 15) * 34.6, y + 24 + (k // 15) * 28
            est = f'fill="{cor}"' if k < acertos else f'fill="none" stroke="{AZUL2}" stroke-opacity=".7" stroke-width="2"'
            b += f'<circle cx="{cx:.1f}" cy="{cy}" r="{9 if k < acertos else 8}" {est}/>'
    b += texto(48, 344, "30 requisitos sintéticos", 18, SUAVE)
    # artigo: results/summary_ci.csv do repositorio odonto-cnn
    b += texto(648, 70, "Lesões dentárias em radiografias", 30, CREME, 700)
    b += texto(648, 102, "Mesma AUC com ~6 vezes menos parâmetros", 22, SUAVE)

    def px(v):
        return 648 + (v - 0.80) / 0.10 * 504

    for y, nome, m, lo, hi, cor in ((152, "EfficientNet-B0", .8562, .8109, .8930, LARANJA), (226, "ResNet50", .8552, .8181, .8872, AZUL2)):
        b += texto(648, y, nome, 22, CREME) + texto(1152, y, num(m, 3), 24, cor if cor == LARANJA else SUAVE, 700, SANS, "end")
        b += (f'<path d="M{px(lo):.0f} {y + 26}H{px(hi):.0f}M{px(lo):.0f} {y + 17}v18M{px(hi):.0f} {y + 17}v18" stroke="{cor}" '
              f'stroke-width="4" stroke-linecap="round"/><circle cx="{px(m):.0f}" cy="{y + 26}" r="10" fill="{cor}"/>')
    b += f'<path d="M648 284H1152M648 284v8M900 284v8M1152 284v8" stroke="{SUAVE}" stroke-opacity=".6" fill="none"/>'
    for v, a in ((.80, "start"), (.85, "middle"), (.90, "end")):
        b += texto(round(px(v)), 312, num(v, 2), 18, SUAVE, 400, MONO, a)
    b += texto(648, 344, "AUC média de 3 sementes, com IC de 95%", 18, SUAVE)
    svg("resultados.svg", 372, "Dois resultados medidos",
        "CounterSpec: 15 de 30 contra 4 de 30. Radiografias: AUC 0,856 da EfficientNet-B0 contra 0,855 da ResNet50.", b)


def stack():
    camadas = [("Linguagens", ["Python", "C++", "Java", "TypeScript"]), ("Dados", ["PostgreSQL", "MySQL", "SQLite"]),
               ("Modelos", ["PyTorch", "Ollama"]), ("Agentes e web", ["MCP", "FastAPI", "Spring Boot", "React"]),
               ("Testes e deploy", ["Pytest", "Playwright", "Docker", "GitHub Actions"])]
    larg, pos = 192, []
    for c, (_, itens) in enumerate(camadas):
        y0 = 210 - (len(itens) - 1) * 33
        pos.append([(36 + c * 234, y0 + k * 66) for k in range(len(itens))])
    b = f'<rect width="1200" height="352" rx="20" fill="{FUNDO}"/><g stroke="{AZUL2}" stroke-opacity=".45" stroke-width="1.5">'
    for a, z in zip(pos, pos[1:]):
        b += "".join(f'<path d="M{x + larg} {y}L{u} {v}"/>' for x, y in a for u, v in z)
    b += "</g>"
    for c, (nome, itens) in enumerate(camadas):
        b += texto(36 + c * 234 + larg / 2, 56, nome, 22, AMBAR, 600, SANS, "middle")
        for (x, y), item in zip(pos[c], itens):
            modelo = nome == "Modelos"
            b += (f'<rect x="{x}" y="{y - 23}" width="{larg}" height="46" rx="23" fill="{LARANJA if modelo else AZUL}" '
                  f'stroke="{LARANJA if modelo else AZUL2}" stroke-width="1.5"/>'
                  + texto(x + larg / 2, y + 8, item, 23, FUNDO if modelo else CREME, 600, SANS, "middle"))
    svg("stack.svg", 352, "Tecnologias organizadas como as camadas de uma rede neural",
        "; ".join(f"{n}: {', '.join(i)}" for n, i in camadas), b)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    topo(np.load(sys.argv[1]))
    resultados()
    stack()
