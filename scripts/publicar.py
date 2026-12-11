"""Agente Publicador: agenda o vídeo aprovado no Buffer, no melhor horário de cada rede, nas 3 redes.
Uso: python scripts/publicar.py roteiros/<slug>.json <url_publica_do_mp4>
Precisa da variável BUFFER_API_KEY. Só publica nos canais do projeto listados abaixo."""
import json, sys, os, urllib.request
from datetime import datetime, timedelta, timezone

CANAIS = {
    "instagram": "6b1adf965ead0a865d84fc7c",   # @despertar_cr_ia_tivo
    "youtube": "6b1ae14b5ead0a865d85124f",     # Despertar Criativo
    "tiktok": "6b1ae31d5ead0a865d852799",      # Despertar crIAtivo
}
# Horários de Brasília. Dias úteis: YouTube antes do pico (distribui devagar),
# Instagram no início da noite, TikTok no pico da noite. Fim de semana: mais cedo.
BRT = timezone(timedelta(hours=-3))
HORARIOS = {
    "util":  {"youtube": (17, 0), "instagram": (19, 0), "tiktok": (21, 0)},
    "fds":   {"youtube": (10, 0), "instagram": (12, 0), "tiktok": (15, 0)},
}
FOLGA = timedelta(minutes=20)


def proximo_horario(rede, agora=None):
    """As 3 redes saem no mesmo dia: o primeiro dia cujo horário mais cedo
    ainda esteja pelo menos 20 min no futuro."""
    agora = agora or datetime.now(BRT)
    for dias in range(0, 4):
        d = agora + timedelta(days=dias)
        grade = HORARIOS["fds" if d.weekday() >= 5 else "util"]
        primeiro = d.replace(hour=min(grade.values())[0], minute=min(grade.values())[1], second=0, microsecond=0)
        if primeiro - agora >= FOLGA:
            h, m = grade[rede]
            return d.replace(hour=h, minute=m, second=0, microsecond=0).isoformat(timespec="seconds")
    raise RuntimeError("sem horário")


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
    # Capa: quadro do fim da 1ª cena, quando a frase de abertura já está inteira na tela.
    # O roteiro pode escolher outro momento com "capa_s" (segundos).
    capa_ms = int(1000 * p.get("capa_s", r["cenas"][0]["dur"] - 0.6))
    posts = {
        "instagram": {"text": p["legenda"] + "\n\n" + p["hashtags_instagram"],
                      "metadata": {"instagram": {"type": "reel", "shouldShareToFeed": True, "isAiGenerated": True}}},
        "tiktok": {"text": p["legenda"] + "\n\n" + p["hashtags_tiktok"],
                   "metadata": {"tiktok": {"isAiGenerated": True}}},
        "youtube": {"text": p["legenda"] + "\n\n" + p["hashtags_youtube"],
                    "metadata": {"youtube": {"type": "short", "title": p["titulo_youtube"][:100], "categoryId": "27",
                                             "madeForKids": False, "privacy": "public", "isAiGenerated": True}}},
    }
    falhas = 0
    for rede, post in posts.items():
        entrada = {"channelId": CANAIS[rede], "schedulingType": "automatic",
                   "mode": "customScheduled", "dueAt": proximo_horario(rede),
                   "text": post["text"], "metadata": post["metadata"], "assets": [{"video": {"url": url, "metadata": {"thumbnailOffset": capa_ms}}}]}
        res = gql(MUTATION, {"input": entrada})
        dados = (res.get("data") or {}).get("createPost") or {}
        if "post" in dados:
            print(f"✅ {rede}: agendado no Buffer ({dados['post'].get('dueAt')})")
        else:
            falhas += 1
            print(f"❌ {rede}: {dados.get('message') or res.get('errors')}")
    sys.exit(1 if falhas else 0)


if __name__ == "__main__":
    main()
