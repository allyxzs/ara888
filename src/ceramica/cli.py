import json
import sys

from . import core

VERSAO = "1.0.0"

USO = """ARA 888 — Cerâmica & Artesanato (local/privado, 127.0.0.1:8880)
Uso:
  ara888 demo                          demonstração determinística
  ara888 peca <peca.json>              resumo JSON (encolhimento, argila, queima)
  ara888 perfil <peca.json> [saida.svg]  perfil do vaso em SVG
  ara888 grafico [saida.svg]           curva de queima da demo
  ara888 serve                         ateliê web em http://127.0.0.1:8880
  ara888 --version"""


def _ler_peca(caminho):
    with open(caminho, encoding="utf-8") as f:
        p = json.load(f)
    erro = core.validar(p)
    if erro:
        raise ValueError(erro)
    return p


def demo():
    p = core.peca_demo()
    r = core.resumir(p)
    print("ARA 888 — Cerâmica & Artesanato · demo determinística (2026-12-16)")
    print(f"Peça: {p['nome']} · {p['argila']} · esmalte {p['esmalte']} · cone {p['cone']} ({r['temperatura_pico_c']} °C)")
    print(f"Altura: modele {r['altura_verde_cm']} cm verde -> {r['altura_queimada_cm']} cm queimada "
          f"(encolhimento {r['encolhimento_pct']}%)")
    print(f"Ø bojo: {r['diametro_bojo_verde_cm']} cm verde -> {r['diametro_bojo_queimado_cm']} cm queimado")
    print(f"Capacidade ≈ {r['capacidade_l']} L · área {r['area_cm2']} cm²")
    print(f"Argila {r['argila_por_peca_g']} g/peça · esmalte {r['esmalte_por_peca_g']} g/peça · "
          f"lote de {r['pecas_lote']}: {r['argila_lote_kg']} kg de argila, {r['esmalte_lote_g']} g de esmalte")
    print(f"Queima: {r['queima_horas']} h no total · energia estimada {r['energia_queima_kwh']} kWh")
    for etapa in r["cronograma"]:
        print(f"  {etapa['etapa']}: {etapa['de_c']}->{etapa['ate_c']} °C a {etapa['rampa_c_h']} °C/h"
              + (f", patamar {etapa['patamar_min']} min" if etapa["patamar_min"] else ""))
    for aviso in r["avisos"]:
        print("  aviso:", aviso)


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    if not args:
        print(USO)
        return 0
    try:
        comando = args[0]
        if comando in ("--version", "-v", "version"):
            print("ara888", VERSAO)
        elif comando == "demo":
            demo()
        elif comando == "grafico":
            svg = core.grafico_svg(core.peca_demo())
            if len(args) > 1:
                with open(args[1], "w", encoding="utf-8") as f:
                    f.write(svg)
                print("gráfico gravado em", args[1])
            else:
                print(svg, end="")
        elif comando == "peca":
            if len(args) < 2:
                raise ValueError("informe o arquivo JSON da peça")
            print(json.dumps(core.resumir(_ler_peca(args[1])), ensure_ascii=False, indent=2))
        elif comando == "perfil":
            if len(args) < 2:
                raise ValueError("informe o arquivo JSON da peça")
            svg = core.perfil_svg(_ler_peca(args[1]))
            if len(args) > 2:
                with open(args[2], "w", encoding="utf-8") as f:
                    f.write(svg)
                print("perfil gravado em", args[2])
            else:
                print(svg, end="")
        elif comando == "serve":
            from .server import servir
            servir()
        else:
            print(USO)
            return 2
    except (OSError, ValueError) as e:
        print("erro:", e, file=sys.stderr)
        return 1
    return 0
