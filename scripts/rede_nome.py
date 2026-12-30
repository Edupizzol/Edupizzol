"""Treina uma rede neural pequena para desenhar o mascote e o nome EDUARDO.

A entrada e a posicao (x, y) de um ponto; a saida e a chance de o ponto fazer
parte do desenho. Guarda o logito da rede em alguns passos e a curva de perda.

Uso: python scripts/rede_nome.py SAIDA.npz   (numpy, pillow e matplotlib)
"""
import sys

import matplotlib
import numpy as np
from matplotlib.font_manager import FontProperties, findfont
from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 300
PASSOS = [0, 15, 40, 100, 250, 700, 2200]


def alvo():
    im = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im)
    # mascote: antena, orelhas, cabeca, visor, olhos e sorriso
    d.ellipse((123, 34, 153, 64), fill=255)
    d.rectangle((133, 60, 143, 88), fill=255)
    d.rounded_rectangle((44, 134, 66, 202), 9, fill=255)
    d.rounded_rectangle((210, 134, 232, 202), 9, fill=255)
    d.rounded_rectangle((60, 84, 216, 252), 42, fill=255)
    d.rounded_rectangle((80, 114, 196, 216), 26, fill=0)
    d.rounded_rectangle((100, 136, 122, 172), 9, fill=255)
    d.rounded_rectangle((154, 136, 176, 172), 9, fill=255)
    d.arc((116, 168, 160, 202), 20, 160, fill=255, width=9)
    fonte = ImageFont.truetype(findfont(FontProperties(family="DejaVu Sans", weight="bold")), 196)
    x0, y0, x1, y1 = d.textbbox((0, 0), "EDUARDO", font=fonte)
    nome = Image.new("L", (x1 - x0, y1 - y0), 0)
    ImageDraw.Draw(nome).text((-x0, -y0), "EDUARDO", font=fonte, fill=255)
    im.paste(nome.resize((880, 168), Image.LANCZOS), (274, 84))
    return np.asarray(im, np.float32) / 255


def main(saida):
    rng = np.random.default_rng(7)
    y = alvo()
    B = rng.normal(0, 1, (2, 96)).astype(np.float32) * 13  # features de Fourier

    def feat(px, py):
        p = np.stack([px / W * 4, py / W * 4], 1).astype(np.float32) @ B
        return np.concatenate([np.sin(p), np.cos(p)], 1)

    dims = [192, 96, 96, 1]
    P = []
    for a, b in zip(dims, dims[1:]):
        P += [rng.normal(0, np.sqrt(1 / a), (a, b)).astype(np.float32), np.zeros(b, np.float32)]
    M, V = [np.zeros_like(p) for p in P], [np.zeros_like(p) for p in P]

    def frente(x):
        h1 = np.tanh(x @ P[0] + P[1])
        h2 = np.tanh(h1 @ P[2] + P[3])
        return h1, h2, (h2 @ P[4] + P[5])[:, 0]

    gx, gy = np.meshgrid(np.arange(0, W + 1, 5), np.arange(0, H + 1, 5))
    grade = feat(gx.ravel(), gy.ravel())
    quadros, perdas = [], []
    for passo in range(PASSOS[-1] + 1):
        if passo in PASSOS:
            quadros.append(frente(grade)[2].reshape(gx.shape))  # logito, antes da sigmoide
        ix, iy = rng.integers(0, W, 512), rng.integers(0, H, 512)
        x, t = feat(ix, iy), y[iy, ix]
        h1, h2, z = frente(x)
        perdas.append(float(np.mean(np.logaddexp(0, z) - t * z)))
        g = ((1 / (1 + np.exp(-z)) - t) / len(t))[:, None]
        g2 = g @ P[4].T * (1 - h2**2)
        g1 = g2 @ P[2].T * (1 - h1**2)
        lr = 3e-3 * (0.05 ** (passo / PASSOS[-1]))
        for i, d in enumerate([x.T @ g1, g1.sum(0), h1.T @ g2, g2.sum(0), h2.T @ g, g.sum(0)]):
            M[i] = 0.9 * M[i] + 0.1 * d
            V[i] = 0.999 * V[i] + 0.001 * d * d
            k = passo + 1
            P[i] -= lr * (M[i] / (1 - 0.9**k)) / (np.sqrt(V[i] / (1 - 0.999**k)) + 1e-8)
    qx, qy = rng.integers(0, W, 20000), rng.integers(0, H, 20000)
    acerto = float(np.mean((frente(feat(qx, qy))[2] > 0) == (y[qy, qx] > 0.5)))
    params = sum(p.size for p in P)
    np.savez_compressed(saida, quadros=np.array(quadros), perdas=perdas, passos=PASSOS, acerto=acerto, params=params)
    print(f"parametros {params}, perda {perdas[0]:.3f} -> {np.mean(perdas[-50:]):.3f}, acerto {acerto:.4f}")


if __name__ == "__main__":
    main(sys.argv[1])
