"""Núcleo do ARA 888 — Cerâmica & Artesanato.

Perfil de vaso paramétrico em SVG, encolhimento da argila (dimensão
verde x queimada), esmaltes compatíveis e cronograma de queima.
Só biblioteca padrão, tudo local.
"""
import math

# encolhimento total (secagem + queima) típico por argila, em %
ARGILAS = {
    "terracota": {"encolhimento_pct": 8.0, "cone_max": "06"},
    "grês": {"encolhimento_pct": 12.0, "cone_max": "10"},
    "porcelana": {"encolhimento_pct": 14.0, "cone_max": "10"},
    "raku": {"encolhimento_pct": 9.0, "cone_max": "06"},
}

# temperatura de pico aproximada por cone orton (°C, ~60 °C/h no fim)
CONES = {"06": 999, "04": 1063, "6": 1222, "10": 1305}

ESMALTES = {
    "transparente brilhante": {"cones": ["06", "04", "6", "10"], "acabamento": "brilhante"},
    "branco opaco": {"cones": ["06", "04", "6"], "acabamento": "semi-mate"},
    "verde cobre": {"cones": ["06", "04"], "acabamento": "brilhante"},
    "azul cobalto": {"cones": ["6", "10"], "acabamento": "brilhante"},
    "tenmoku": {"cones": ["6", "10"], "acabamento": "brilhante escuro"},
    "mate areia": {"cones": ["04", "6"], "acabamento": "mate"},
}

DENSIDADE_ARGILA_UMIDA = 1.8  # g/cm³


def validar(p):
    if not p.get("nome"):
        return "peça sem nome"
    for campo in ("altura_cm", "raio_base_cm", "raio_bojo_cm", "raio_boca_cm", "espessura_mm"):
        if not (isinstance(p.get(campo), (int, float)) and p[campo] > 0):
            return f"{campo} precisa ser positivo"
    if p.get("argila") not in ARGILAS:
        return f"argila desconhecida: {p.get('argila')} (use {', '.join(ARGILAS)})"
    if p.get("cone") not in CONES:
        return f"cone desconhecido: {p.get('cone')} (use {', '.join(CONES)})"
    if p.get("esmalte") not in ESMALTES:
        return f"esmalte desconhecido: {p.get('esmalte')} (use {', '.join(ESMALTES)})"
    if not (isinstance(p.get("pecas_lote"), int) and p["pecas_lote"] >= 1):
        return "pecas_lote precisa ser inteiro >= 1"
    if not (isinstance(p.get("potencia_forno_kw"), (int, float)) and p["potencia_forno_kw"] > 0):
        return "potencia_forno_kw precisa ser positiva"
    return None


def perfil(p, pontos=41):
    """Perfil do vaso (altura_cm é a medida DESEJADA após a queima).

    Devolve [(altura_cm, raio_cm)] da base à boca, interpolando
    base -> bojo (45% da altura) -> gargalo -> boca com cosseno.
    """
    marcos = [(0.0, p["raio_base_cm"]), (0.45, p["raio_bojo_cm"]),
              (0.82, max(p["raio_boca_cm"] * 0.92, p["raio_base_cm"] * 0.8)),
              (1.0, p["raio_boca_cm"])]
    saida = []
    for i in range(pontos):
        t = i / (pontos - 1)
        for (t1, r1), (t2, r2) in zip(marcos, marcos[1:]):
            if t1 <= t <= t2:
                u = (t - t1) / (t2 - t1)
                suave = (1 - math.cos(u * math.pi)) / 2
                raio = r1 + (r2 - r1) * suave
                break
        saida.append((round(t * p["altura_cm"], 4), round(raio, 4)))
    return saida


def _troncos(pts):
    volume = area = 0.0
    for (h1, r1), (h2, r2) in zip(pts, pts[1:]):
        h = h2 - h1
        volume += math.pi * h / 3 * (r1 * r1 + r1 * r2 + r2 * r2)
        area += math.pi * (r1 + r2) * math.hypot(h, r2 - r1)
    return volume, area


def cronograma_queima(cone):
    """Etapas (nome, de °C, até °C, rampa °C/h, patamar min)."""
    pico = CONES[cone]
    return [
        ("Secagem no forno", 25, 120, 60, 10),
        ("Subida até a inversão do quartzo", 120, 573, 150, 0),
        ("Passagem do quartzo (cuidado)", 573, 650, 80, 0),
        ("Subida ao pico", 650, pico, 120, 15),
        ("Resfriamento natural (estimado)", pico, 100, 100, 0),
    ]


def horas_queima(cone):
    total = 0.0
    for _nome, de, ate, rampa, patamar in cronograma_queima(cone):
        total += abs(ate - de) / rampa + patamar / 60
    return total


def resumir(p):
    enc = ARGILAS[p["argila"]]["encolhimento_pct"] / 100
    fator_verde = 1 / (1 - enc)  # modele maior: a peça encolhe
    pts = perfil(p)
    volume_cm3, area_cm2 = _troncos(pts)
    parede_cm = p["espessura_mm"] / 10
    # capacidade: volume interno (raio menos parede), sem a base
    internos = [(h, max(r - parede_cm, 0.1)) for h, r in pts[2:]]
    capacidade_l = _troncos(internos)[0] / 1000
    argila_g = area_cm2 * parede_cm * DENSIDADE_ARGILA_UMIDA
    esmalte_g = area_cm2 * 0.055  # ~55 g/m² de esmalte seco por demão dupla
    horas = horas_queima(p["cone"])
    # forno elétrico: ciclo liga/desliga ~65% do tempo de subida
    energia_kwh = p["potencia_forno_kw"] * horas * 0.65
    avisos = []
    if p["cone"] not in ESMALTES[p["esmalte"]]["cones"]:
        avisos.append(f"esmalte '{p['esmalte']}' não é indicado para o cone {p['cone']}")
    ordem = list(CONES)
    if ordem.index(p["cone"]) > ordem.index(ARGILAS[p["argila"]]["cone_max"]):
        avisos.append(f"argila {p['argila']} pode deformar no cone {p['cone']} "
                      f"(máximo sugerido {ARGILAS[p['argila']]['cone_max']})")
    return {
        "nome": p["nome"], "argila": p["argila"], "esmalte": p["esmalte"], "cone": p["cone"],
        "temperatura_pico_c": CONES[p["cone"]],
        "encolhimento_pct": ARGILAS[p["argila"]]["encolhimento_pct"],
        "altura_queimada_cm": p["altura_cm"],
        "altura_verde_cm": round(p["altura_cm"] * fator_verde, 2),
        "diametro_bojo_queimado_cm": round(2 * p["raio_bojo_cm"], 2),
        "diametro_bojo_verde_cm": round(2 * p["raio_bojo_cm"] * fator_verde, 2),
        "capacidade_l": round(capacidade_l, 2),
        "area_cm2": round(area_cm2, 1),
        "argila_por_peca_g": round(argila_g),
        "esmalte_por_peca_g": round(esmalte_g, 1),
        "pecas_lote": p["pecas_lote"],
        "argila_lote_kg": round(argila_g * p["pecas_lote"] / 1000, 2),
        "esmalte_lote_g": round(esmalte_g * p["pecas_lote"]),
        "queima_horas": round(horas, 2),
        "energia_queima_kwh": round(energia_kwh, 1),
        "avisos": avisos,
        "cronograma": [
            {"etapa": nome, "de_c": de, "ate_c": ate, "rampa_c_h": rampa, "patamar_min": patamar}
            for nome, de, ate, rampa, patamar in cronograma_queima(p["cone"])
        ],
    }


def perfil_svg(p, largura=820, altura=460):
    pts = perfil(p)
    cx, base_y, topo_y = largura // 2, altura - 64, 62
    esc_y = (base_y - topo_y) / p["altura_cm"]
    esc_x = min(esc_y, (largura / 2 - 120) / max(r for _h, r in pts))
    dir_ = " ".join(f"{cx + r * esc_x:.1f},{base_y - h * esc_y:.1f}" for h, r in pts)
    esq = " ".join(f"{cx - r * esc_x:.1f},{base_y - h * esc_y:.1f}" for h, r in reversed(pts))
    r = resumir(p)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" height="{altura}" viewBox="0 0 {largura} {altura}">
<rect width="100%" height="100%" fill="#201812"/>
<polygon points="{dir_} {esq}" fill="#b4653a"/>
<ellipse cx="{cx}" cy="{topo_y}" rx="{p['raio_boca_cm'] * esc_x:.1f}" ry="9" fill="#5d3319"/>
<line x1="{cx + p['raio_bojo_cm'] * esc_x + 26:.0f}" y1="{base_y}" x2="{cx + p['raio_bojo_cm'] * esc_x + 26:.0f}" y2="{topo_y}" stroke="#d8c3a5" stroke-width="2"/>
<text x="{cx + p['raio_bojo_cm'] * esc_x + 36:.0f}" y="{(base_y + topo_y) // 2}" fill="#d8c3a5" font-family="monospace" font-size="14">{p['altura_cm']} cm queimada · {r['altura_verde_cm']} cm verde</text>
<rect x="{cx - 130}" y="{base_y}" width="260" height="14" fill="#4a3826"/>
<text x="40" y="38" fill="#f0e2cf" font-family="monospace" font-size="17">Perfil do vaso — {p['nome']}</text>
<text x="40" y="{altura - 14}" fill="#b39a7d" font-family="monospace" font-size="12">ARA 888 Cerâmica &amp; Artesanato · {p['argila']} encolhe {r['encolhimento_pct']}% · esmalte {p['esmalte']} · cone {p['cone']} ({r['temperatura_pico_c']} °C)</text>
</svg>
"""


def grafico_svg(p):
    """Curva temperatura × tempo do cronograma de queima."""
    etapas = cronograma_queima(p["cone"])
    pontos, tempo = [(0.0, 25.0)], 0.0
    for _nome, de, ate, rampa, patamar in etapas:
        tempo += abs(ate - de) / rampa
        pontos.append((tempo, float(ate)))
        if patamar:
            tempo += patamar / 60
            pontos.append((tempo, float(ate)))
    L, A, base, topo, esq_x, dir_x = 820, 460, 400, 70, 80, 770
    pico = max(t for _h, t in pontos)
    xy = " ".join(
        f"{esq_x + (dir_x - esq_x) * h / tempo:.1f},{base - (base - topo) * t / pico:.1f}"
        for h, t in pontos)
    marcas = ""
    for h, t in pontos[1:-1]:
        x = esq_x + (dir_x - esq_x) * h / tempo
        y = base - (base - topo) * t / pico
        marcas += (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="#ffb454"/>'
                   f'<text x="{x:.1f}" y="{y - 10:.1f}" fill="#f0e2cf" font-family="monospace" '
                   f'font-size="11" text-anchor="middle">{t:.0f}°C</text>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{L}" height="{A}" viewBox="0 0 {L} {A}">
<rect width="100%" height="100%" fill="#201812"/>
<text x="40" y="40" fill="#f0e2cf" font-family="monospace" font-size="17">Cronograma de queima — cone {p['cone']} (pico {CONES[p['cone']]} °C)</text>
<polyline points="{xy}" fill="none" stroke="#e07840" stroke-width="3"/>
{marcas}
<line x1="{esq_x}" y1="{base}" x2="{dir_x}" y2="{base}" stroke="#8a6d4a" stroke-width="2"/>
<text x="{esq_x}" y="{base + 24}" fill="#b39a7d" font-family="monospace" font-size="12">0 h</text>
<text x="{dir_x}" y="{base + 24}" fill="#b39a7d" font-family="monospace" font-size="12" text-anchor="end">{tempo:.1f} h</text>
<text x="40" y="440" fill="#b39a7d" font-family="monospace" font-size="12">ARA 888 Cerâmica &amp; Artesanato · rampas e patamares do cronograma · resfriamento estimado</text>
</svg>
"""


def peca_demo():
    return {
        "nome": "Vaso do Torno (demo)", "altura_cm": 24, "raio_base_cm": 5.5,
        "raio_bojo_cm": 9.0, "raio_boca_cm": 6.0, "espessura_mm": 7,
        "argila": "grês", "esmalte": "tenmoku", "cone": "6",
        "pecas_lote": 12, "potencia_forno_kw": 3.0,
    }
