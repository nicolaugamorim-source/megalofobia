"""Buggy de praia v4 (estilo Cobblemon/Blockbench):
- cores sólidas com sombreamento só nas arestas (sem ruído);
- box-UV por peça: 1 unidade (1/16 bloco) = 1 píxel, sem texels esticados;
- pneus = 8 lâminas a 22,5° (hexadecágono regular) + jante em plano com textura circular transparente;
- para-brisas, grelha, matrícula e espelhos em planos de espessura 0 com transparência."""
import json, math, os
import numpy as np
from PIL import Image

OUT = '/home/claude/mod/src'
NS = 'megalo'


def j(rel, obj):
    p = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(obj, open(p, 'w'), indent=1)


def hx(h, a=255):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (a,)


def mul(c, f):
    return tuple(max(0, min(255, int(round(v * f)))) for v in c[:3]) + (c[3],)


# material: cor base (a carroçaria/riscas são cinzento claro porque levam tinta "dye")
MAT = {
    'corpo': hx('#e6e6e6'), 'risca': hx('#f4f4f4'), 'metal': hx('#2e3340'), 'pneu': hx('#26262b'),
    'banco': hx('#2b2b31'), 'farol': hx('#ecebe4'), 'motor': hx('#454c58'), 'luz': hx('#e8352c'),
}
TINT = {'corpo', 'risca'}
SEM_ARESTAS_LADO = {'pneu'}    # as lâminas do pneu partilham as faces laterais: sem linhas (evita z-fighting visível)


def pinta_face(px, x0, y0, w, h, base, face, mat):
    """Preenche uma face com cor sólida + oclusão nas arestas + realce nos cantos de cima."""
    if face == 'down':
        base = mul(base, 0.72)
    elif face in ('east', 'west'):
        base = mul(base, 0.9)
    escuro, mais_escuro, claro = mul(base, 0.84), mul(base, 0.7), mul(base, 1.12)
    for y in range(h):
        for x in range(w):
            c = base
            if mat in SEM_ARESTAS_LADO and face in ('east', 'west'):
                px[x0 + x, y0 + y] = c
                continue
            if w >= 3 and h >= 3:
                if face == 'up':
                    if x in (0, w - 1) or y in (0, h - 1):
                        c = claro
                else:
                    if y == h - 1:
                        c = mais_escuro
                    elif h >= 5 and y == h - 2:
                        c = escuro
                    elif x in (0, w - 1):
                        c = escuro
                    elif y == 0:
                        c = claro
                    if y == 0 and x in (0, w - 1):
                        c = mul(base, 1.2)
            px[x0 + x, y0 + y] = c


def pot2(n):
    p = 16
    while p < n:
        p *= 2
    return p


MODELOS = {}


def modelo_cubo(mat, w, h, d):
    """Box-UV estilo Blockbench: textura (2d+2w) x (d+h) num quadrado potência de 2."""
    nome = f'buggy_{mat}_{w}x{h}x{d}'
    if nome in MODELOS:
        return nome
    P = pot2(max(2 * (d + w), d + h))
    im = Image.new('RGBA', (P, P), (0, 0, 0, 0))
    px = im.load()
    base = MAT[mat]
    rect = {'up': (d, 0, w, d), 'down': (d + w, 0, w, d), 'east': (0, d, d, h), 'north': (d, d, w, h),
            'west': (d + w, d, d, h), 'south': (2 * d + w, d, w, h)}
    for f, (x0, y0, ww, hh) in rect.items():
        pinta_face(px, x0, y0, ww, hh, base, f, mat)
    im.save(os.path.join(OUT, f'assets/{NS}/textures/block/{nome}.png'))
    k = 16.0 / P
    faces = {}
    for f, (x0, y0, ww, hh) in rect.items():
        fc = {"uv": [x0 * k, y0 * k, (x0 + ww) * k, (y0 + hh) * k], "texture": "#t"}
        if mat in TINT:
            fc["tintindex"] = 0
        faces[f] = fc
    j(f'assets/{NS}/models/block/{nome}.json', {"textures": {"t": f"{NS}:block/{nome}", "particle": f"{NS}:block/{nome}"},
        "elements": [{"from": [0, 0, 0], "to": [16, 16, 16], "faces": faces}]})
    it = {"type": "minecraft:model", "model": f"{NS}:block/{nome}"}
    if mat in TINT:
        it["tints"] = [{"type": "minecraft:dye", "default": -1}]
    j(f'assets/{NS}/items/{nome}.json', {"model": it})
    MODELOS[nome] = True
    return nome


def modelo_plano(nome, im, eixo='z'):
    """Plano de espessura 0 (duas faces) com a textura dada; eixo = normal do plano."""
    im.save(os.path.join(OUT, f'assets/{NS}/textures/block/{nome}.png'))
    full = {"uv": [0, 0, 16, 16], "texture": "#t"}
    if eixo == 'z':
        el = {"from": [0, 0, 8], "to": [16, 16, 8], "faces": {"north": dict(full), "south": dict(full)}}
    else:
        el = {"from": [8, 0, 0], "to": [8, 16, 16], "faces": {"east": dict(full), "west": dict(full)}}
    j(f'assets/{NS}/models/block/{nome}.json', {"textures": {"t": f"{NS}:block/{nome}", "particle": f"{NS}:block/{nome}"},
        "elements": [el]})
    j(f'assets/{NS}/items/{nome}.json', {"model": {"type": "minecraft:model", "model": f"{NS}:block/{nome}"}})
    return nome


# ---------- texturas dos planos
def img(n, fn):
    im = Image.new('RGBA', (n, n), (0, 0, 0, 0))
    p = im.load()
    for y in range(n):
        for x in range(n):
            c = fn(x, y)
            if c:
                p[x, y] = c
    return im


def jante(x, y):  # 32x32: flanco do pneu + jante cinzenta com 6 raios + cubo
    d = math.hypot(x - 15.5, y - 15.5)
    ang = math.degrees(math.atan2(y - 15.5, x - 15.5)) % 60
    if d > 15.6:
        return None
    if d > 13.2:
        return hx('#1d1d21')                        # flanco
    if d > 12.2:
        return hx('#121215')                        # sulco
    if d > 10.6:
        return hx('#c9cfd8') if y < 16 else hx('#a7afba')   # aro (luz em cima)
    if d > 4.2:
        return hx('#b4bcc7') if ang < 14 or ang > 46 else hx('#3b414b')   # raios
    if d > 2.6:
        return hx('#dde2e8')
    return hx('#4a515c')


def grelha(x, y):  # 16x16
    if y in (0, 15) or x in (0, 15):
        return hx('#3a404b')
    return hx('#0f1115') if y % 3 else hx('#2a2f38')


def matricula(x, y):
    if y in (0, 15) or x in (0, 15):
        return hx('#9aa0a8')
    if 5 <= y <= 10 and 2 <= x <= 13 and x % 3 != 1:
        return hx('#3a3f48')
    return hx('#f2f2ee')


def vidro(x, y):
    if y in (0, 15) or x in (0, 15):
        return hx('#232733')
    if (x - y) in range(3, 6) or (x - y) in range(8, 10):
        return hx('#e6f6ff', 150)                   # reflexo
    return hx('#a9dcf2', 95)


def espelho(x, y):
    if y in (0, 15) or x in (0, 15):
        return hx('#2e3340')
    return hx('#d7eef8') if x + y < 12 else hx('#9fc9de')


def luz_frente(x, y):  # face frontal dos faróis
    d = math.hypot(x - 7.5, y - 7.5)
    if d > 7.5:
        return None
    return hx('#fffdf2') if d < 4.5 else hx('#e9e5d2')


PL_JANTE = modelo_plano('buggy_jante_plano', img(32, jante), 'x')
PL_GRELHA = modelo_plano('buggy_grelha_plano', img(16, grelha))
PL_MATRICULA = modelo_plano('buggy_matricula_plano', img(16, matricula))
PL_VIDRO = modelo_plano('buggy_vidro_plano', img(16, vidro))
PL_ESPELHO = modelo_plano('buggy_espelho_plano', img(16, espelho))
PL_LUZ = modelo_plano('buggy_luz_plano', img(16, luz_frente))

# ---------------------------------------------------------------- geometria
P = []   # (modelo, centro, tamanho, ângulo_x, mat)


def rotx(v, ang):
    a = math.radians(ang)
    y, z = v[1], v[2]
    return np.array([v[0], y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a)])


def add(mat, c, s, ax=0.0):
    """Cubo: tamanho arredondado à grelha de píxeis (1/16), modelo com box-UV dessas dimensões."""
    q = [max(1, int(round(v * 16))) for v in s]
    P.append((modelo_cubo(mat, *q), np.array(c, float), np.array(q, float) / 16, ax, mat))


def plano(modelo, c, s, ax=0.0, mat='plano'):
    P.append((modelo, np.array(c, float), np.array(s, float), ax, mat))


C, R_ = 'corpo', 'risca'
add(C, (0, 0.64, -0.05), (1.72, 0.52, 2.7))                        # banheira
add('metal', (0, 0.38, 0), (1.5, 0.12, 2.5))                       # chassis
capo_c, capo_a = np.array([0, 1.0, 0.92]), 11
add(C, capo_c, (1.56, 0.19, 1.06), capo_a)                         # capô inclinado
for xs in (-0.25, 0.25):
    add(R_, capo_c + rotx(np.array([xs, 0.1, 0]), capo_a), (0.25, 0.0625, 1.06), capo_a)
add('metal', capo_c + rotx(np.array([0, 0.1, 0]), capo_a), (0.0625, 0.0625, 1.06), capo_a)
nariz_c, nariz_a = np.array([0, 0.74, 1.47]), 28
add(C, nariz_c, (1.44, 0.5, 0.38), nariz_a)                        # nariz inclinado
for xs in (-0.25, 0.25):
    add(R_, nariz_c + rotx(np.array([xs, 0.0, 0.19]), nariz_a), (0.25, 0.5, 0.0625), nariz_a)
plano(PL_GRELHA, nariz_c + rotx(np.array([0, -0.06, 0.228]), nariz_a), (0.75, 0.25, 1), nariz_a)
add('metal', (0, 0.42, 1.6), (1.31, 0.19, 0.125), 10)              # para-choques da frente
plano(PL_MATRICULA, (0, 0.44, 1.672), (0.5, 0.19, 1), 10)
for sx in (-1, 1):
    add(C, (sx * 1.0, 1.0, 1.02), (0.56, 0.125, 1.12), 9)              # guarda-lamas frente
    add(C, (sx * 1.03, 1.06, -0.98), (0.62, 0.155, 1.19), -6)          # guarda-lamas trás
    add(C, (sx * 1.08, 1.2, -1.5), (0.56, 0.0625, 0.56), -22)           # asa traseira
    add(C, (sx * 1.08, 0.98, 1.5), (0.5, 0.0625, 0.44), 24)             # asa da frente
    fc = np.array([sx * 0.56, 1.18, 1.28])
    add('farol', fc, (0.25, 0.25, 0.25), capo_a)
    plano(PL_LUZ, fc + rotx(np.array([0, 0, 0.127]), capo_a), (0.2, 0.2, 1), capo_a)
    add('luz', (sx * 0.6, 0.86, -1.41), (0.25, 0.125, 0.0625))
    add('banco', (sx * 0.33, 0.98, -0.32), (0.5, 0.125, 0.56))
    add('banco', (sx * 0.33, 1.34, -0.66), (0.5, 0.62, 0.125), -12)
    add('metal', (sx * 0.86, 0.5, 0), (0.0625, 0.25, 2.38))           # embaladeira
    # espelhos: braço + plano
    add('metal', (sx * 0.84, 1.5, 0.34), (0.12, 0.0625, 0.0625))
    add('metal', (sx * 0.95, 1.5, 0.34), (0.06, 0.2, 0.0625))
    plano(PL_ESPELHO, (sx * 0.95, 1.5, 0.30), (0.17, 0.14, 1))
add('metal', (0, 1.19, 0.44), (1.44, 0.19, 0.155), 15)            # tablier
add('metal', (-0.33, 1.26, 0.28), (0.0625, 0.0625, 0.44), -40)     # coluna de direção
add('banco', (-0.33, 1.4, 0.12), (0.375, 0.375, 0.0625), -40)      # volante
add('motor', (0, 1.02, -1.12), (1.44, 0.31, 0.5))                  # motor
add('metal', (0, 0.48, -1.42), (1.56, 0.155, 0.125))               # para-choques traseiro
# para-brisas (plano transparente entre os pilares da frente)
plano(PL_VIDRO, (0, 1.5, 0.34), (1.36, 0.56, 1), -12)
# gaiola
T = 0.125
for sx in (-1, 1):
    x = sx * 0.74
    add('metal', (x, 1.55, -0.82), (T, 1.31, T))
    add('metal', (x, 1.58, 0.31), (T, 1.06, T), -12)
    add('metal', (x, 2.15, -0.31), (T, T, 1.06), 5)
    add('metal', (x, 1.65, -1.11), (T, 1.25, T), 28)
    add('metal', (x, 1.36, -1.2), (T, T, 0.81))
    add('metal', (x, 1.22, -1.55), (T, 0.31, T))
add('metal', (0, 2.2, -0.82), (1.6, T, T))
add('metal', (0, 2.1, 0.2), (1.6, T, T))
add('metal', (0, 1.16, -0.82), (1.6, T, T))
add('metal', (0, 2.17, -0.31), (1.38, 0.0625, 0.94), 5)           # teto
add('metal', (0, 1.36, -1.2), (1.5, 0.0625, 0.75))                 # porta-bagagens
for k in range(5):                                                  # barra de 5 faróis
    fc = np.array([-0.56 + k * 0.28, 2.29, 0.2])
    add('farol', fc, (0.19, 0.19, 0.19))
    plano(PL_LUZ, fc + np.array([0, 0, 0.097]), (0.16, 0.16, 1))
# pneu suplente deitado no tejadilho (8 lâminas à volta do eixo y não dá com rotação em x → 2 cubos baixos)
add('pneu', (0, 2.27, -0.45), (0.62, 0.19, 0.62))
add('metal', (0, 2.37, -0.45), (0.31, 0.0625, 0.31))


# rodas: 8 lâminas rodadas 22,5° → hexadecágono regular; jante em plano dos dois lados
def roda(x, z, rad, larg):
    D = 2 * rad
    lado = D * math.tan(math.pi / 16)
    for k in range(8):
        P.append((modelo_cubo('pneu', int(round(larg * 16)), max(2, int(round(lado * 16))), int(round(D * 16))),
                  np.array([x, rad, z]), np.array([larg, lado, D]), k * 22.5, 'pneu'))
    for lado_x in (-1, 1):
        plano(PL_JANTE, (x + lado_x * (larg / 2 + 0.004), rad, z), (1, D * 0.94, D * 0.94))


for x, z, rad in ((-1.03, 1.05, 0.47), (1.03, 1.05, 0.47), (-1.06, -1.0, 0.53), (1.06, -1.0, 0.53)):
    roda(x, z, rad, 0.44)


def quat_x(ang):
    a = math.radians(ang) / 2
    return (math.sin(a), 0.0, 0.0, math.cos(a))


linhas = ['# Buggy de praia v4: monta o modelo no veículo que executa esta função. Macro: rgb (carroçaria), rgb_risca']
for modelo, c, s, ax, mat in P:
    q = quat_x(ax)
    tint = ''
    if mat == C:
        tint = ',"minecraft:dyed_color":$(rgb)'
    elif mat == R_:
        tint = ',"minecraft:dyed_color":$(rgb_risca)'
    luz = ',brightness:{sky:15,block:15}' if mat in ('farol', 'luz') or modelo == PL_LUZ else ''
    l = ('summon minecraft:item_display ~ ~ ~ {Tags:["mg_veic_p","mg_peca_nova"],item_display:"none",teleport_duration:2,'
         'item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"%s:%s"%s}},'
         'transformation:{translation:[%.4ff,%.4ff,%.4ff],left_rotation:[%.5ff,0f,0f,%.5ff],scale:[%.4ff,%.4ff,%.4ff],right_rotation:[0f,0f,0f,1f]}%s}'
         % (NS, modelo, tint, c[0], c[1], c[2], q[0], q[3], s[0], s[1], s[2], luz))
    linhas.append(('$' + l) if '$(' in l else l)
linhas += ['tag @s add mg_alvo',
           'execute as @e[type=item_display,tag=mg_peca_nova,distance=..4] run ride @s mount @e[tag=mg_alvo,limit=1]',
           'tag @e[tag=mg_peca_nova] remove mg_peca_nova',
           'tag @s remove mg_alvo']
p = os.path.join(OUT, f'data/{NS}/function/veiculo/pecas_carro.mcfunction')
os.makedirs(os.path.dirname(p), exist_ok=True)
open(p, 'w').write('\n'.join(linhas) + '\n')
# remove texturas/modelos antigos do buggy v3
for nome in ('buggy_corpo', 'buggy_risca', 'buggy_pneu', 'buggy_jante', 'buggy_metal', 'buggy_banco', 'buggy_farol',
             'buggy_grelha', 'buggy_motor', 'buggy_luz_traseira'):
    for rel in (f'assets/{NS}/textures/block/{nome}.png', f'assets/{NS}/models/block/{nome}.json', f'assets/{NS}/items/{nome}.json'):
        if os.path.exists(os.path.join(OUT, rel)):
            os.remove(os.path.join(OUT, rel))
print('buggy v4: peças', len(P), 'modelos de cubo', len(MODELOS))
