import argparse
import json
import re
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit
from dados import BASE, DADOS, TAMANHOS, exigir, importar
from motor import resolver
from verificar import verificar
import persistencia


def entrada(req):
    nome = req.get("nome")
    if nome == "importado":
        texto = req.get("texto")
        exigir(isinstance(texto, str) and len(texto) < 150000, "Arquivo ECTT vazio ou grande demais.")
        i = importar(texto)
    elif nome == "limite":
        i = importar((DADOS / "limite.ectt").read_text(encoding="utf-8"))
    else:
        exigir(nome in [str(n) for n in TAMANHOS], "Escolha um recorte disponível.")
        i = json.loads((DADOS / f"comp01-{nome}.json").read_text(encoding="utf-8"))
    exigir(len(i["salas"])*i["dias"]*i["periodos"] <= 1200 and
           sum(c["aulas"] for c in i["cursos"].values()) <= 250 and len(i["curriculos"]) <= 100,
           "Limite da interface: 250 aulas, 100 currículos e 1.200 combinações de sala e período.")
    for b in req.get("bloqueios", []):
        exigir(isinstance(b,list) and len(b)==3 and isinstance(b[0],str) and b[0] in i["cursos"]
               and type(b[1]) is int and 0 <= b[1] < i["dias"] and type(b[2]) is int
               and 0 <= b[2] < i["periodos"], "Bloqueio adicional inválido.")
        if b not in i["bloqueios"]:
            i["bloqueios"].append(b)
    return i


def executar(req):
    i = entrada(req)
    r = resolver(i, req["metodo"], **req["parametros"])
    v = verificar(i, r["grade"])
    if r["aptidao"] != [v["conflitos"], v["penalidade"]]:
        raise RuntimeError("A auditoria divergiu do núcleo de busca.")
    registro = dict(r, instancia=i, auditoria=v)
    registro["id"] = persistencia.salvar(registro)
    return registro


class Handler(BaseHTTPRequestHandler):
    def resposta(self, valor, tipo="application/json; charset=utf-8", codigo=200):
        corpo = valor if isinstance(valor,bytes) else json.dumps(valor,ensure_ascii=False).encode()
        self.send_response(codigo)
        self.send_header("Content-Type", tipo)
        self.send_header("Cache-Control","no-store")
        self.send_header("Content-Length", str(len(corpo)))
        self.end_headers()
        self.wfile.write(corpo)

    def do_GET(self):
        url = urlsplit(self.path).path
        if url == "/" or re.fullmatch(r"/[\w.-]+\.(?:js|css)", url):
            nome = "index.html" if url == "/" else url[1:]
            arquivo = BASE / "web" / "dist" / "browser" / nome
            if not arquivo.is_file():
                self.resposta({"erro":"Arquivo da interface ausente. Confira a compilação em web/dist."}, codigo=404)
                return
            tipos = {".js":"text/javascript", ".css":"text/css", ".html":"text/html"}
            self.resposta(arquivo.read_bytes(), tipos[arquivo.suffix]+"; charset=utf-8")
        elif url == "/historico":
            self.resposta(persistencia.listar())
        elif url.startswith("/historico/") and url[11:].isdigit():
            try:
                self.resposta(persistencia.obter(int(url[11:])))
            except ValueError as e:
                self.resposta({"erro": str(e)}, codigo=404)
        else:
            self.resposta({"erro":"Endereço desconhecido."}, codigo=404)

    def do_POST(self):
        try:
            exigir(self.headers.get_content_type()=="application/json", "Envie JSON.")
            tamanho = int(self.headers.get("Content-Length",0))
            exigir(0 < tamanho <= 2000000, "Entrada vazia ou maior que 2 MB.")
            req = json.loads(self.rfile.read(tamanho))
            exigir(isinstance(req,dict), "Envie um objeto JSON.")
            if self.path == "/entrada":
                valor = entrada(req)
            elif self.path == "/executar":
                valor = executar(req)
            elif self.path == "/verificar":
                valor = verificar(entrada(req), req["grade"])
            else:
                raise ValueError("Operação desconhecida.")
            self.resposta(valor)
        except (ValueError, KeyError, TypeError) as e:
            self.resposta({"erro": str(e)}, codigo=400)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--porta", type=int, default=8765)
    p.add_argument("--sem-navegador", action="store_true")
    args = p.parse_args()
    with ThreadingHTTPServer(("127.0.0.1",args.porta),Handler) as server:
        url = f"http://127.0.0.1:{server.server_port}"
        print(f"Grade Acadêmica disponível em {url} · Ctrl+C encerra.", flush=True)
        if not args.sem_navegador:
            threading.Timer(.5,webbrowser.open,args=(url,)).start()
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
