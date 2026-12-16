import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import core
from .web import PAGINA

PORTA = 8880


class Manipulador(BaseHTTPRequestHandler):
    def _json(self, status, corpo):
        dados = json.dumps(corpo, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(dados)))
        self.end_headers()
        self.wfile.write(dados)

    def do_GET(self):
        if self.path == "/api/health":
            self._json(200, {"ok": True, "agente": "ara888", "porta": PORTA})
        elif self.path == "/api/demo":
            p = core.peca_demo()
            self._json(200, {"peca": p, "resumo": core.resumir(p),
                             "perfil_svg": core.perfil_svg(p),
                             "grafico_svg": core.grafico_svg(p)})
        elif self.path == "/":
            dados = PAGINA.encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(dados)))
            self.end_headers()
            self.wfile.write(dados)
        else:
            self._json(404, {"erro": "não encontrado"})

    def do_POST(self):
        if self.path != "/api/peca":
            return self._json(404, {"erro": "não encontrado"})
        tamanho = int(self.headers.get("Content-Length", 0))
        if tamanho > 1_000_000:
            return self._json(413, {"erro": "corpo grande demais"})
        try:
            p = json.loads(self.rfile.read(tamanho) or b"{}")
        except json.JSONDecodeError:
            return self._json(400, {"erro": "JSON inválido"})
        erro = core.validar(p)
        if erro:
            return self._json(422, {"erro": erro})
        self._json(200, {"resumo": core.resumir(p), "perfil_svg": core.perfil_svg(p)})

    def log_message(self, *args):
        pass


def criar_servidor(porta=PORTA):
    return ThreadingHTTPServer(("127.0.0.1", porta), Manipulador)


def servir():
    print(f"ARA 888 Cerâmica & Artesanato em http://127.0.0.1:{PORTA} (Ctrl+C para sair)")
    criar_servidor().serve_forever()
