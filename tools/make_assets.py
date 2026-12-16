#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif (820x460): ateliê com
prateleiras de peças e o vaso da demo no torno; no GIF o torno gira
(largura aparente do vaso oscilando, mãos acompanhando)."""
import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parent.parent
L, A = 820, 460
FD = "/usr/share/fonts/truetype/dejavu/"
SERIF_B = lambda t: ImageFont.truetype(FD + "DejaVuSerif-Bold.ttf", t)  # noqa: E731
MONO = lambda t: ImageFont.truetype(FD + "DejaVuSansMono.ttf", t)  # noqa: E731
P = json.loads((RAIZ / "exemplo/vaso-demo.json").read_text())
TONS = [(168, 95, 54), (196, 123, 74), (138, 90, 60), (180, 101, 58)]


def vaso(d, cx, base_y, altura, raio_max, escala_x, cor):
    marcos = [(0.0, P["raio_base_cm"]), (0.45, P["raio_bojo_cm"]),
              (0.82, P["raio_boca_cm"] * 0.92), (1.0, P["raio_boca_cm"])]
    esc = altura / P["altura_cm"]
    dir_, esq = [], []
    for i in range(41):
        t = i / 40
        for (t1, r1), (t2, r2) in zip(marcos, marcos[1:]):
            if t1 <= t <= t2:
                u = (t - t1) / (t2 - t1)
                r = r1 + (r2 - r1) * (1 - math.cos(u * math.pi)) / 2
                break
        x = r * esc * (raio_max / P["raio_bojo_cm"]) * escala_x
        y = base_y - t * altura
        dir_.append((cx + x, y))
        esq.append((cx - x, y))
    d.polygon(dir_ + esq[::-1], fill=cor)
    d.ellipse([cx - P["raio_boca_cm"] * esc * escala_x, base_y - altura - 7,
               cx + P["raio_boca_cm"] * esc * escala_x, base_y - altura + 7],
              fill=(93, 51, 25))


def cena(escala_x):
    img = Image.new("RGB", (L, A), (36, 26, 18))
    d = ImageDraw.Draw(img, "RGBA")
    # prateleiras com peças secando
    for linha, y in enumerate((128, 208)):
        for i in range(7):
            x = 70 + i * 108 + (36 if linha else 0)
            if 330 < x < 500 and linha == 1:
                continue
            vaso(d, x, y, 44 + (i * 13) % 26, 5.2, 1.0, TONS[(i + linha) % 4])
        d.rectangle([36, y, 784, y + 10], fill=(107, 76, 46))
        d.rectangle([36, y + 10, 784, y + 14], fill=(74, 51, 25))
    # torno + vaso da demo + mãos
    vaso(d, 410, 372, 168, P["raio_bojo_cm"], escala_x, (180, 101, 58))
    for sx in (-1, 1):
        mx = 410 + sx * (86 * escala_x + 26)
        d.ellipse([mx - 26, 318, mx + 26, 348], fill=(201, 141, 100))
    d.ellipse([292, 366, 528, 396], fill=(76, 76, 84))
    d.rectangle([362, 392, 458, 446], fill=(44, 44, 50))
    d.text((40, 30), "ARA 888 — Cerâmica & Artesanato", font=SERIF_B(24), fill=(240, 226, 207))
    d.text((780, 30), "127.0.0.1:8880", font=MONO(14), fill=(179, 154, 125), anchor="ra")
    d.text((40, 432), "perfil do vaso · encolhimento · esmaltes · cronograma de queima",
           font=MONO(14), fill=(179, 154, 125))
    return img


def main():
    cena(1.0).save(RAIZ / "assets/print.png")
    quadros = [cena(0.9 + 0.1 * math.cos(math.radians(a))) for a in range(0, 360, 30)]
    quadros[0].save(RAIZ / "assets/demo.gif", save_all=True, append_images=quadros[1:],
                    duration=150, loop=0)
    print("print.png e demo.gif gerados")


if __name__ == "__main__":
    main()
