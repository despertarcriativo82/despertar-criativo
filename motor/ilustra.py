"""Biblioteca de ilustrações animadas — Despertar Criativo.
Cada função desenha um quadro 1080x1920 em t segundos (dur = duração da cena).
Estilo: grafite, silhuetas chapadas, luz verde, detalhes em creme."""
import math, random
import cairocffi as cairo

W, H = 1080, 1920
CR = (0.94, 0.93, 0.84)
VD = (0.075, 0.553, 0.212)
VC = (0.298, 0.761, 0.431)
SIL = (0.035, 0.035, 0.033)

def ease(x):
    x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3

def rr(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0); ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi); ctx.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    ctx.close_path()

def glow(ctx, x, y, r, a=0.55, col=VC):
    g = cairo.RadialGradient(x, y, 4, x, y, r)
    g.add_color_stop_rgba(0, *col, a); g.add_color_stop_rgba(1, *VD, 0)
    ctx.set_source(g); ctx.arc(x, y, r, 0, 2 * math.pi); ctx.fill()

def fundo(ctx, top=(0.13, 0.13, 0.12), bot=(0.07, 0.07, 0.065)):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *top); g.add_color_stop_rgb(1, *bot)
    ctx.set_source(g); ctx.paint()

def pessoa_costas(ctx, cx, cy, s=1.0, col=SIL):
    """Silhueta de costas: cabeça em (cx,cy)."""
    ctx.set_source_rgb(*col)
    ctx.arc(cx, cy, 70 * s, 0, 2 * math.pi); ctx.fill()
    rr(ctx, cx - 135 * s, cy + 75 * s, 270 * s, 600 * s, 90 * s); ctx.fill()

def crianca(ctx, cx, cy, s=1.0, col=SIL):
    ctx.set_source_rgb(*col)
    ctx.arc(cx, cy, 46 * s, 0, 2 * math.pi); ctx.fill()
    rr(ctx, cx - 50 * s, cy + 50 * s, 100 * s, 200 * s, 40 * s); ctx.fill()
    ctx.rectangle(cx - 40 * s, cy + 230 * s, 32 * s, 115 * s); ctx.fill()
    ctx.rectangle(cx + 8 * s, cy + 230 * s, 32 * s, 115 * s); ctx.fill()

# ---------------- cenas ----------------

def tela(ctx, t, dur, n=100):
    """Pessoa diante de uma tela enorme que se enche de imagens."""
    fundo(ctx, (0.09, 0.09, 0.085), (0.04, 0.04, 0.038))
    x0, y0, w, h = 110, 820, 860, 620
    glow(ctx, W / 2, y0 + h / 2, 900, 0.35)
    ctx.set_source_rgb(0.05, 0.12, 0.07); ctx.rectangle(x0, y0, w, h); ctx.fill()
    cols, rows = 10, 10
    tw, th = w / cols, h / rows
    rnd = random.Random(7)
    order = list(range(cols * rows)); rnd.shuffle(order)
    shown = int(min(n, cols * rows) * ease(t / (dur * 0.7)))
    for k in order[:shown]:
        i, j = k % cols, k // cols
        b = 0.35 + 0.5 * rnd.random()
        ctx.set_source_rgb(VC[0] * b + 0.2, VC[1] * b, VC[2] * b + 0.1)
        ctx.rectangle(x0 + i * tw + 4, y0 + j * th + 4, tw - 8, th - 8); ctx.fill()
    ctx.set_source_rgba(*CR, 0.08); ctx.set_line_width(6); ctx.rectangle(x0, y0, w, h); ctx.stroke()
    pessoa_costas(ctx, W / 2, 1480 - 10 * math.sin(t * 1.5))

def porta(ctx, t, dur):
    """Pai no notebook, filho esperando na porta com um desenho."""
    fundo(ctx)
    ctx.set_source_rgb(0.085, 0.085, 0.08); ctx.rectangle(0, 1240, W, H); ctx.fill()
    ctx.set_source_rgb(0.07, 0.07, 0.065); ctx.rectangle(760, 560, 250, 690); ctx.fill()
    g = cairo.LinearGradient(760, 0, 1010, 0)
    g.add_color_stop_rgba(0, *CR, 0.2); g.add_color_stop_rgba(1, *CR, 0.04)
    ctx.set_source(g); ctx.rectangle(770, 570, 230, 670); ctx.fill()
    crianca(ctx, 880, 900)
    ctx.save(); ctx.translate(820, 1010); ctx.rotate(-0.15 + math.sin(t * 2.2) * 0.05)
    ctx.set_source_rgb(*CR); ctx.rectangle(-70, -50, 92, 70); ctx.fill()
    ctx.set_source_rgb(*VD); ctx.set_line_width(4); ctx.arc(-38, -20, 13, 0, 2 * math.pi); ctx.stroke()
    ctx.restore()
    ctx.set_source_rgb(0.16, 0.155, 0.14); ctx.rectangle(40, 1050, 620, 34); ctx.fill()
    ctx.rectangle(80, 1084, 26, 200); ctx.fill(); ctx.rectangle(600, 1084, 26, 200); ctx.fill()
    ctx.set_source_rgb(0.2, 0.2, 0.19); ctx.set_line_width(10)
    ctx.move_to(110, 1050); ctx.line_to(150, 860); ctx.line_to(250, 800); ctx.stroke()
    glow(ctx, 262, 820, 520, 0.5 * (0.92 + 0.08 * math.sin(t * 7)))
    ctx.set_source_rgb(*VC); ctx.arc(262, 822, 22, 0, 2 * math.pi); ctx.fill()
    ctx.save(); ctx.translate(330, 1040); ctx.rotate(-0.12)
    ctx.set_source_rgb(*VC); ctx.rectangle(10, -160, 200, 150); ctx.fill(); ctx.restore()
    ctx.set_source_rgb(*SIL); ctx.arc(430, 900, 62, 0, 2 * math.pi); ctx.fill()
    rr(ctx, 325, 965, 215, 260, 70); ctx.fill(); ctx.rectangle(340, 1150, 190, 140); ctx.fill()

def desenho(ctx, t, dur):
    """Vista de cima: papel creme e uma mão desenhando um traço verde."""
    fundo(ctx, (0.11, 0.1, 0.09), (0.06, 0.06, 0.055))
    ctx.save(); ctx.translate(W / 2, 1220); ctx.rotate(-0.06)
    ctx.set_source_rgba(0, 0, 0, 0.4); ctx.rectangle(-330, -400, 680, 860); ctx.fill()
    ctx.set_source_rgb(*CR); ctx.rectangle(-340, -420, 680, 860); ctx.fill()
    # desenho: casa + sol + duas figuras, traçado aos poucos
    pts = []
    def seg(a, b, n=20):
        for k in range(n):
            u = k / n; pts.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u))
    seg((-200, 150), (-200, -40)); seg((-200, -40), (-80, -170)); seg((-80, -170), (40, -40)); seg((40, -40), (40, 150)); seg((40, 150), (-200, 150))
    for k in range(40):
        a = k / 39 * 2 * math.pi; pts.append((170 + 60 * math.cos(a), -250 + 60 * math.sin(a)))
    seg((120, 150), (120, 40)); seg((180, 150), (180, 80))
    m = int(len(pts) * ease(t / (dur * 0.85)))
    ctx.set_source_rgb(*VD); ctx.set_line_width(10); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    if m > 1:
        ctx.move_to(*pts[0])
        for i, p in enumerate(pts[1:m], 1):
            q = pts[i - 1]
            if abs(p[0] - q[0]) + abs(p[1] - q[1]) > 60: ctx.move_to(*p)
            else: ctx.line_to(*p)
        ctx.stroke()
    hx, hy = pts[max(0, m - 1)]
    ctx.restore()
    # mão com lápis
    ca, sa = math.cos(-0.06), math.sin(-0.06)
    px, py = W / 2 + hx * ca - hy * sa, 1220 + hx * sa + hy * ca
    ctx.set_source_rgb(0.45, 0.45, 0.4); ctx.set_line_width(14)
    ctx.move_to(px, py); ctx.line_to(px + 90, py + 150); ctx.stroke()
    ctx.set_source_rgb(*SIL); rr(ctx, px + 60, py + 120, 150, 260, 70); ctx.fill()

def janela(ctx, t, dur):
    """Noite: figura sentada olhando pela janela; estrelas e lua."""
    fundo(ctx, (0.08, 0.08, 0.075), (0.05, 0.05, 0.048))
    x0, y0, w, h = 190, 560, 700, 820
    g = cairo.LinearGradient(0, y0, 0, y0 + h); g.add_color_stop_rgb(0, 0.05, 0.13, 0.08); g.add_color_stop_rgb(1, 0.03, 0.06, 0.04)
    ctx.set_source(g); ctx.rectangle(x0, y0, w, h); ctx.fill()
    rnd = random.Random(3)
    for k in range(60):
        sx, sy = x0 + rnd.random() * w, y0 + rnd.random() * h * 0.7
        a = 0.3 + 0.7 * abs(math.sin(t * (1 + rnd.random() * 3) + k))
        ctx.set_source_rgba(*CR, a); ctx.arc(sx, sy, 2 + rnd.random() * 3, 0, 2 * math.pi); ctx.fill()
    mx = x0 + 520 - 40 * (t / dur)
    glow(ctx, mx, y0 + 200, 260, 0.35, CR)
    ctx.set_source_rgb(*CR); ctx.arc(mx, y0 + 200, 70, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgb(0.04, 0.04, 0.04)
    ctx.rectangle(x0 + w / 2 - 8, y0, 16, h); ctx.fill(); ctx.rectangle(x0, y0 + h * 0.45, w, 16); ctx.fill()
    ctx.set_line_width(30); ctx.rectangle(x0, y0, w, h); ctx.stroke()
    ctx.rectangle(0, y0 + h, W, H); ctx.fill()
    pessoa_costas(ctx, 420, 1250 + 4 * math.sin(t * 1.2), 1.05)
    crianca(ctx, 690, 1330, 0.95)

def caminho(ctx, t, dur):
    """Estrada até o horizonte com uma figura caminhando."""
    fundo(ctx, (0.1, 0.11, 0.1), (0.05, 0.05, 0.048))
    hy = 980
    glow(ctx, W / 2, hy, 700, 0.4)
    ctx.set_source_rgb(0.06, 0.06, 0.055); ctx.rectangle(0, hy, W, H); ctx.fill()
    ctx.set_source_rgb(0.1, 0.1, 0.095)
    ctx.move_to(W / 2 - 8, hy); ctx.line_to(W / 2 + 8, hy); ctx.line_to(W + 200, H); ctx.line_to(-200, H); ctx.close_path(); ctx.fill()
    for k in range(12):
        u = ((k / 12) + t * 0.35) % 1.0
        z = u ** 2.2
        y = hy + (H - hy) * z; hw = 4 + 26 * z; hh = 6 + 90 * z
        ctx.set_source_rgba(*VC, 0.9); ctx.rectangle(W / 2 - hw / 2, y, hw, hh); ctx.fill()
    b = abs(math.sin(t * 6)) * 10
    s = 0.55
    cx, cy = W / 2 + 60, 1330 - b
    ctx.set_source_rgb(*SIL)
    ctx.arc(cx, cy, 70 * s, 0, 2 * math.pi); ctx.fill()
    rr(ctx, cx - 70 * s, cy + 75 * s, 140 * s, 300 * s, 50 * s); ctx.fill()
    ph = math.sin(t * 6) * 0.35
    ctx.set_line_width(36 * s); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    for sg in (1, -1):
        ctx.move_to(cx, cy + 360 * s); ctx.line_to(cx + sg * math.sin(ph) * 120 * s, cy + 600 * s); ctx.stroke()

def lampada(ctx, t, dur):
    """Lâmpada que acende."""
    fundo(ctx, (0.08, 0.08, 0.075), (0.05, 0.05, 0.048))
    on = ease((t - dur * 0.3) / 0.25)
    flick = 1 if on >= 1 else (on * (0.5 + 0.5 * math.sin(t * 60)))
    cx, cy = W / 2, 1180
    glow(ctx, cx, cy, 650, 0.7 * flick)
    ctx.set_source_rgb(0.2, 0.2, 0.19); ctx.set_line_width(6); ctx.move_to(cx, 0); ctx.line_to(cx, cy - 330); ctx.stroke()
    ctx.set_source_rgb(0.22, 0.22, 0.2); rr(ctx, cx - 70, cy - 340, 140, 120, 16); ctx.fill()
    ctx.set_source_rgba(*(VC if flick > 0.5 else (0.25, 0.25, 0.23)), 0.25 + 0.6 * flick)
    ctx.move_to(cx - 70, cy - 220); ctx.curve_to(cx - 80, cy - 150, cx - 210, cy - 100, cx - 210, cy + 20)
    ctx.curve_to(cx - 210, cy + 150, cx - 110, cy + 230, cx, cy + 230)
    ctx.curve_to(cx + 110, cy + 230, cx + 210, cy + 150, cx + 210, cy + 20)
    ctx.curve_to(cx + 210, cy - 100, cx + 80, cy - 150, cx + 70, cy - 220); ctx.close_path(); ctx.fill()
    ctx.set_source_rgb(*(CR if flick > 0.5 else (0.35, 0.35, 0.32))); ctx.set_line_width(7)
    ctx.move_to(cx - 40, cy - 220); ctx.line_to(cx - 40, cy - 20)
    for k in range(5): ctx.line_to(cx - 40 + (k + 1) * 16, cy - 20 + (25 if k % 2 == 0 else 0))
    ctx.line_to(cx + 40, cy - 220); ctx.stroke()

def olho(ctx, t, dur):
    """Um olho que se abre e foca."""
    fundo(ctx, (0.08, 0.08, 0.075), (0.05, 0.05, 0.048))
    o = ease((t - 0.15) / 0.6)
    cx, cy = W / 2, 1150
    ctx.save(); ctx.translate(cx, cy)
    ctx.move_to(-380, 0); ctx.curve_to(-150, -260 * o, 150, -260 * o, 380, 0)
    ctx.curve_to(150, 260 * o, -150, 260 * o, -380, 0); ctx.close_path()
    ctx.set_source_rgb(*CR); ctx.fill_preserve(); ctx.clip()
    dx = 40 * math.sin(t * 1.3) * (1 - o * 0.6)
    glow(ctx, dx, 0, 260, 0.5)
    ctx.set_source_rgb(*VD); ctx.arc(dx, 0, 150, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgb(*SIL); ctx.arc(dx, 0, 60 + 15 * (1 - o), 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgb(*CR); ctx.arc(dx + 45, -45, 22, 0, 2 * math.pi); ctx.fill()
    ctx.restore()
    ctx.set_source_rgba(*CR, 0.5); ctx.set_line_width(8)
    for k in range(7):
        a = math.pi * (1.15 + k * 0.7 / 6)
        r1, r2 = 300 * o + 90, 360 * o + 110
        ctx.move_to(cx + math.cos(a) * r1 * 1.25, cy + math.sin(a) * r1); ctx.line_to(cx + math.cos(a) * r2 * 1.25, cy + math.sin(a) * r2); ctx.stroke()

def juntos(ctx, t, dur):
    """Pai e filho sentados lado a lado, o filho aponta para o céu."""
    fundo(ctx, (0.07, 0.1, 0.08), (0.04, 0.05, 0.045))
    rnd = random.Random(11)
    for k in range(80):
        a = 0.3 + 0.7 * abs(math.sin(t * (0.8 + rnd.random() * 2) + k))
        ctx.set_source_rgba(*CR, a); ctx.arc(rnd.random() * W, 300 + rnd.random() * 800, 2 + rnd.random() * 2.5, 0, 2 * math.pi); ctx.fill()
    glow(ctx, W / 2, 1500, 800, 0.25)
    ctx.set_source_rgb(0.05, 0.06, 0.055)
    ctx.move_to(0, 1450); ctx.curve_to(300, 1380, 700, 1400, W, 1470); ctx.line_to(W, H); ctx.line_to(0, H); ctx.close_path(); ctx.fill()
    pessoa_costas(ctx, 400, 1150)
    crianca(ctx, 660, 1250)
    up = ease((t - 0.4) / 0.5)
    ctx.set_source_rgb(*SIL); ctx.set_line_width(26); ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.move_to(690, 1330); ctx.line_to(690 + 60 * up + 30, 1330 - 170 * up - 20); ctx.stroke()

LIB = {"tela": tela, "porta": porta, "desenho": desenho, "janela": janela, "caminho": caminho,
       "lampada": lampada, "olho": olho, "juntos": juntos}

# ---------- ilustrações novas (episódio 2 em diante) ----------
def papel_amassado(ctx, t, dur):
    """Vista de cima: um papel com a casa torta é amassado e vira bolinha; uma folha nova espera ao lado."""
    fundo(ctx, (0.11, 0.1, 0.09), (0.06, 0.06, 0.055))
    # folha nova à direita, esperando
    ctx.save(); ctx.translate(790, 1350); ctx.rotate(0.08)
    ctx.set_source_rgba(0, 0, 0, 0.4); ctx.rectangle(-190, -250, 400, 520, ); ctx.fill()
    ctx.set_source_rgb(*CR); ctx.rectangle(-200, -260, 400, 520); ctx.fill(); ctx.restore()
    u = ease((t - 0.3) / (dur * 0.6))          # 0 = papel aberto, 1 = bolinha
    cx, cy = 400 + 120 * u, 1200 + 80 * u
    w = 640 * (1 - u) + 230 * u; h = 800 * (1 - u) + 230 * u
    ctx.save(); ctx.translate(cx, cy); ctx.rotate(-0.1 + 0.9 * u)
    ctx.set_source_rgba(0, 0, 0, 0.4); rr(ctx, -w / 2 + 10, -h / 2 + 14, w, h, 20 + 100 * u); ctx.fill()
    ctx.set_source_rgb(*CR); rr(ctx, -w / 2, -h / 2, w, h, 20 + 100 * u); ctx.fill()
    if u < 0.55:   # casa torta em verde
        a = 1 - u / 0.55
        ctx.set_source_rgba(*VD, a); ctx.set_line_width(10); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.move_to(-150, 120); ctx.line_to(-170, -40); ctx.line_to(-30, -170); ctx.line_to(110, -20); ctx.line_to(80, 130); ctx.close_path(); ctx.stroke()
    else:          # dobras da bolinha
        rnd = random.Random(5); ctx.set_source_rgba(0.55, 0.53, 0.45, 0.7); ctx.set_line_width(4)
        for k in range(9):
            ctx.move_to(rnd.uniform(-100, 100), rnd.uniform(-100, 100)); ctx.line_to(rnd.uniform(-100, 100), rnd.uniform(-100, 100)); ctx.stroke()
    ctx.restore()
    # mão que amassa, sai de cena
    mx = 330 + 120 * u; my = 1500 - 160 * u + 400 * ease((t - dur * 0.7) / 0.6)
    ctx.set_source_rgb(*SIL); rr(ctx, mx - 90, my, 180, 420, 80); ctx.fill()

def porta_luz(ctx, t, dur):
    """Corredor escuro, porta entreaberta com luz quente; o pai parado na soleira, a luz o chama."""
    fundo(ctx, (0.09, 0.09, 0.085), (0.04, 0.04, 0.038))
    # luz que escorre da porta
    g = cairo.LinearGradient(W / 2, 700, W / 2, 1700); g.add_color_stop_rgba(0, 0.30, 0.76, 0.43, 0.55); g.add_color_stop_rgba(1, 0.075, 0.55, 0.21, 0.0)
    pulse = 0.85 + 0.15 * math.sin(t * 2)
    ctx.set_source_rgba(0.94, 0.93, 0.84, 0.95 * pulse); ctx.rectangle(380, 520, 320, 980); ctx.fill()   # vão da porta
    ctx.set_source(g); ctx.move_to(380, 1500); ctx.line_to(700, 1500); ctx.line_to(1000, H); ctx.line_to(80, H); ctx.close_path(); ctx.fill()
    ctx.set_source_rgb(0.06, 0.06, 0.055); ctx.rectangle(300, 500, 80, 1000); ctx.fill(); ctx.rectangle(700, 500, 80, 1000); ctx.fill()  # batentes
    ctx.rectangle(300, 440, 480, 80); ctx.fill()
    # pai na soleira, de costas, cabeça virando
    s = 0.62
    cx, cy = 540 + 6 * math.sin(t * 1.2), 760
    pessoa_costas(ctx, cx, cy, s)
    # criança pequena sentada mais à frente, com a folha amassada
    crianca(ctx, 540, 1480, 0.9)
    ctx.set_source_rgb(*CR); ctx.arc(600, 1610, 26, 0, 2 * math.pi); ctx.fill()

def maos(ctx, t, dur):
    """Vista de cima: mão grande e mão pequena desenhando juntas na mesma folha nova."""
    fundo(ctx, (0.11, 0.1, 0.09), (0.06, 0.06, 0.055))
    ctx.save(); ctx.translate(W / 2, 1240); ctx.rotate(0.03)
    ctx.set_source_rgba(0, 0, 0, 0.4); ctx.rectangle(-340, -440, 690, 900); ctx.fill()
    ctx.set_source_rgb(*CR); ctx.rectangle(-350, -450, 690, 900); ctx.fill()
    ctx.set_source_rgb(*VD); ctx.set_line_width(11); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    pts = []
    for k in range(60):                                   # casa reta, traçada aos poucos
        pass
    seg = [((-180, 150), (-180, -50)), ((-180, -50), (-30, -180)), ((-30, -180), (120, -50)), ((120, -50), (120, 150)), ((120, 150), (-180, 150))]
    total = ease((t - 0.2) / (dur * 0.8)) * len(seg)
    last = (-180, 150)
    for i, (a, b) in enumerate(seg):
        f = max(0.0, min(1.0, total - i))
        if f <= 0: break
        last = (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
        ctx.move_to(*a); ctx.line_to(*last); ctx.stroke()
    ctx.restore()
    lx, ly = W / 2 + last[0], 1240 + last[1]
    ctx.set_source_rgb(0.45, 0.45, 0.4); ctx.set_line_width(14); ctx.move_to(lx, ly); ctx.line_to(lx + 90, ly + 150); ctx.stroke()
    ctx.set_source_rgb(*SIL); rr(ctx, lx + 60, ly + 120, 160, 300, 75); ctx.fill()          # mão do pai
    ctx.set_source_rgb(0.45, 0.45, 0.4); ctx.move_to(lx - 150, ly - 30); ctx.line_to(lx - 100, ly + 70); ctx.stroke()
    ctx.set_source_rgb(*SIL); rr(ctx, lx - 200, ly + 50, 100, 220, 48); ctx.fill()          # mão do filho

def tentativas(ctx, t, dur):
    """Uma bolinha tenta acertar o alvo: erra duas vezes, acerta na terceira."""
    fundo(ctx, (0.08, 0.1, 0.09), (0.04, 0.05, 0.045))
    tx, ty = 800, 920
    glow(ctx, tx, ty, 260, 0.3)
    for r, c in ((130, VD), (85, CR), (40, VD)):
        ctx.set_source_rgb(*c); ctx.arc(tx, ty, r, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgb(*SIL); rr(ctx, 120, 1300, 260, 560, 100); ctx.fill()
    ctx.arc(250, 1250, 70, 0, 2 * math.pi); ctx.fill()
    alvos = [(560, 1060), (700, 1130), (tx, ty)]
    seg = dur / 3.4
    for i, (ex, ey) in enumerate(alvos):
        t0 = 0.25 + i * seg; f = (t - t0) / (seg * 0.85)
        if 0 <= f <= 1.6:
            f1 = min(f, 1.0); x = 330 + (ex - 330) * f1; y = 1180 + (ey - 1180) * f1 - 260 * math.sin(math.pi * f1)
            if f > 1.0 and i < 2: y += 300 * (f - 1.0) ** 2; x += 60 * (f - 1.0)
            ctx.set_source_rgba(*CR, 1.0 if f <= 1.0 or i == 2 else max(0, 1 - (f - 1.0) * 1.7))
            ctx.arc(x, y, 30, 0, 2 * math.pi); ctx.fill()
    if t > 0.25 + 2 * seg + seg * 0.85:
        glow(ctx, tx, ty, 420 * ease((t - (0.25 + 2 * seg + seg * 0.85)) / 0.5), 0.5)

def degraus(ctx, t, dur):
    """Escada de degraus subindo para uma luz verde; figura pequena sobe devagar."""
    fundo(ctx, (0.09, 0.1, 0.09), (0.04, 0.045, 0.04))
    glow(ctx, 880, 520, 620, 0.5)
    n = 7
    for k in range(n):
        x = 60 + k * 140; y = 1700 - k * 150
        ctx.set_source_rgb(0.12 + 0.01 * k, 0.12 + 0.01 * k, 0.11 + 0.01 * k); ctx.rectangle(x, y, 1100, 400); ctx.fill()
        ctx.set_source_rgba(*VC, 0.35); ctx.rectangle(x, y, 140, 6); ctx.fill()
    u = ease(t / (dur * 0.9)) * (n - 1.6)
    k = int(u); f = u - k
    px = 60 + k * 140 + 140 * f + 40; py = 1700 - k * 150 - 150 * f - 6
    ctx.set_source_rgb(*SIL); ctx.arc(px, py - 190, 34, 0, 2 * math.pi); ctx.fill()
    rr(ctx, px - 36, py - 150, 72, 150, 30); ctx.fill()

def amanhecer(ctx, t, dur):
    """Amanhecer: o sol nasce atrás dos morros; pai e filho pequenos, de costas, olhando."""
    u = ease(t / (dur * 0.95))
    top = (0.10 + 0.22 * u, 0.13 + 0.30 * u, 0.12 + 0.22 * u); bot = (0.07 + 0.55 * u, 0.09 + 0.50 * u, 0.07 + 0.25 * u)
    fundo(ctx, top, bot)
    sy = 1250 - 330 * u
    glow(ctx, W / 2, sy, 900, 0.35 + 0.35 * u, CR)
    ctx.set_source_rgb(*CR); ctx.arc(W / 2, sy, 120, 0, 2 * math.pi); ctx.fill()
    ctx.set_source_rgb(0.06, 0.09, 0.07)
    ctx.move_to(0, 1300); ctx.curve_to(260, 1180, 520, 1290, 760, 1210); ctx.curve_to(900, 1170, 1000, 1230, W, 1220); ctx.line_to(W, H); ctx.line_to(0, H); ctx.close_path(); ctx.fill()
    ctx.set_source_rgb(*SIL)
    pessoa_costas(ctx, 470, 1380, 0.5); crianca(ctx, 640, 1440, 0.62)

LIB.update({"papel_amassado": papel_amassado, "porta_luz": porta_luz, "maos": maos,
            "tentativas": tentativas, "degraus": degraus, "amanhecer": amanhecer})
