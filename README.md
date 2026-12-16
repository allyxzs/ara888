<p align="center">
  <img src="assets/logo.svg" width="300" alt="Vaso no torno sob a prateleira de peças do ateliê">
</p>

<h1 align="center">ARA 888 — Cerâmica &amp; Artesanato</h1>

<p align="center"><em>O torno gira e a ficha não sai do ateliê.</em></p>

<p align="center">
  <img src="assets/demo.gif" width="820" alt="Vaso girando no torno, entre prateleiras de peças secando">
</p>

<p align="center">
  <img src="assets/print.png" width="820" alt="Ateliê com prateleiras de peças e o vaso da demo no torno">
</p>

O **Cerâmica &amp; Artesanato** projeta peças feitas à mão: **perfil do
vaso paramétrico** em SVG, **encolhimento da argila** (quanto modelar
maior para acertar a medida final), **esmaltes compatíveis** com o
cone, quantidade de argila e esmalte por peça e por lote, e o
**cronograma de queima** com rampas, patamares e energia estimada —
**100% na sua máquina**, só com a biblioteca padrão do Python, sem
nuvem, sem conta, sem telemetria.

É o agente **888** da família ARA, na leva **8xx Criação & Mídia**.

## O vaso de demonstração

`./bin/ara888 demo` modela o *Vaso do Torno* em grês com tenmoku
(data de referência 2026-12-16). Valores conferidos, sempre os mesmos:

| Medida | Valor |
|---|---|
| Altura | modele **27,27 cm** verde → **24 cm** queimada (grês encolhe 12%) |
| Ø do bojo | 20,45 cm verde → 18,0 cm queimado |
| Capacidade | ≈ 3,01 L · área 1.120,8 cm² |
| Argila / esmalte | 1.412 g e 61,6 g por peça |
| Lote de 12 | 16,95 kg de argila · 740 g de esmalte seco |
| Queima cone 6 (1.222 °C) | 22,0 h no total · ≈ 42,8 kWh (forno de 3 kW) |

O cronograma desacelera na inversão do quartzo (573–650 °C a
80 °C/h) e segura patamar de 15 min no pico. Se o esmalte não combina
com o cone, ou a argila pode deformar na temperatura escolhida, a
ficha avisa.

<p align="center">
  <img src="assets/grafico.svg" width="820" alt="Curva temperatura por tempo do cronograma de queima, gerada pelo próprio código Python">
</p>

## Como rodar

Pré-requisito: Python 3.10+ (só a biblioteca padrão, nada para baixar).

```sh
./bin/ara888 demo                            # vaso de demonstração
./bin/ara888 serve                           # ateliê web em http://127.0.0.1:8880
./bin/ara888 peca exemplo/vaso-demo.json     # resumo JSON completo
./bin/ara888 perfil exemplo/vaso-demo.json perfil.svg   # perfil com cotas
./bin/ara888 grafico assets/grafico.svg      # curva de queima da demo
make check                                   # testes + gráfico byte a byte
```

No ateliê web, a ficha da peça (altura, bojo, argila, esmalte, cone)
remodela o vaso no torno ao vivo e recalcula encolhimento, materiais
e queima — com os avisos de compatibilidade em vermelho.

## Formato da peça

JSON com `altura_cm` (medida desejada **após** a queima),
`raio_base_cm`, `raio_bojo_cm`, `raio_boca_cm`, `espessura_mm`,
`argila` (terracota, grês, porcelana, raku), `esmalte`, `cone`
(06, 04, 6, 10), `pecas_lote` e `potencia_forno_kw`. Veja
`exemplo/vaso-demo.json`.

## API local

Servidor só em `127.0.0.1:8880`:

- `GET /api/health` → `{"ok":true,"agente":"ara888","porta":8880}`
- `GET /api/demo` → peça, resumo, `perfil_svg` e `grafico_svg`
- `POST /api/peca` com o JSON da peça → resumo + perfil SVG
  (422 com o motivo se inválida)

## Testes

```sh
python3 -m unittest discover -s tests -v
```

Cobrem perfil, encolhimento por argila, cronograma/cones, avisos de
esmalte e argila, validações, SVGs determinísticos e o servidor
(health/demo/POST/página).

## Privacidade e ressalva

Nada sai da máquina: sem rede externa, sem CDN, sem telemetria.
Encolhimento e rampas são valores típicos de ateliê — faça testes com
a sua argila e o seu forno antes da fornada cheia.

## Licença

MIT © 2026 allyxzs
