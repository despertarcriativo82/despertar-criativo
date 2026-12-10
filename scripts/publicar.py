"""Agente Publicador: envia o vídeo aprovado para a fila do Buffer nas 3 redes.
Uso: python scripts/publicar.py roteiros/<slug>.json <url_publica_do_mp4>
Precisa da variável BUFFER_API_KEY. Só publica nos canais do projeto listados abaixo."""
import json, sys, os, urllib.request

CANAIS = {
    "instagram": "6b1adf965ead0a865d84fc7c",   # @despertar_cr_ia_tivo
    "youtube": "6b1ae14b5ead0a865d85124f",     # Despertar Criativo
    "tiktok": "6b1ae31d5ead0a865d852799",      # Despertar crIAtivo
}
MUTATION = """mutation CriarPost($input: CreatePostInput!) {
  createPost(input: $input) {
    ... on PostActionSuccess { post { id status dueAt } }
    ... on MutationError { message }
  }
}"""


def gql(query, variables):
    req = urllib.request.Request(
        "https://api.buffer.com", data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": "Bearer " + os.environ["BUFFER_API_KEY"], "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def main():
    r = json.load(open(sys.argv[1], encoding="utf-8"))
    url = sys.argv[2]
    p = r["publicacao"]
    aviso = "\n\nHistória fictícia · conteúdo feito com apoio de IA."
    posts = {
        "instagram": {"text": p["legenda"] + aviso + "\n\n" + p["hashtags_instagram"],
                      "metadata": {"instagram": {"type": "reel", "shouldShareToFeed": True, "isAiGenerated": True}}},
        "tiktok": {"text": p["legenda"] + "\n\n" + p["hashtags_tiktok"],
                   "metadata": {"tiktok": {"isAiGenerated": True}}},
        "youtube": {"text": p["legenda"] + aviso + "\n\n" + p["hashtags_youtube"],
                    "metadata": {"youtube": {"type": "short", "title": p["titulo_youtube"][:100], "categoryId": "27",
                                             "madeForKids": False, "privacy": "public", "isAiGenerated": True}}},
    }
    falhas = 0
    for rede, post in posts.items():
        entrada = {"channelId": CANAIS[rede], "schedulingType": "automatic", "mode": "addToQueue",
                   "text": post["text"], "metadata": post["metadata"], "assets": [{"video": {"url": url}}]}
        res = gql(MUTATION, {"input": entrada})
        dados = (res.get("data") or {}).get("createPost") or {}
        if "post" in dados:
            print(f"✅ {rede}: na fila do Buffer ({dados['post'].get('dueAt')})")
        else:
            falhas += 1
            print(f"❌ {rede}: {dados.get('message') or res.get('errors')}")
    sys.exit(1 if falhas else 0)


if __name__ == "__main__":
    main()
