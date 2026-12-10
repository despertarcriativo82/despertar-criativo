"""Piloto Despertar Criativo — Short vertical 1080x1920, só texto + ilustração.
Uso: python3 piloto.py stills   -> PNGs de conferência
     python3 piloto.py render   -> cenas mp4 + piloto.mp4
"""
import sys, math, subprocess, os
import numpy as np
import cairocffi as cairo
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from ilustra import LIB
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
BG = (0x1A/255, 0x1A/255, 0x1A/255)
CREME = (0xF0, 0xEE, 0xD7)
VERDE = (0x13, 0x8D, 0x36)
VERDE_CLARO = (0x4C, 0xC2, 0x6E)
MONT = os.path.join(AQUI, "..", "fonts", "Montserrat.ttf")
CAV = os.path.join(AQUI, "..", "fonts", "Caveat-Bold.woff")
OUT = os.environ.get("SAIDA", "saida")
os.makedirs(OUT, exist_ok=True)

def mont(size, weight="ExtraBold"):
    f = ImageFont.truetype(MONT, size)
    f.set_variation_by_name(weight)
    return f

def cav(size):
    return ImageFont.truetype(CAV, size)

def text_surface(txt, font, color, pad=30):
    """Desenha uma linha com Pillow e devolve (surface cairo, largura, altura)."""
    l, t, r, b = font.getbbox(txt)
    w, h = r - l + pad * 2, b - t + pad * 2
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((pad - l, pad - t), txt, font=font, fill=color + (255,))
    a = np.asarray(im).astype(np.uint16)
    alpha = a[..., 3:4]
    prem = (a[..., :3] * alpha // 255).astype(np.uint8)
    bgra = np.dstack([prem[..., 2], prem[..., 1], prem[..., 0], a[..., 3].astype(np.uint8)])
    bgra = np.ascontiguousarray(bgra)
    surf = cairo.ImageSurface.create_for_data(bytearray(bgra.tobytes()), cairo.FORMAT_ARGB32, w, h, w * 4)
    return surf, w, h, pad

def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3

# ---------- linhas de texto: (texto, estilo, tamanho) ----------
# estilo: "b" = Montserrat ExtraBold creme, "v" = Caveat verde (destaque), "c" = Caveat creme, "m" = Montserrat Medium creme
def build_lines(spec):
    out = []
    for txt, st, size in spec:
        if st == "b":
            s = text_surface(txt, mont(size), CREME)
        elif st == "m":
            s = text_surface(txt, mont(size, "Medium"), CREME)
        elif st == "v":
            s = text_surface(txt, cav(size), VERDE_CLARO)
        else:
            s = text_surface(txt, cav(size), CREME)
        out.append((s, st))
    return out

def back(x):
    x = max(0.0, min(1.0, x)); c = 2.2
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

def draw_text_block(ctx, lines, t, y_center, start=0.25, stagger=0.55, gap=24, underline=True):
    """Linhas entram rápido; destaques manuscritos 'saltam' e ganham traço verde."""
    heights = [s[2] - 2 * s[3] for s, _ in lines]
    total = sum(heights) + gap * (len(lines) - 1)
    y = y_center - total / 2
    for i, ((surf, w, h, pad), st) in enumerate(lines):
        t0 = start + i * stagger + (0.35 if st in ("v", "c") else 0)
        p = ease((t - t0) / 0.75)
        if p > 0:
            x = 90 - pad
            ctx.save()
            if st in ("v", "c"):
                k = 0.55 + 0.45 * back((t - t0) / 0.38)
                cx, cy = 90, y + heights[i] / 2
                ctx.translate(cx, cy); ctx.scale(k, k); ctx.translate(-cx, -cy)
                yy = y - pad
            else:
                yy = y - pad + (1 - p) * 70
            ctx.set_source_surface(surf, x, yy)
            ctx.paint_with_alpha(p)
            ctx.restore()
            if st == "v" and underline:
                q = ease((t - t0 - 0.25) / 0.3)
                if q > 0:
                    tw = w - 2 * pad
                    base = y + heights[i] + 14
                    ctx.save()
                    ctx.set_source_rgb(*[c / 255 for c in VERDE])
                    ctx.set_line_width(9)
                    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
                    n = 40
                    ctx.move_to(90, base)
                    for kk in range(1, int(n * q) + 1):
                        u = kk / n
                        ctx.line_to(90 + tw * u, base + math.sin(u * math.pi * 3) * 5 - u * 8)
                    ctx.stroke()
                    ctx.restore()
        y += heights[i] + gap + (18 if (i + 1 < len(lines) and lines[i + 1][1] in ("v", "c")) else 0)

def bg(ctx):
    ctx.set_source_rgb(*BG)
    ctx.paint()
    # vinheta leve
    g = cairo.RadialGradient(W / 2, H * 0.45, 200, W / 2, H * 0.45, 1300)
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(1, 0, 0, 0, 0.45)
    ctx.set_source(g)
    ctx.paint()

def marca(ctx, alpha=0.55):
    """Assinatura pequena no topo."""
    global _sig
    if "_sig" not in globals():
        _sig = text_surface("DESPERTAR CRIATIVO", mont(26), CREME)
    s, w, h, pad = _sig
    ctx.save()
    ctx.set_source_surface(s, 90 - pad, 230 - pad)
    ctx.paint_with_alpha(alpha)
    ctx.restore()

# ---------- ilustração (cena 3) ----------
def ilustracao(ctx, t, dur):
    z = 1.0 + 0.16 * ease(t / dur)
    ctx.save()
    ctx.translate(W / 2, H * 0.47)
    ctx.scale(z, z)
    ctx.translate(-W / 2, -H * 0.47)
    # parede e chão
    ctx.set_source_rgb(0.125, 0.125, 0.118); ctx.rectangle(0, 0, W, H); ctx.fill()
    ctx.set_source_rgb(0.085, 0.085, 0.08); ctx.rectangle(0, 1240, W, H - 1240); ctx.fill()
    # porta à direita, entreaberta com luz creme
    ctx.set_source_rgb(0.07, 0.07, 0.065); ctx.rectangle(760, 560, 250, 690); ctx.fill()
    g = cairo.LinearGradient(760, 0, 1010, 0)
    g.add_color_stop_rgba(0, 0.94, 0.93, 0.84, 0.20)
    g.add_color_stop_rgba(1, 0.94, 0.93, 0.84, 0.04)
    ctx.set_source(g); ctx.rectangle(770, 570, 230, 670); ctx.fill()
    # criança na porta, segurando um desenho
    ctx.set_source_rgb(0.05, 0.05, 0.045)
    ctx.arc(880, 900, 46, 0, 2 * math.pi); ctx.fill()
    rounded(ctx, 830, 950, 100, 200, 40); ctx.fill()
    ctx.rectangle(840, 1130, 32, 115); ctx.fill(); ctx.rectangle(888, 1130, 32, 115); ctx.fill()
    # papel (o desenho) — balança levemente
    ang = math.sin(t * 2.2) * 0.04
    ctx.save(); ctx.translate(820, 1010); ctx.rotate(-0.15 + ang)
    ctx.set_source_rgb(*[c / 255 for c in CREME]); ctx.rectangle(-70, -50, 92, 70); ctx.fill()
    ctx.set_source_rgb(*[c / 255 for c in VERDE]); ctx.set_line_width(4)
    ctx.arc(-38, -20, 13, 0, 2 * math.pi); ctx.stroke()
    ctx.move_to(-60, 10); ctx.curve_to(-40, -5, -20, 15, 10, 0); ctx.stroke()
    ctx.restore()
    # mesa
    ctx.set_source_rgb(0.16, 0.155, 0.14); ctx.rectangle(40, 1050, 620, 34); ctx.fill()
    ctx.rectangle(80, 1084, 26, 200); ctx.fill(); ctx.rectangle(600, 1084, 26, 200); ctx.fill()
    # luminária verde
    ctx.set_source_rgb(0.2, 0.2, 0.19); ctx.set_line_width(10)
    ctx.move_to(110, 1050); ctx.line_to(150, 860); ctx.line_to(250, 800); ctx.stroke()
    flick = 0.92 + 0.08 * math.sin(t * 7.0) * math.sin(t * 3.1)
    g = cairo.RadialGradient(262, 820, 10, 262, 820, 520)
    g.add_color_stop_rgba(0, 0.30, 0.76, 0.43, 0.55 * flick)
    g.add_color_stop_rgba(1, 0.07, 0.55, 0.21, 0)
    ctx.set_source(g); ctx.arc(262, 820, 520, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgb(*[c / 255 for c in VERDE_CLARO]); ctx.arc(262, 822, 22, 0, 2 * math.pi); ctx.fill()
    # notebook com brilho verde
    ctx.set_source_rgb(0.1, 0.1, 0.095)
    ctx.move_to(300, 1050); ctx.line_to(540, 1050); ctx.line_to(560, 1040); ctx.line_to(320, 1040); ctx.close_path(); ctx.fill()
    ctx.save(); ctx.translate(330, 1040); ctx.rotate(-0.12)
    ctx.set_source_rgb(0.08, 0.08, 0.075); ctx.rectangle(0, -170, 220, 170); ctx.fill()
    g = cairo.LinearGradient(0, -170, 0, 0)
    g.add_color_stop_rgb(0, 0.30, 0.76, 0.43); g.add_color_stop_rgb(1, 0.07, 0.55, 0.21)
    ctx.set_source(g); ctx.rectangle(10, -160, 200, 150); ctx.fill()
    # "layout" na tela: blocos que piscam
    ctx.set_source_rgba(0.94, 0.93, 0.84, 0.85)
    ctx.rectangle(25, -145, 120, 16); ctx.fill()
    ctx.rectangle(25, -118, 80, 10); ctx.fill()
    cur = (int(t * 2) % 2)
    ctx.set_source_rgba(0.94, 0.93, 0.84, 0.6 if cur else 0.2); ctx.rectangle(25, -90, 170, 60); ctx.fill()
    ctx.restore()
    # pai de costas, iluminado pela tela
    ctx.set_source_rgb(0.04, 0.04, 0.038)
    ctx.arc(430, 900, 62, 0, 2 * math.pi); ctx.fill()
    rounded(ctx, 325, 965, 215, 260, 70); ctx.fill()
    ctx.rectangle(340, 1150, 190, 140); ctx.fill()
    # contorno verde (luz da tela)
    ctx.set_source_rgba(0.30, 0.76, 0.43, 0.55); ctx.set_line_width(4)
    ctx.arc(430, 900, 62, math.pi * 1.05, math.pi * 1.6); ctx.stroke()
    ctx.restore()

def rounded(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()

# ---------- roteiro ----------
B, V, C, M = "b", "v", "c", "m"
import json
STYLE = {"bold": B, "destaque": V, "manuscrita": C, "leve": M}

def load_roteiro(path):
    """Roteiro JSON -> lista de cenas que o motor entende."""
    r = json.load(open(path, encoding="utf-8"))
    cenas = []
    for i, c in enumerate(r["cenas"], 1):
        nome = f"{i:02d}"
        if c["tipo"] == "texto":
            spec = {"linhas": [(l["t"], STYLE[l.get("estilo", "bold")], l.get("tam", 150 if l.get("estilo") in ("destaque", "manuscrita") else 80)) for l in c["linhas"]],
                    "fundo": c.get("fundo")}
        elif c["tipo"] == "ilustracao":
            spec = {"linhas": [(c["legenda"], M, 56)] if c.get("legenda") else [], "fundo": c.get("id", "porta"), "legenda": True}
        else:
            spec = "FIM"
        cenas.append((nome, float(c.get("dur", 2.4)), spec))
    return r, cenas

ROTEIRO, SCENES = load_roteiro(os.environ["ROTEIRO"])

TOTAL = sum(d for _, d, _ in SCENES)

def frames_for(name, dur, spec):
    n = int(round(dur * FPS))
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    lines = build_lines(spec["linhas"]) if isinstance(spec, dict) else None
    if spec == "FIM":
        logo = build_lines([("DESPERTAR", B, 120)])
        cr = [text_surface(p, mont(120), col) for p, col in (("CR", CREME), ("IA", VERDE), ("TIVO", CREME))]
        tag = text_surface("olhar · criar · mudar", cav(84), VERDE_CLARO)
        foot = text_surface("História fictícia · feito com apoio de IA", mont(28, "Medium"), (0x9D, 0x9B, 0x8A))
    for f in range(n):
        t = f / FPS
        ctx.set_operator(cairo.OPERATOR_OVER)
        # entrada calma: o quadro assenta devagar (1,5%)
        pz = 1 + 0.015 * (1 - ease(t / 0.9))
        ctx.save(); ctx.translate(W / 2, H / 2); ctx.scale(pz, pz); ctx.translate(-W / 2, -H / 2)
        if isinstance(spec, dict) and spec.get("fundo"):
            z = 1.0 + 0.10 * ease(t / dur)
            ctx.save(); ctx.translate(W / 2, H * 0.6); ctx.scale(z, z); ctx.translate(-W / 2, -H * 0.6)
            LIB[spec["fundo"]](ctx, t, dur)
            ctx.restore()
            if spec.get("legenda"):
                g = cairo.LinearGradient(0, 1300, 0, 1560)
                g.add_color_stop_rgba(0, 0, 0, 0, 0); g.add_color_stop_rgba(1, 0, 0, 0, 0.75)
                ctx.set_source(g); ctx.rectangle(0, 1300, W, 620); ctx.fill()
                draw_text_block(ctx, lines, t, 1440, start=0.3)
            else:
                g = cairo.LinearGradient(0, 300, 0, 980)
                g.add_color_stop_rgba(0, 0.06, 0.06, 0.06, 0.92); g.add_color_stop_rgba(0.7, 0.06, 0.06, 0.06, 0.7); g.add_color_stop_rgba(1, 0, 0, 0, 0)
                ctx.set_source(g); ctx.rectangle(0, 0, W, 980); ctx.fill()
                draw_text_block(ctx, lines, t, 600, start=0.1 if name == "01" else 0.35)
            marca(ctx)
        elif spec == "FIM":
            bg(ctx)
            p = ease((t - 0.05) / 0.4)
            s, w, h, pad = logo[0][0]
            yb = 760 + (1 - p) * 40
            ctx.save(); ctx.set_source_surface(s, (W - (w - 2 * pad)) / 2 - pad, yb - pad); ctx.paint_with_alpha(p); ctx.restore()
            tot = sum(c[1] - 2 * c[3] for c in cr)
            x = (W - tot) / 2
            for s, w, h, pad in cr:
                ctx.save(); ctx.set_source_surface(s, x - pad, yb + 128 - pad); ctx.paint_with_alpha(p); ctx.restore()
                x += w - 2 * pad
            q = ease((t - 0.45) / 0.4)
            s, w, h, pad = tag
            ctx.save(); ctx.set_source_surface(s, (W - (w - 2 * pad)) / 2 - pad, 1040 - pad + (1 - q) * 30); ctx.paint_with_alpha(q); ctx.restore()
            r = ease((t - 0.8) / 0.4)
            s, w, h, pad = foot
            ctx.save(); ctx.set_source_surface(s, (W - (w - 2 * pad)) / 2 - pad, 1500 - pad); ctx.paint_with_alpha(r * 0.9); ctx.restore()
        else:
            bg(ctx)
            z = 1.0 + 0.035 * (t / dur)
            ctx.save(); ctx.translate(W / 2, 900); ctx.scale(z, z); ctx.translate(-W / 2, -900)
            draw_text_block(ctx, lines, t, 900, start=0.1 if name == "01" else 0.3)
            ctx.restore()
            marca(ctx)
        ctx.restore()
        # fade de entrada/saída da cena
        fin = 1 if name == "01" else min(1, t / 0.35)
        fout = min(1, (dur - t) / 0.45) if spec != "FIM" else min(1, (dur - t) / 0.8)
        a = 1 - min(fin, fout)
        if a > 0:
            ctx.set_source_rgba(*BG, a); ctx.paint()
        # barra de progresso verde no topo
        el = sum(d for nm, d, _ in SCENES if nm < name) + t
        ctx.set_source_rgb(*[c / 255 for c in VERDE]); ctx.rectangle(0, 0, W * el / TOTAL, 8); ctx.fill()
        surf.flush()
        yield surf

def to_rgb24(surf):
    a = np.frombuffer(surf.get_data(), np.uint8).reshape(H, W, 4)
    return a[..., [2, 1, 0]].tobytes()

def render_scene(name, dur, spec):
    tmp = f"{OUT}/cena{name}.tmp.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS), tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for s in frames_for(name, dur, spec):
        p.stdin.write(to_rgb24(s))
    p.stdin.close()
    if p.wait() == 0:
        os.replace(tmp, f"{OUT}/cena{name}.mp4")

def stills():
    picks = {"01": 0.35, "03": 2.0, "07": 1.5, "08": 1.6}
    for name, dur, spec in SCENES:
        if name in picks:
            for i, s in enumerate(frames_for(name, dur, spec)):
                if i == int(picks[name] * FPS):
                    Image.frombytes("RGB", (W, H), to_rgb24(s)).save(f"{OUT}/still{name}.png")
                    break

if __name__ == "__main__":
    if sys.argv[1] == "stills":
        stills()
    else:
        names = sys.argv[2:] or [s[0] for s in SCENES]
        for name, dur, spec in SCENES:
            if name in names:
                render_scene(name, dur, spec)
        with open(f"{OUT}/lista.txt", "w") as fh:
            for s in SCENES:
                fh.write(f"file 'cena{s[0]}.mp4'\n")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"{OUT}/lista.txt", "-c", "copy",
                        f"{OUT}/{ROTEIRO['slug']}.mp4"], check=True)
