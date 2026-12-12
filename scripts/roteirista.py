"""Agente Roteirista: tema -> roteiro JSON validado (usa a API do Claude).
Uso: python scripts/roteirista.py "tema" [arquivo_roteiro_anterior.json "pedido de ajuste"]
Precisa da variável ANTHROPIC_API_KEY. Escreve o roteiro em roteiros/<slug>.json e imprime o caminho."""
import json, os, re, sys, unicodedata, urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELO = os.environ.get("MODELO", "claude-sonnet-5-5")
FUNDOS = {"tela", "porta", "desenho", "janela", "caminho", "lampada", "olho", "juntos",
          "papel_amassado", "porta_luz", "maos", "tentativas", "degraus", "amanhecer"}
PROIBIDO = re.compile(r"\b(eu sou|sou designer|meu trabalho|meu cliente|layout|designer)\b", re.I)


def chamar_claude(system, mensagens):
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=json.dumps({"model": MODELO, "max_tokens": 2000, "system": system, "messages": mensagens}).encode(),
        headers={"x-api-key": os.environ["ANTHROPIC_API_KEY"], "anthropic-version": "2023-06-01",
                 "content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        resp = json.load(r)
    return "".join(b.get("text", "") for b in resp["content"])


def extrair_json(txt):
    i, j = txt.find("{"), txt.rfind("}")
    return json.loads(txt[i:j + 1])


def problemas(r):
    erros = []
    cenas = r.get("cenas", [])
    if not 5 <= len(cenas) <= 8:
        erros.append(f"use entre 5 e 8 cenas (veio {len(cenas)})")
    if not cenas or cenas[-1].get("tipo") != "fim":
        erros.append("a última cena precisa ser {\"tipo\":\"fim\"}")
    total = sum(float(c.get("dur", 2.2)) for c in cenas)
    if not 22 <= total <= 36:
        erros.append(f"duração total {total:.1f}s fora de 22–36s")
    for n, c in enumerate(cenas, 1):
        if c.get("tipo") == "texto":
            if c.get("fundo") not in FUNDOS:
                erros.append(f"cena {n}: fundo '{c.get('fundo')}' não existe")
            for l in c.get("linhas", []):
                lim = 16 if l.get("estilo") in ("destaque", "manuscrita") else 22
                if len(l["t"]) > lim + 2:
                    erros.append(f"cena {n}: linha longa demais ({len(l['t'])} > {lim}): {l['t']}")
    texto = json.dumps(r, ensure_ascii=False)
    if PROIBIDO.search(texto):
        erros.append("o texto fala do autor ou de trabalho de design — proibido pela regra 2")
    if "publicacao" not in r:
        erros.append("faltou o bloco publicacao")
    return erros


def slugify(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s if s.startswith("ep-") else "ep-" + s


def main():
    tema = sys.argv[1]
    system = open(os.path.join(RAIZ, "agentes", "roteirista.md"), encoding="utf-8").read()
    ref = os.path.join(RAIZ, "agentes", "referencias.md")
    if os.path.exists(ref):
        system += "\n\n---\n\n" + open(ref, encoding="utf-8").read()
    anteriores = sorted(f for f in os.listdir(os.path.join(RAIZ, "roteiros")) if f.endswith(".json"))
    if not tema.strip():
        tema = ("escolha você um tema novo dentro do posicionamento do canal (evolução pessoal, "
                "olhar · criar · mudar, design e IA como parte do mundo), diferente dos já feitos")
    # fundos dos 3 últimos episódios: o novo deve usar ilustrações diferentes
    usados = []
    for f in anteriores[-3:]:
        try:
            usados += [c.get("fundo") for c in json.load(open(os.path.join(RAIZ, "roteiros", f), encoding="utf-8"))["cenas"] if c.get("fundo")]
        except Exception:
            pass
    pedido = f"Tema do episódio: {tema}\nEpisódios já feitos (não repita): {', '.join(anteriores)}"
    if usados:
        pedido += ("\nFundos usados nos episódios recentes (evite repetir; prefira os que ficaram de fora e "
                   "varie as cenas dentro do episódio): " + ", ".join(sorted(set(usados))))
    if len(sys.argv) > 3:
        antigo = open(sys.argv[2], encoding="utf-8").read()
        pedido += f"\n\nRoteiro atual:\n{antigo}\n\nAjuste pedido pelo dono do canal: {sys.argv[3]}\nMantenha o mesmo slug."
    msgs = [{"role": "user", "content": pedido}]
    for tentativa in range(3):
        resposta = chamar_claude(system, msgs)
        try:
            r = extrair_json(resposta)
            erros = problemas(r)
        except Exception as e:
            erros = [f"JSON inválido: {e}"]
        if not erros:
            break
        msgs += [{"role": "assistant", "content": resposta},
                 {"role": "user", "content": "Corrija estes problemas e devolva só o JSON:\n- " + "\n- ".join(erros)}]
    else:
        sys.exit("Roteirista não conseguiu um roteiro válido: " + "; ".join(erros))
    r["slug"] = slugify(r["slug"])
    caminho = os.path.join(RAIZ, "roteiros", r["slug"] + ".json")
    json.dump(r, open(caminho, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(caminho)


if __name__ == "__main__":
    main()
