"""Agente de Áudio: narração (ElevenLabs) + trilha original gerada por código.

  python scripts/audio.py narrar <roteiro.json> <pasta>   -> <pasta>/roteiro_audio.json (durações ajustadas à fala)
  python scripts/audio.py mixar  <video.mp4> <pasta>      -> substitui o vídeo por uma versão com áudio

Sem ELEVENLABS_API_KEY/ELEVENLABS_VOICE_ID, o vídeo sai só com a trilha.
A trilha é composta aqui (sem música de terceiros), então não gera bloqueio por direitos autorais."""
import re, json, os, sys, subprocess, urllib.request, urllib.error, hashlib
import numpy as np

SR = 44100
FOLGA_FALA = 1.0          # segundos de respiro depois de cada fala
VOZ = {"stability": 0.55, "similarity_boost": 0.75, "style": 0.15, "use_speaker_boost": True}


def duracao(arq):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", arq],
                         capture_output=True, text=True, check=True).stdout
    return float(out.strip())


def texto_da_cena(c):
    if c.get("fala"):
        return c["fala"]
    if c["tipo"] == "texto":
        return " ".join(l["t"] for l in c["linhas"])
    if c["tipo"] == "ilustracao":
        return c.get("legenda", "")
    return ""


MODELOS = [m.strip() for m in os.environ.get("ELEVENLABS_MODELOS", "eleven_v4,eleven_v3,eleven_multilingual_v2").split(",") if m.strip()]
_modelo_ok = {}


def tts(texto, destino):
    """Tenta o modelo mais expressivo primeiro; se a API recusar, cai para o próximo.
    As tags de emoção ([calmo], [sério]...) só vão para v4/v3; no v2 são removidas."""
    voz = os.environ["ELEVENLABS_VOICE_ID"]
    ultimo = None
    for modelo in ([_modelo_ok["m"]] if "m" in _modelo_ok else MODELOS):
        expressivo = modelo in ("eleven_v4", "eleven_v3")
        txt = texto if expressivo else re.sub(r"\[[^\]]*\]\s*", "", texto)
        cfg = {"stability": 0.5, "similarity_boost": 0.75} if expressivo else VOZ
        req = urllib.request.Request(
            f"https://api.elevenlabs.io/v1/text-to-speech/{voz}?output_format=mp3_44100_128",
            data=json.dumps({"text": txt, "model_id": modelo, "voice_settings": cfg}).encode(),
            headers={"xi-api-key": os.environ["ELEVENLABS_API_KEY"], "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=120) as r, open(destino, "wb") as f:
                f.write(r.read())
            _modelo_ok["m"] = modelo
            return modelo
        except urllib.error.HTTPError as e:
            ultimo = f"{modelo}: HTTP {e.code} {e.read()[:160]!r}"
            print("⚠️ TTS", ultimo, file=sys.stderr)
    raise RuntimeError("Nenhum modelo de voz funcionou — " + str(ultimo))


def narrar(roteiro, pasta):
    os.makedirs(pasta, exist_ok=True)
    r = json.load(open(roteiro, encoding="utf-8"))
    chave, voz = bool(os.environ.get("ELEVENLABS_API_KEY")), bool(os.environ.get("ELEVENLABS_VOICE_ID"))
    tem_voz = chave and voz
    status = "🎙️ narração ligada" if tem_voz else (
        "🔇 sem narração: faltou " + " e ".join(n for n, ok in (("ELEVENLABS_API_KEY", chave), ("ELEVENLABS_VOICE_ID", voz)) if not ok))
    open(os.path.join(pasta, "status.txt"), "w").write(status)
    falas, t = [], 0.0
    for i, c in enumerate(r["cenas"], 1):
        texto = texto_da_cena(c).strip()
        if tem_voz and texto:
            arq = os.path.join(pasta, f"fala{i:02d}.mp3")
            modelo = tts(texto, arq)
            open(os.path.join(pasta, "status.txt"), "w").write(f"🎙️ narração ligada (modelo {modelo})")
            d = duracao(arq)
            c["dur"] = round(max(float(c.get("dur", 2.4)), d + FOLGA_FALA), 2)
            falas.append({"arquivo": arq, "inicio": round(t + 0.25, 3)})
        t += float(c.get("dur", 2.4))
    r["_audio"] = {"falas": falas, "total": round(t, 3)}
    json.dump(r, open(os.path.join(pasta, "roteiro_audio.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(os.path.join(pasta, "roteiro_audio.json"))
    print(("🎙️ narração: " + str(len(falas)) + " falas") if tem_voz else "🎵 sem chave de voz: só trilha", file=sys.stderr)


# ---------- trilha original ----------
ESCALAS = {  # progressões calmas (graus em semitons a partir da tônica), uma por episódio
    "menor": [[0, 3, 7, 10], [-4, 0, 3, 7], [-9, -5, 0, 3], [-2, 2, 5, 9]],   # i  VI  III  VII
    "maior": [[0, 4, 7, 11], [-3, 0, 4, 7], [-7, -3, 0, 4], [-5, -1, 2, 7]],  # I  vi  IV  V
}


def hz(semi, base):
    return base * 2 ** (semi / 12)


def trilha(total, semente):
    rng = np.random.default_rng(semente)
    n = int((total + 1.5) * SR)
    out = np.zeros(n, np.float32)
    t_all = np.arange(n) / SR
    base = 110 * 2 ** (rng.integers(-3, 4) / 12)            # tônica varia por episódio
    prog = ESCALAS["menor" if rng.random() < 0.6 else "maior"]
    acorde_dur = 4.0
    # pad: senos levemente desafinados com entrada/saída suave
    for k in range(int(np.ceil(n / SR / acorde_dur))):
        ini, fim = int(k * acorde_dur * SR), min(n, int((k + 1) * acorde_dur * SR + 1.2 * SR))
        tt = t_all[ini:fim] - k * acorde_dur
        env = np.minimum(1, tt / 1.2) * np.minimum(1, np.maximum(0, (acorde_dur + 1.2 - tt) / 1.2))
        for s in prog[k % 4]:
            f = hz(s, base * 2)
            for det in (-0.12, 0.12):
                out[ini:fim] += 0.035 * env * np.sin(2 * np.pi * (f + det) * tt)
        out[ini:fim] += 0.05 * env * np.sin(2 * np.pi * hz(prog[k % 4][0], base / 2) * tt)  # baixo
    # piano: notas soltas do acorde, com harmônicos e decaimento
    passo = 0.5
    for j in range(int(total / passo)):
        if rng.random() < 0.45:
            continue
        acorde = prog[int(j * passo / acorde_dur) % 4]
        f = hz(acorde[rng.integers(0, 4)] + 12 * rng.integers(1, 3), base * 2)
        ini = int(j * passo * SR)
        tt = np.arange(int(2.5 * SR)) / SR
        nota = sum(a * np.sin(2 * np.pi * f * h * tt) for h, a in ((1, 1), (2, 0.35), (3, 0.12)))
        nota *= np.exp(-tt * 2.2) * np.minimum(1, tt / 0.005) * 0.06 * (0.7 + 0.3 * rng.random())
        fim = min(n, ini + len(tt))
        out[ini:fim] += nota[:fim - ini]
    # reverb: convolução com ruído que decai
    ir_t = np.arange(int(1.8 * SR)) / SR
    ir = rng.standard_normal(len(ir_t)).astype(np.float32) * np.exp(-ir_t * 3.0)
    ir[0] = 1
    L = len(out) + len(ir) - 1
    nfft = 1 << (L - 1).bit_length()
    molhado = np.fft.irfft(np.fft.rfft(out, nfft) * np.fft.rfft(ir, nfft), nfft)[:n]
    mix = 0.55 * out + 0.45 * molhado / (np.abs(molhado).max() + 1e-9) * np.abs(out).max()
    # entrada e saída
    fade = np.ones(n)
    fi, fo = int(0.8 * SR), int(1.5 * SR)
    fade[:fi] = np.linspace(0, 1, fi)
    fade[n - fo:] = np.linspace(1, 0, fo)
    mix *= fade
    mix /= np.abs(mix).max() + 1e-9
    return (mix * 0.8 * 32767).astype(np.int16)


def mixar(video, pasta):
    r = json.load(open(os.path.join(pasta, "roteiro_audio.json"), encoding="utf-8"))
    total = duracao(video)
    semente = int(hashlib.md5(r.get("slug", "x").encode()).hexdigest()[:8], 16)
    wav = os.path.join(pasta, "trilha.wav")
    import wave
    with wave.open(wav, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(trilha(total, semente).tobytes())
    falas = r["_audio"]["falas"]
    entradas = ["-i", video, "-i", wav]
    filtros, rotulos = [], []
    for k, f in enumerate(falas):
        entradas += ["-i", f["arquivo"]]
        ms = int(f["inicio"] * 1000)
        filtros.append(f"[{k + 2}:a]aresample={SR},adelay={ms}|{ms},volume=1.0[f{k}]")
        rotulos.append(f"[f{k}]")
    if falas:
        filtros.append("".join(rotulos) + f"amix=inputs={len(falas)}:normalize=0,apad[voz]")
        filtros.append("[voz]asplit=2[voz1][voz2]")
        filtros.append(f"[1:a]volume=0.32[mus]")
        filtros.append("[mus][voz2]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[musd]")
        filtros.append("[musd][voz1]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
    else:
        filtros.append("[1:a]volume=0.6,loudnorm=I=-16:TP=-1.5:LRA=11[a]")
    tmp = video.replace(".mp4", ".audio.tmp.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *entradas, "-filter_complex", ";".join(filtros),
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", str(SR),
                    "-t", f"{total:.3f}", "-movflags", "+faststart", tmp], check=True)
    os.replace(tmp, video)
    print(f"🔊 áudio aplicado em {video}", file=sys.stderr)


if __name__ == "__main__":
    {"narrar": narrar, "mixar": mixar}[sys.argv[1]](sys.argv[2], sys.argv[3])
