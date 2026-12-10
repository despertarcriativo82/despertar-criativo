"""Abre (ou atualiza) a issue de aprovação com o vídeo e os textos de cada rede."""
import json, os, subprocess, sys

r = json.load(open(sys.argv[1], encoding="utf-8"))
repo = os.environ["GITHUB_REPOSITORY"]
slug = r["slug"]
url = f"https://github.com/{repo}/releases/download/{slug}/{slug}.mp4"
falas = "\n".join("> " + " ".join(l["t"] for l in c["linhas"]) for c in r["cenas"] if c.get("tipo") == "texto")
p = r["publicacao"]
audio = open("saida/audio_status.txt").read().strip() if os.path.exists("saida/audio_status.txt") else ""
corpo = f"""## 🎬 {slug}

**▶️ Assistir o vídeo:** {url}

{audio}

**Roteiro**
{falas}

**YouTube:** {p['titulo_youtube']}
**Legenda:** {p['legenda']}
**Instagram:** {p['hashtags_instagram']}
**TikTok:** {p['hashtags_tiktok']}

---
Responda com um comentário:
- `/aprovar` → vai para a fila do Buffer nas 3 redes
- `/ajustar o que você quer mudar` → refaço o roteiro e o vídeo
- `/descartar` → arquivo sem publicar
"""
existente = subprocess.run(["gh", "issue", "list", "--label", "aprovacao", "--search", slug, "--json", "number", "-q", ".[0].number"],
                           capture_output=True, text=True).stdout.strip()
subprocess.run(["gh", "label", "create", "aprovacao", "--color", "138D36", "--force"], capture_output=True)
if existente:
    subprocess.run(["gh", "issue", "comment", existente, "--body", "Nova versão pronta 👇\n\n" + corpo], check=True)
else:
    subprocess.run(["gh", "issue", "create", "--title", f"Aprovar: {slug}", "--label", "aprovacao", "--body", corpo], check=True)
