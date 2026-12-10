# Despertar Criativo — central de produção

**olhar · criar · mudar**

Como funciona:
1. **Produzir episódio** (aba *Actions* → *Produzir episódio* → *Run workflow*): informe um tema ou deixe em branco para usar o próximo de `pautas.md`.
2. O **Roteirista** (API do Claude) escreve o roteiro seguindo `agentes/roteirista.md`.
3. O **Motor** (`motor/`) gera o Short vertical 1080×1920 com a identidade do canal.
4. Abre uma *issue* **Aprovar: …** com o vídeo e os textos. Pelo app do GitHub no celular, comente:
   - `/aprovar` → vai para a fila do Buffer (Instagram Reels, YouTube Shorts, TikTok), marcado como conteúdo com IA
   - `/ajustar ...` → refaz roteiro e vídeo
   - `/descartar` → arquiva sem publicar

Segredos necessários (Settings → Secrets and variables → Actions): `ANTHROPIC_API_KEY`, `BUFFER_API_KEY`.

Regras de conteúdo: histórias fictícias, em terceira pessoa, mensagem e não aula — nada sobre o autor.
