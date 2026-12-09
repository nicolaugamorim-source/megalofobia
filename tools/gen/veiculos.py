"""Veículos: Carro todo-o-terreno e Mini-submarino (feitos com entidades de exibição)."""
import json, os
from PIL import Image

OUT = '/home/claude/mod/src'
NS = 'megalo'


def w(rel, txt):
    p = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8').write(txt.strip('\n') + '\n')


def j(rel, obj):
    p = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(obj, open(p, 'w', encoding='utf-8'), indent=2, ensure_ascii=False)


def fn(path, txt):
    w(f'data/{NS}/function/{path}.mcfunction', txt)


SEAT = 0.0   # as peças são relativas ao chão do veículo (posição da entidade)


def peca(bloco, sx, sy, sz, x, y, z):
    """caixa com canto mínimo em (x,y,z) relativo ao chão do veículo (frente = +z)"""
    return (bloco, (sx, sy, sz), (x, y - SEAT, z))


def caixa(bloco, x0, x1, y0, y1, z0, z1):
    return peca(bloco, x1 - x0, y1 - y0, z1 - z0, x0, y0, z0)


AZ, BR, ES, PR = '$(cor)_concrete', '$(risca)_concrete', 'gray_concrete', 'black_concrete'
# ---------------- Buggy de praia (réplica da referência)
CARRO = [
    caixa(ES, -0.75, 0.75, 0.30, 0.42, -1.30, 1.30),                 # chassis
    caixa(AZ, -0.85, 0.85, 0.40, 0.88, -1.35, 1.35),                 # banheira
    caixa(AZ, -0.80, 0.80, 0.88, 1.06, 0.50, 1.40),                  # capô
    caixa(AZ, -0.70, 0.70, 0.45, 0.98, 1.35, 1.62),                  # nariz
    caixa(BR, -0.32, -0.15, 1.06, 1.08, 0.50, 1.40), caixa(BR, 0.15, 0.32, 1.06, 1.08, 0.50, 1.40),   # riscas no capô
    caixa(BR, -0.32, -0.15, 0.45, 0.98, 1.62, 1.64), caixa(BR, 0.15, 0.32, 0.45, 0.98, 1.62, 1.64),   # riscas no nariz
    caixa(BR, -0.48, 0.48, 0.30, 0.46, 1.58, 1.68),                  # grelha branca em baixo
    caixa(AZ, -1.30, -0.78, 0.95, 1.14, 0.55, 1.55), caixa(AZ, 0.78, 1.30, 0.95, 1.14, 0.55, 1.55),   # guarda-lamas frente
    caixa(AZ, -1.32, -0.78, 1.00, 1.20, -1.55, -0.50), caixa(AZ, 0.78, 1.32, 1.00, 1.20, -1.55, -0.50),  # guarda-lamas trás
    caixa(BR, -0.70, -0.42, 1.06, 1.34, 1.14, 1.42), caixa(BR, 0.42, 0.70, 1.06, 1.34, 1.14, 1.42),    # faróis
    caixa('sea_lantern', -0.66, -0.46, 1.10, 1.30, 1.42, 1.44), caixa('sea_lantern', 0.46, 0.66, 1.10, 1.30, 1.42, 1.44),
    caixa(ES, -0.80, 0.80, 0.88, 1.12, -1.40, -0.78),                # motor traseiro
    caixa('red_concrete', -0.75, -0.55, 0.70, 0.84, -1.38, -1.36), caixa('red_concrete', 0.55, 0.75, 0.70, 0.84, -1.38, -1.36),
    caixa(ES, -0.75, 0.75, 1.06, 1.26, 0.40, 0.52),                  # tablier
    caixa(PR, -0.42, -0.36, 1.10, 1.48, 0.30, 0.36), caixa(PR, -0.62, -0.16, 1.46, 1.50, 0.12, 0.56),   # volante
    caixa(PR, -0.62, -0.08, 0.88, 1.02, -0.62, -0.06), caixa(PR, 0.08, 0.62, 0.88, 1.02, -0.62, -0.06),   # bancos
    caixa(PR, -0.62, -0.08, 1.02, 1.62, -0.74, -0.60), caixa(PR, 0.08, 0.62, 1.02, 1.62, -0.74, -0.60),
]
T = 0.12   # espessura das barras da gaiola
for x in (-0.80, 0.68):
    CARRO += [caixa(PR, x, x + T, 0.88, 2.17, -0.86, -0.86 + T),        # arco traseiro
              caixa(PR, x, x + T, 1.06, 2.05, 0.38, 0.38 + T),          # pilares da frente
              caixa(PR, x, x + T, 2.05, 2.17, -0.86, 0.50),             # barras do tejadilho
              caixa(PR, x, x + T, 1.10, 1.22, -1.40, -0.80)]            # escoras traseiras
CARRO += [caixa(PR, -0.80, 0.80, 2.05, 2.17, -0.86, -0.74), caixa(PR, -0.80, 0.80, 2.05, 2.17, 0.38, 0.50),
          caixa(ES, -0.70, 0.70, 2.08, 2.12, -0.74, 0.38)]             # teto escuro
for k in range(4):                                                      # barra de 4 faróis no topo
    x0 = -0.58 + k * 0.32
    CARRO += [caixa(BR, x0, x0 + 0.24, 2.17, 2.41, 0.28, 0.52), caixa('sea_lantern', x0 + 0.03, x0 + 0.21, 2.20, 2.38, 0.52, 0.54)]
for x0, z0, r in ((-1.30, 1.05, 0.48), (0.80, 1.05, 0.48), (-1.32, -1.00, 0.52), (0.80, -1.00, 0.52)):
    CARRO += [caixa(PR, x0, x0 + 0.52, 0.0, 2 * r, z0 - r, z0 + r),                                # pneu
              caixa('light_gray_concrete', x0 - 0.01, x0 + 0.53, r - 0.17, r + 0.17, z0 - 0.17, z0 + 0.17),   # jante
              caixa(ES, x0 - 0.02, x0 + 0.54, r - 0.06, r + 0.06, z0 - 0.06, z0 + 0.06)]

# ---------------- Submarino (formato da referência: cabine com vidro, dois flutuadores com tomadas, chaminé)
SUB = [
    peca(AZ, 0.95, 0.95, 3.4, -1.75, 0.0, -1.9), peca(AZ, 0.95, 0.95, 3.4, 0.8, 0.0, -1.9),       # flutuadores
    peca(BR, 0.18, 0.02, 3.4, -1.36, 0.951, -1.9), peca(BR, 0.18, 0.02, 3.4, 1.19, 0.951, -1.9),
    peca(PR, 0.65, 0.65, 0.08, -1.6, 0.15, 1.5), peca(PR, 0.65, 0.65, 0.08, 0.95, 0.15, 1.5),     # tomadas de água
    peca(ES, 0.4, 0.4, 0.06, -1.47, 0.28, 1.56), peca(ES, 0.4, 0.4, 0.06, 1.08, 0.28, 1.56),
    peca(AZ, 1.7, 0.5, 3.2, -0.85, 0.3, -2.0),                    # base da cabine
    peca(AZ, 1.7, 1.55, 1.9, -0.85, 0.8, -2.0),                   # corpo traseiro
    peca(BR, 0.2, 0.02, 1.9, -0.3, 2.351, -2.0), peca(BR, 0.2, 0.02, 1.9, 0.1, 2.351, -2.0),
    peca('glass', 1.6, 1.3, 1.25, -0.8, 0.8, -0.15),              # cúpula de vidro
    peca(ES, 0.08, 1.3, 0.08, -0.82, 0.8, 1.05), peca(ES, 0.08, 1.3, 0.08, 0.74, 0.8, 1.05),
    peca(ES, 1.7, 0.08, 0.08, -0.85, 2.08, 1.05), peca(ES, 1.7, 0.08, 1.3, -0.85, 2.08, -0.2),
    peca(ES, 1.3, 1.2, 0.55, -0.65, 0.65, -2.55),                 # motor traseiro
    peca(PR, 0.12, 1.4, 0.12, -0.06, 0.55, -2.7), peca(PR, 1.4, 0.12, 0.12, -0.7, 1.19, -2.7),   # hélice
    peca(ES, 0.45, 0.9, 0.45, -0.22, 2.35, -1.3), peca(PR, 0.55, 0.3, 0.55, -0.27, 3.2, -1.35),  # chaminé/periscópio
    peca('sea_lantern', 0.5, 0.3, 0.06, -0.25, 0.45, 1.1),        # farol
    peca('lime_concrete', 0.3, 0.05, 0.3, -0.15, 0.81, 0.4),      # painel
]
SUB = [(b, s_, (x, y + 0.62, z)) for b, s_, (x, y, z) in SUB]   # o submarino foi desenhado com o assento a 0.62

CORES = {'white': 0xF9FFFE, 'light_gray': 0x9D9D97, 'gray': 0x474F52, 'black': 0x1D1D21, 'brown': 0x835432,
         'red': 0xB02E26, 'orange': 0xF9801D, 'yellow': 0xFED83D, 'lime': 0x80C71F, 'green': 0x5E7C16,
         'cyan': 0x169C9C, 'light_blue': 0x3AB3DA, 'blue': 0x3C44AA, 'purple': 0x8932B8, 'magenta': 0xC74EBD, 'pink': 0xF38BAA}


def linha_peca(bloco, sz, pos):
    (sx, sy, szz), (x, y, z) = sz, pos
    brilho = ',brightness:{sky:15,block:15}' if bloco == 'sea_lantern' else ''
    return ('summon minecraft:block_display ~ ~ ~ {Tags:["mg_veic_p","mg_peca_nova"],block_state:{Name:"minecraft:%s"},teleport_duration:2,'
            'transformation:{translation:[%.3ff,%.3ff,%.3ff],left_rotation:[0f,0f,0f,1f],scale:[%.3ff,%.3ff,%.3ff],right_rotation:[0f,0f,0f,1f]}%s}'
            % (bloco, x, y, z, sx, sy, szz, brilho))


for tipo, partes in (('submarino', SUB),):
    linhas = ['# Monta o modelo (block_displays) no veículo que executa esta função. Macro: cor, risca']
    for bloco, sz, pos in partes:
        l = linha_peca(bloco, sz, pos)
        linhas.append(('$' + l) if '$(' in l else l)
    linhas += ['tag @s add mg_alvo',
               'execute as @e[type=block_display,tag=mg_peca_nova,distance=..4] run ride @s mount @e[tag=mg_alvo,limit=1]',
               'tag @e[type=block_display,tag=mg_peca_nova] remove mg_peca_nova',
               'tag @s remove mg_alvo']
    fn(f'veiculo/pecas_{tipo}', '\n'.join(linhas))

# ícones 16x16 em duas camadas: detalhes (camada 0) + carroçaria em cinzento tingida pela cor (camada 1)
def icone2(nome, desenho, cores, corpo):
    base = Image.new('RGBA', (16, 16), (0, 0, 0, 0)); tint = Image.new('RGBA', (16, 16), (0, 0, 0, 0))
    pb, pt = base.load(), tint.load()
    for y, row in enumerate(desenho):
        for x, ch in enumerate(row):
            if ch in corpo:
                pt[x, y] = corpo[ch]
            elif ch in cores:
                pb[x, y] = cores[ch]
    for im, suf in ((base, ''), (tint, '_cor')):
        path = os.path.join(OUT, f'assets/{NS}/textures/item/{nome}{suf}.png')
        os.makedirs(os.path.dirname(path), exist_ok=True)
        im.save(path)
    j(f'assets/{NS}/models/item/{nome}.json', {"parent": "minecraft:item/generated", "textures": {
        "layer0": f"{NS}:item/{nome}_cor", "layer1": f"{NS}:item/{nome}"}})
    j(f'assets/{NS}/items/{nome}.json', {"model": {"type": "minecraft:model", "model": f"{NS}:item/{nome}",
        "tints": [{"type": "minecraft:dye", "default": CORES['light_blue']}, {"type": "minecraft:constant", "value": -1}]}})


K = (24, 24, 28, 255); G = (70, 74, 80, 255); W_ = (240, 240, 240, 255); L = (255, 244, 180, 255); V = (190, 230, 250, 255); H = (150, 150, 155, 255)
C1, C2, C3 = (235, 235, 235, 255), (190, 190, 190, 255), (140, 140, 140, 255)    # tons de cinzento para tingir
icone2('carro', [
    "................",
    "....LLLL........",
    "...KKKKKKKK.....",
    "...K......K.....",
    "...K......K.....",
    "...K..KK..K.....",
    ".aaaaaaaaaaaaa..",
    "aawwaaaaaaaaaaaL",
    "aawwaaaaaaaaaaaL",
    "bbwwbbbbbbbbbbb.",
    "cKKKccccccKKKcc.",
    ".KKKK....KKKK...",
    "KKHHKK..KKHHKK..",
    "KKHHKK..KKHHKK..",
    ".KKKK....KKKK...",
    "................"],
    {'K': K, 'L': L, 'w': W_, 'H': H}, {'a': C1, 'b': C2, 'c': C3})
icone2('submarino', [
    "................",
    "........KK......",
    "........GG......",
    "...aaaaaGGaa....",
    "..aaaaaaaaaaVV..",
    "..awwwwwwwwaVVV.",
    "..aaaaaaaaaaVVV.",
    "G.bbbbbbbbbbbbb.",
    "GGbbbbbbbbbbbbb.",
    "G..ccccccccccc..",
    "..cccccc.ccccccK",
    "..cwwwcc.cwwwccK",
    "..cccccc.ccccccK",
    "................",
    "................",
    "................"],
    {'K': K, 'G': G, 'w': W_, 'V': V}, {'a': C1, 'b': C2, 'c': C3})

# ovo de spawn estilo novo: silhueta da criatura sobre forma de ovo, com contorno e sombreado
def ovo_lula():
    im = Image.new('RGBA', (16, 16), (0, 0, 0, 0)); p = im.load()
    forma = ["......####......", "....########....", "...##########...", "..############..", "..############..",
             ".##############.", ".##############.", ".##############.", ".##############.", ".##############.",
             "..############..", "..############..", "...##########...", "....########....", "......####......", "................"]
    for y, row in enumerate(forma):
        for x, ch in enumerate(row):
            if ch == '#':
                borda = any(not (0 <= x + a < 16 and 0 <= y + b < 16 and forma[y + b][x + a] == '#') for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                p[x, y] = (60, 14, 14, 255) if borda else ((214, 74, 54, 255) if y < 8 else (176, 50, 40, 255))
    for x, y in ((5, 3), (6, 3), (4, 4), (9, 2)):   # brilho
        p[x, y] = (246, 140, 110, 255)
    for x, y in ((10, 5), (11, 5), (10, 6), (4, 9), (5, 9), (11, 10)):   # manchas
        p[x, y] = (110, 26, 26, 255)
    for x, y in ((6, 7), (7, 7), (6, 8), (7, 8)):   # olho grande
        p[x, y] = (246, 240, 224, 255)
    p[7, 8] = (20, 8, 8, 255); p[6, 8] = (232, 160, 32, 255)
    for x in (4, 6, 8, 10, 12):                       # tentáculos a sair por baixo
        for y in (12, 13, 14):
            if forma[y][x] == '#' or y == 14:
                p[x, y] = (226, 96, 74, 255) if y < 14 else (176, 50, 40, 255)
    return im


path = os.path.join(OUT, f'assets/{NS}/textures/item/ovo_lula_colossal.png')
ovo_lula().save(path)
print('veiculos ok')
