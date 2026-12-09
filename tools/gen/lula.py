"""Lula Colossal v2 — estilo cúbico (tipo Cobblemon): peças grossas com detalhe na textura.
Nada na horizontal (manto à frente, tentáculos atrás), ~100 blocos de comprimento."""
import json, math, os, random
import numpy as np
from PIL import Image

OUT = '/home/claude/mod/src'
NS = 'megalo'


def save_json(rel, obj):
    p = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(obj, open(p, 'w'), indent=2)


def save_text(rel, txt):
    p = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8').write(txt)


# ------------------------------------------------------------------ texturas 16x16 (paleta viva, manchas redondas)
def hx(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (255,)


BASE, ESC, CLARO, MANCHA, BARRIGA = '#c8402f', '#9a2a22', '#e2604a', '#6e1a1a', '#f0b8a8'


def textura(seed, base=BASE, manchas=6, bordo=True, barriga=False):
    r = random.Random(seed)
    im = Image.new('RGBA', (16, 16), hx(BARRIGA if barriga else base))
    p = im.load()
    if not barriga:
        for x in range(16):        # brilho em cima, sombra em baixo (sombreado cúbico)
            p[x, 0] = hx(CLARO); p[x, 1] = hx(CLARO) if x % 3 else hx(base)
            p[x, 15] = hx(ESC); p[x, 14] = hx(ESC) if x % 2 else hx(base)
        for _ in range(manchas):   # manchas 2x2/3x3 arredondadas
            cx, cy, s = r.randrange(1, 13), r.randrange(3, 12), r.choice([2, 2, 3])
            for a in range(s):
                for b in range(s):
                    if s == 3 and (a, b) in ((0, 0), (2, 0), (0, 2), (2, 2)):
                        continue
                    p[cx + a, cy + b] = hx(MANCHA)
        for _ in range(10):
            p[r.randrange(16), r.randrange(2, 14)] = hx(ESC)
    else:
        for _ in range(8):
            p[r.randrange(16), r.randrange(16)] = hx('#e09a8a')
    if bordo:
        for i in range(16):
            p[0, i] = hx(ESC) if p[0, i] != hx(MANCHA) else p[0, i]
            p[15, i] = hx(ESC) if p[15, i] != hx(MANCHA) else p[15, i]
    return im


def ventosas(seed):
    im = textura(seed, manchas=2, bordo=True)
    p = im.load()
    for y in (3, 8, 13):           # fila de ventosas claras
        for x0 in (3, 10):
            for a, b in ((0, 0), (1, 0), (0, 1), (1, 1)):
                p[x0 + a, y + b - 1] = hx('#f4d2c4')
            p[x0, y - 1] = hx('#ffffff')
    return im


def olho():
    im = Image.new('RGBA', (16, 16), hx('#2a0d0d'))
    p = im.load()
    for x in range(1, 15):
        for y in range(1, 15):
            d = math.hypot(x - 7.5, y - 7.5)
            if d < 7: p[x, y] = hx('#f6f0e0')                    # esclera
            if d < 5.2: p[x, y] = hx('#e8a020')                  # íris âmbar
            if d < 3.6: p[x, y] = hx('#140808')                  # pupila
    for x, y in ((5, 4), (6, 4), (5, 5), (6, 5), (9, 10)):
        p[x, y] = hx('#ffffff')                                  # brilhos
    return im


TEX = {
    'lula_manto': textura(11), 'lula_manto_b': textura(12, manchas=9), 'lula_cabeca': textura(13, manchas=4),
    'lula_barriga': textura(14, barriga=True), 'lula_barbatana': textura(15, base='#b8382a', manchas=3),
    'lula_braco': ventosas(16), 'lula_ponta': textura(17, base='#e2604a', manchas=1), 'lula_olho': olho(),
    'lula_palpebra': textura(18, base='#8a2620', manchas=0),
}
for nome, im in TEX.items():
    path = os.path.join(OUT, f'assets/{NS}/textures/block/{nome}.png')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path)
# modelos: manto e cabeça com barriga clara por baixo
FACES = {'lula_manto': 'lula_manto', 'lula_manto_b': 'lula_manto_b', 'lula_cabeca': 'lula_cabeca'}
for nome in TEX:
    if nome in FACES:
        model = {"parent": "minecraft:block/cube", "textures": {
            "particle": f"{NS}:block/{nome}", "up": f"{NS}:block/{nome}", "down": f"{NS}:block/lula_barriga",
            "north": f"{NS}:block/{nome}", "south": f"{NS}:block/{nome}", "east": f"{NS}:block/{nome}", "west": f"{NS}:block/{nome}"}}
    else:
        model = {"parent": "minecraft:block/cube_all", "textures": {"all": f"{NS}:block/{nome}"}}
    save_json(f'assets/{NS}/models/block/{nome}.json', model)
    save_json(f'assets/{NS}/items/{nome}.json', {"model": {"type": "minecraft:model", "model": f"{NS}:block/{nome}"}})

# ------------------------------------------------------------------ geometria (z = frente, y = cima)
Y0 = 16.0         # a raiz fica 16 blocos abaixo do eixo do corpo
FRAMES = 24
TICKS = 4


def quat_from_R(R):
    t = np.trace(R)
    if t > 0:
        s = math.sqrt(t + 1.0) * 2; w = 0.25 * s
        x = (R[2, 1] - R[1, 2]) / s; y = (R[0, 2] - R[2, 0]) / s; z = (R[1, 0] - R[0, 1]) / s
    elif R[0, 0] > R[1, 1] and R[0, 0] > R[2, 2]:
        s = math.sqrt(1.0 + R[0, 0] - R[1, 1] - R[2, 2]) * 2
        w = (R[2, 1] - R[1, 2]) / s; x = 0.25 * s; y = (R[0, 1] + R[1, 0]) / s; z = (R[0, 2] + R[2, 0]) / s
    elif R[1, 1] > R[2, 2]:
        s = math.sqrt(1.0 + R[1, 1] - R[0, 0] - R[2, 2]) * 2
        w = (R[0, 2] - R[2, 0]) / s; x = (R[0, 1] + R[1, 0]) / s; y = 0.25 * s; z = (R[1, 2] + R[2, 1]) / s
    else:
        s = math.sqrt(1.0 + R[2, 2] - R[0, 0] - R[1, 1]) * 2
        w = (R[1, 0] - R[0, 1]) / s; x = (R[0, 2] + R[2, 0]) / s; y = (R[1, 2] + R[2, 1]) / s; z = 0.25 * s
    q = np.array([x, y, z, w])
    return q / np.linalg.norm(q)


def rot_z(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def basis_from_dir(d, side):
    """eixo z local aponta para d (comprimento ao longo de z)"""
    z = d / np.linalg.norm(d)
    x = side - np.dot(side, z) * z
    x /= np.linalg.norm(x)
    y = np.cross(z, x)
    return np.column_stack([x, y, z])


I3 = np.eye(3)
PARTES = []


def parte(tex, brilho=False):
    PARTES.append((tex, brilho))
    return len(PARTES) - 1


P_MANTO = [parte('lula_manto'), parte('lula_manto_b'), parte('lula_manto'), parte('lula_manto_b')]
P_CAB = parte('lula_cabeca')
P_OLHO = [parte('lula_olho', True), parte('lula_olho', True)]
P_PALP = [parte('lula_palpebra'), parte('lula_palpebra')]
P_FIN = [parte('lula_barbatana') for _ in range(4)]
N_BR, SEG_BR = 8, 4
P_BR = [[parte('lula_braco' if k < SEG_BR - 1 else 'lula_ponta') for k in range(SEG_BR)] for _ in range(N_BR)]
N_TEN, SEG_TEN = 2, 6
P_TEN = [[parte('lula_braco' if k < SEG_TEN - 2 else 'lula_ponta') for k in range(SEG_TEN)] for _ in range(N_TEN)]
P_CLUB = [parte('lula_braco') for _ in range(N_TEN)]


def frame(f):
    s = 2 * math.pi * f / FRAMES
    out = [None] * len(PARTES)

    def put(i, c, R, sc):
        out[i] = (np.array(c, float) + np.array([0, Y0, 0]), R, np.array(sc, float))

    jato = 0.5 + 0.5 * math.sin(s)              # 0 = contraído, 1 = cheio
    pu = 1 + 0.08 * (jato - 0.5)
    ond = 0.6 * math.sin(s * 1.0)               # o corpo ondula ligeiramente para cima/baixo
    put(P_MANTO[0], (0, ond * 0.2, 9), I3, (14 * pu, 12 * pu, 17))
    put(P_MANTO[1], (0, ond * 0.3, 22), I3, (12 * pu, 10 * pu, 10))
    put(P_MANTO[2], (0, ond * 0.4, 30.5), I3, (9 * pu, 7.5 * pu, 7))
    put(P_MANTO[3], (0, ond * 0.5, 36), I3, (5, 4.5, 4))
    put(P_CAB, (0, 0, -4.5), I3, (12, 11, 10))
    for j, sg in enumerate((-1, 1)):
        put(P_OLHO[j], (sg * 6.05, 0.8, -4.0), I3, (0.6, 6.0, 6.0))
        put(P_PALP[j], (sg * 6.2, 4.3, -4.0), I3, (0.9, 1.6, 7.0))
    # barbatanas em losango, batem
    a = 0.30 * math.sin(s * 2)
    for j, sg in enumerate((-1, 1)):
        R = rot_z(sg * a)
        piv = np.array([sg * 4.0, ond * 0.4, 31.0])
        for k, (w, h, d, oz) in enumerate([(17, 2.0, 12, 0), (10, 1.8, 7, 7.0)]):
            put(P_FIN[j * 2 + k], piv + R @ np.array([sg * w / 2, 0, oz]), R, (w, h, d))

    def cadeia(idxs, base, dir0, side, L, t0, t1, curva):
        p = np.array(base, float)
        d = np.array(dir0, float)
        n = len(idxs)
        for k, i in enumerate(idxs):
            ay, ax = curva(k)               # dobra lateral (yaw) e vertical (pitch)
            ca, sa = math.cos(ay), math.sin(ay)
            d2 = np.array([d[0] * ca + d[2] * sa, d[1], -d[0] * sa + d[2] * ca])
            cb, sb = math.cos(ax), math.sin(ax)
            d2 = np.array([d2[0], d2[1] * cb - d2[2] * sb, d2[1] * sb + d2[2] * cb])
            d2 /= np.linalg.norm(d2)
            q = p + d2 * L
            th = t0 + (t1 - t0) * k / max(1, n - 1)
            put(i, (p + q) / 2, basis_from_dir(d2, side), (th, th, L + 0.8))
            p, d = q, d2
        return p, d

    abre = 0.06 + 0.16 * jato              # os braços abrem quando o manto enche
    for b in range(N_BR):
        ang = 2 * math.pi * b / N_BR + math.pi / 8
        rx, ry = math.cos(ang), math.sin(ang)
        base = (rx * 4.2, ry * 3.8, -9.5)
        dir0 = (rx * abre, ry * abre, -1.0)
        cadeia(P_BR[b], base, dir0, np.array([-ry, rx, 0.0]), 7.0, 3.6, 1.8,
               lambda k, b=b: (0.18 * math.sin(s - 0.9 * k + b), 0.18 * math.cos(s - 0.9 * k + b * 1.3)))
    for j, sg in enumerate((-1, 1)):
        base = (sg * 1.6, -1.5, -9.5)
        fim, d = cadeia(P_TEN[j], base, (sg * 0.05, -0.02, -1.0), np.array([1.0, 0, 0]), 7.0, 1.8, 1.2,
                        lambda k, j=j: (0.10 * math.sin(s * 0.5 - 0.7 * k + j * 3), 0.12 * math.sin(s * 0.5 - 0.6 * k + j)))
        put(P_CLUB[j], fim + d * 3.0, basis_from_dir(d, np.array([1.0, 0, 0])), (3.4, 2.2, 6.0))
    return out


def fmt(v):
    return '%.3ff' % v


frames = [frame(f) for f in range(FRAMES)]
quats = [[quat_from_R(fr[i][1]) for i in range(len(PARTES))] for fr in frames]
for f in range(1, FRAMES):
    for i in range(len(PARTES)):
        if np.dot(quats[f][i], quats[f - 1][i]) < 0:
            quats[f][i] = -quats[f][i]


def transf(f, i):
    c, R, sc = frames[f][i]
    q = quats[f][i]
    return ('{translation:[%s],left_rotation:[%s],scale:[%s],right_rotation:[0f,0f,0f,1f]}' %
            (','.join(fmt(v) for v in c), ','.join(fmt(v) for v in q), ','.join(fmt(v) for v in sc)))


linhas = ['# gerado automaticamente: frames da animação da Lula Colossal']
for f in range(FRAMES):
    linhas.append('data modify storage megalo:lula f%d set value [%s]' % (f, ','.join(transf(f, i) for i in range(len(PARTES)))))
save_text(f'data/{NS}/function/lula/anim/carregar.mcfunction', '\n'.join(linhas) + '\n')

pas = []
for i, (tex, br) in enumerate(PARTES):
    extra = ',brightness:{sky:6,block:13}' if br else ''
    pas.append('{id:"minecraft:item_display",Tags:["mg_lula_p","mg_lula_nova"],'
               'item:{id:"minecraft:paper",count:1,components:{"minecraft:item_model":"%s:%s","minecraft:custom_data":{i:%d}}},'
               'item_display:"none",interpolation_duration:%d,teleport_duration:10,view_range:8f,'
               'width:130f,height:40f,transformation:%s%s}' % (NS, tex, i, TICKS, transf(0, i), extra))
cmd = ('summon minecraft:item_display ~ ~ ~ {Tags:["mg_lula","mg_lula_nova"],teleport_duration:10,Passengers:[%s]}' % ','.join(pas))
save_text(f'data/{NS}/function/lula/invocar.mcfunction', '\n'.join([
    '# Invoca a Lula Colossal (a raiz fica 16 blocos abaixo do eixo do corpo)',
    cmd,
    'execute as @e[type=item_display,tag=mg_lula_nova,tag=mg_lula_p] store result score @s mg_idx run data get entity @s item.components."minecraft:custom_data".i',
    'execute as @e[type=item_display,tag=mg_lula_nova,tag=mg_lula] at @s run rotate @s ~ 0',
    'execute as @e[type=item_display,tag=mg_lula_nova,tag=mg_lula] at @s rotated as @s on passengers run rotate @s ~ 0',
    'tag @e[type=item_display,tag=mg_lula_nova] remove mg_lula_nova',
]) + '\n')

zs, ys = [], []
for fr in frames:
    for c, R, sc in fr:
        ext = np.abs(R) @ (sc / 2)
        zs += [c[2] - ext[2], c[2] + ext[2]]; ys += [c[1] - ext[1], c[1] + ext[1]]
print('partes', len(PARTES), 'comprimento', round(max(zs) - min(zs), 1), 'altura', round(max(ys) - min(ys), 1), 'y', round(min(ys), 1), round(max(ys), 1))
json.dump({'frames': FRAMES, 'ticks': TICKS, 'n': len(PARTES)}, open('/home/claude/gen/lula_meta.json', 'w'))

if __name__ == '__main__':
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from mpl_toolkits.mplot3d.art3d import Poly3DCollection
    COR = {'lula_cabeca': '#c8402f', 'lula_manto': '#c8402f', 'lula_manto_b': '#b8382a', 'lula_olho': '#f0e0b0',
           'lula_palpebra': '#8a2620', 'lula_barbatana': '#b8382a', 'lula_braco': '#d24a36', 'lula_ponta': '#e2604a'}
    fig = plt.figure(figsize=(15, 6))
    for n, (f, el, az) in enumerate([(0, 18, -60), (12, 18, -60), (6, 70, -90)]):
        ax = fig.add_subplot(1, 3, n + 1, projection='3d')
        polys, cols = [], []
        cube = np.array([[x, y, z] for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)])
        faces = [[0, 1, 3, 2], [4, 5, 7, 6], [0, 1, 5, 4], [2, 3, 7, 6], [0, 2, 6, 4], [1, 3, 7, 5]]
        for i, (c, R, sc) in enumerate(frames[f]):
            v = (R @ (cube * sc).T).T + c
            for fc in faces:
                polys.append([(v[k][2], v[k][0], v[k][1]) for k in fc]); cols.append(COR[PARTES[i][0]])
        ax.add_collection3d(Poly3DCollection(polys, facecolors=cols, edgecolors='#00000050', linewidths=0.25))
        ax.set_xlim(-65, 40); ax.set_ylim(-25, 25); ax.set_zlim(-5, 30)
        ax.set_box_aspect((105, 50, 35)); ax.view_init(elev=el, azim=az); ax.axis('off')
    plt.savefig('/tmp/lula2.png', dpi=80, bbox_inches='tight')
