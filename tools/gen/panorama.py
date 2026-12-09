"""Panorama do ecrã inicial: mundo Ymir em voxels, iluminação ao estilo de shaders (sol dourado, sombras,
nevoeiro volumétrico, água refletora, bloom). Gera as 6 faces do cubemap do Minecraft."""
import math, sys, time
import numpy as np
import nbtlib
from numba import njit, prange
from PIL import Image, ImageFilter

RES = int(sys.argv[1]) if len(sys.argv) > 1 else 640
OUT = '/home/claude/mod/src/assets/minecraft/textures/gui/title/background'
NX, NY, NZ = 640, 256, 640
SEA = 62
rng = np.random.default_rng(7)

# ---------------------------------------------------------------- materiais
MAT = {
    0: (0, 0, 0), 1: (0.33, 0.62, 0.22), 2: (0.45, 0.32, 0.20), 3: (0.50, 0.50, 0.52), 4: (0.92, 0.95, 1.0),
    5: (0.86, 0.80, 0.58), 6: (0.10, 0.30, 0.45), 7: (0.36, 0.27, 0.15), 8: (0.18, 0.45, 0.14), 9: (0.25, 0.40, 0.20),
    10: (0.70, 0.13, 0.15), 11: (0.06, 0.05, 0.05), 12: (0.85, 0.75, 0.75), 13: (0.88, 0.88, 0.88), 14: (0.55, 0.55, 0.58),
    15: (0.65, 0.85, 0.95), 16: (0.37, 0.60, 0.28), 17: (0.44, 0.45, 0.47), 18: (0.75, 0.73, 0.70), 19: (0.42, 0.25, 0.18),
    20: (0.20, 0.38, 0.30), 21: (0.65, 0.55, 0.35), 22: (0.30, 0.58, 0.20), 23: (0.85, 0.75, 0.20), 24: (0.80, 0.30, 0.40),
}
# 1 relva 2 terra 3 pedra 4 neve 5 areia 6 água 7 tronco 8 folhas selva 9 folhas abeto 10 lula 11 olho
# 12 ponta lula 13 betão branco 14 ferro/cinza 15 vidro 16 musgo 17 andesito 18 calcite 19 tronco mangue
# 20 folhas escuras 21 cobre
PAL = np.array([MAT[i] for i in range(25)], dtype=np.float32)

# ---------------------------------------------------------------- terreno
def ruido2d(n, escala, oitavas, seed):
    r = np.random.default_rng(seed)
    acc = np.zeros((n, n), np.float32)
    amp, tot = 1.0, 0.0
    for o in range(oitavas):
        g = max(2, int(n / escala * 2 ** o) + 2)
        base = r.standard_normal((g, g)).astype(np.float32)
        im = Image.fromarray(base).resize((n, n), Image.BICUBIC)
        acc += amp * np.asarray(im)
        tot += amp
        amp *= 0.5
    return acc / tot


xs, zs = np.meshgrid(np.arange(NX), np.arange(NZ), indexing='ij')
CX, CZ = NX // 2, NZ // 2
dist = np.hypot(xs - CX, zs - CZ)
ang = np.arctan2(zs - CZ, xs - CX)
base = ruido2d(NX, 160, 5, 1)
ridge = 1 - np.abs(ruido2d(NX, 220, 4, 2))
h = 78 + 22 * base
# montanhas ao longe (norte/oeste), mar a leste (face 1)
mont = np.clip((dist - 120) / 110, 0, 1) * (0.55 + 0.45 * np.cos(ang + 2.0)) ** 1.5
h += mont * (85 + 95 * ridge ** 2)
mar = np.clip((xs - CX - 45) / 40, 0, 1) * np.clip(1 - np.abs(zs - CZ) / 380, 0, 1)
h = h * (1 - mar) + (SEA - 34 - 6 * base) * mar
# rio a serpentear pelo vale à frente (face 0 = norte, -z)
rio_x = CX + 25 * np.sin((zs - CZ) / 45.0) + 10
rio = np.exp(-((xs - rio_x) / 9.0) ** 2) * (zs < CZ - 20)
h = h * (1 - 0.9 * rio) + (SEA - 4) * 0.9 * rio
# colina da câmara
colina = np.exp(-(dist / 38.0) ** 2)
h = h * (1 - colina) + 104 * colina
H = np.clip(h, 5, NY - 40).astype(np.int32)

W = np.zeros((NX, NY, NZ), np.uint8)
sn = ruido2d(NX, 30, 3, 5)
for x in range(NX):
    hx = H[x]
    for z in range(NZ):
        t = hx[z]
        W[x, :t - 4, z] = 3
        steep = max(abs(int(H[min(x + 1, NX - 1), z]) - t), abs(int(H[x, min(z + 1, NZ - 1)]) - t))
        if t > 175 + 8 * sn[x, z]:
            W[x, t - 4:t, z] = 3; W[x, t, z] = 4
        elif steep >= 3:
            W[x, t - 4:t + 1, z] = 17 if sn[x, z] > 0 else 3
        elif t <= SEA + 1:
            W[x, t - 4:t + 1, z] = 5
        else:
            W[x, t - 4:t, z] = 2
            W[x, t, z] = 16 if sn[x, z] > 0.55 else 1
        if t < SEA:
            W[x, t + 1:SEA + 1, z] = 6

# ---------------------------------------------------------------- estruturas reais do mod
NOMES = {'jungle_wood': 7, 'jungle_leaves': 8, 'oak_leaves': 8, 'spruce_leaves': 9, 'mangrove_wood': 19, 'spruce_wood': 7,
         'dark_oak_wood': 7, 'azalea_leaves': 8, 'flowering_azalea_leaves': 20, 'dark_oak_leaves': 20, 'vine': 8,
         'moss_carpet': 16, 'cave_vines': 8, 'cave_vines_plant': 8, 'white_concrete': 13, 'light_gray_concrete': 13,
         'iron_block': 14, 'polished_deepslate': 14, 'light_gray_stained_glass': 15, 'glass': 15, 'smooth_stone': 14,
         'waxed_copper_grate': 21, 'waxed_cut_copper': 21, 'moss_block': 16, 'smooth_quartz': 13, 'waxed_weathered_cut_copper': 20, 'cyan_terracotta': 17, 'light_blue_stained_glass': 15, 'sea_lantern': 13, 'polished_blackstone': 11, 'iron_bars': 14, 'azalea': 8,
         'flowering_azalea': 20, 'short_grass': 1, 'lightning_rod': 21, 'end_rod': 13, 'pearlescent_froglight': 13}


def carimbar(path, ox, oz, base_y=None, rot=0):
    f = nbtlib.load(path)
    pal = [p['Name'].split(':')[1] for p in f['palette']]
    sx, sy, sz = [int(v) for v in f['size']]
    for b in f['blocks']:
        nm = pal[b['state']]
        if nm not in NOMES:
            continue
        x, y, z = [int(v) for v in b['pos']]
        for _ in range(rot):
            x, z = sz - 1 - z, x
        gx, gz = ox + x - sx // 2, oz + z - sz // 2
        if not (0 <= gx < NX and 0 <= gz < NZ):
            continue
        by = (H[ox, oz] - 14 if base_y is None else base_y) + y
        if 0 <= by < NY:
            W[gx, by, gz] = NOMES[nm]


S = '/home/claude/mod/src/data/megalo/structure/'
arvores = [(CX - 40, CZ - 95, 'arvore_colossal/selva_0'), (CX + 35, CZ - 150, 'arvore_colossal/selva_1'),
           (CX - 120, CZ - 40, 'arvore_colossal/sequoia_0'), (CX - 95, CZ + 70, 'arvore_colossal/sequoia_1'),
           (CX + 10, CZ + 110, 'arvore_colossal/mistica_0'), (CX - 70, CZ - 190, 'arvore_colossal/selva_0'),
           (CX - 160, CZ - 120, 'arvore_colossal/sequoia_1'), (CX + 60, CZ + 160, 'arvore_colossal/mistica_1')]
for x, z, n in arvores:
    carimbar(S + n + '.nbt', x, z, rot=rng.integers(4))
# árvores normais espalhadas
for _ in range(900):
    x, z = rng.integers(10, NX - 10), rng.integers(10, NZ - 10)
    t = H[x, z]
    if t <= SEA + 1 or t > 165 or W[x, t, z] not in (1, 16) or math.hypot(x - CX, z - CZ) < 22:
        continue
    alt = rng.integers(7, 16)
    W[x, t + 1:t + alt, z] = 7
    r = rng.integers(3, 5)
    for dx in range(-r, r + 1):
        for dz in range(-r, r + 1):
            for dy in range(-2, 3):
                if dx * dx + dz * dz + dy * dy * 2 <= r * r + rng.random() * 2 and W[x + dx, t + alt + dy, z + dz] == 0:
                    W[x + dx, t + alt + dy, z + dz] = 8 if (x // 40) % 2 else 9
for _ in range(40000):
    x, z = rng.integers(1, NX - 1), rng.integers(1, NZ - 1)
    t = H[x, z]
    if W[x, t, z] == 1 and W[x, t + 1, z] == 0 and math.hypot(x - CX, z - CZ) > 45:
        W[x, t + 1, z] = 22 if rng.random() < 0.85 else 23 + rng.integers(0, 2)
# estação atrás da câmara
carimbar(S + 'estacao.nbt', CX - 30, CZ + 42, base_y=int(H[CX - 30, CZ + 42]) - 10, rot=3)

# Lula Colossal a emergir do mar (face leste)
sys.path.insert(0, '/home/claude/gen')
import io, contextlib, importlib.util
spec = importlib.util.spec_from_file_location('lula', '/home/claude/gen/lula.py')
lula = importlib.util.module_from_spec(spec)
import matplotlib
matplotlib.use('Agg')
with contextlib.redirect_stdout(io.StringIO()):
    spec.loader.exec_module(lula)
fr = lula.frames[6]
LX, LZ, LY = CX + 200, CZ - 10, SEA - 11
for i, (c, R, sc) in enumerate(fr):
    tex = lula.PARTES[i][0]
    m = 11 if tex == 'lula_olho' else (12 if tex == 'lula_ponta' else 10)
    ext = np.abs(R) @ (sc / 2)
    lo_, hi_ = np.floor(c - ext).astype(int), np.ceil(c + ext).astype(int)
    Rinv = R.T
    for x in range(lo_[0], hi_[0] + 1):
        for y in range(lo_[1], hi_[1] + 1):
            for z in range(lo_[2], hi_[2] + 1):
                p = Rinv @ (np.array([x + .5, y + .5, z + .5]) - c)
                if np.all(np.abs(p) <= sc / 2 + 0.3):
                    gx, gy, gz = LX + x, LY + y, LZ + z
                    if 0 <= gx < NX and 0 <= gy < NY and 0 <= gz < NZ:
                        W[gx, gy, gz] = m

# ---------------------------------------------------------------- render
SUN = np.array([-0.55, 0.16, -0.82]); SUN /= np.linalg.norm(SUN)
CAM = np.array([CX + 0.5, H[CX, CZ] + 3.2, CZ + 0.5])


@njit(cache=True, fastmath=True)
def hash3(x, y, z):
    h = (x * 73856093) ^ (y * 19349663) ^ (z * 83492791)
    h = (h ^ (h >> 13)) * 1274126177
    return ((h ^ (h >> 16)) & 1023) / 1023.0


@njit(cache=True, fastmath=True)
def trace(W, ox, oy, oz, dx, dy, dz, maxd, ignora_agua):
    ix, iy, iz = int(math.floor(ox)), int(math.floor(oy)), int(math.floor(oz))
    sx = 1 if dx > 0 else -1; sy = 1 if dy > 0 else -1; sz = 1 if dz > 0 else -1
    tdx = abs(1.0 / dx) if dx != 0 else 1e30
    tdy = abs(1.0 / dy) if dy != 0 else 1e30
    tdz = abs(1.0 / dz) if dz != 0 else 1e30
    tmx = ((ix + (sx > 0)) - ox) / dx if dx != 0 else 1e30
    tmy = ((iy + (sy > 0)) - oy) / dy if dy != 0 else 1e30
    tmz = ((iz + (sz > 0)) - oz) / dz if dz != 0 else 1e30
    t = 0.0; face = 0
    nx, ny, nz = W.shape
    while t < maxd:
        if tmx < tmy and tmx < tmz:
            ix += sx; t = tmx; tmx += tdx; face = 0
        elif tmy < tmz:
            iy += sy; t = tmy; tmy += tdy; face = 1
        else:
            iz += sz; t = tmz; tmz += tdz; face = 2
        if iy < 0 or iy >= ny:
            if (iy >= ny and dy > 0) or (iy < 0 and dy < 0):
                return -1.0, 0, 0, 0, 0, 0
            continue
        if ix < 0 or ix >= nx or iz < 0 or iz >= nz:
            return -1.0, 0, 0, 0, 0, 0
        m = W[ix, iy, iz]
        if m != 0 and not (ignora_agua and m == 6) and not (m == 15 and ignora_agua):
            return t, m, ix, iy, iz, face
    return -1.0, 0, 0, 0, 0, 0


@njit(cache=True, fastmath=True)
def ceu(dx, dy, dz, sx, sy, sz):
    up = max(dy, 0.0)
    r = 0.62 - 0.35 * up; g = 0.74 - 0.30 * up; b = 0.95 - 0.10 * up
    hz = math.exp(-max(dy, 0.0) * 6.0)
    r += 0.55 * hz; g += 0.30 * hz; b += 0.05 * hz         # horizonte dourado
    cs = dx * sx + dy * sy + dz * sz
    halo = max(cs, 0.0)
    r += 1.4 * halo ** 8 + 18.0 * halo ** 900; g += 0.9 * halo ** 8 + 15.0 * halo ** 900; b += 0.35 * halo ** 8 + 9.0 * halo ** 900
    # nuvens em blocos (estilo Minecraft)
    if dy > 0.02:
        tcl = 260.0 / dy
        px = dx * tcl / 26.0; pz = dz * tcl / 26.0
        cx = int(math.floor(px)); cz = int(math.floor(pz))
        v = 0.5 + 0.22 * (math.sin(cx * 0.31) * math.cos(cz * 0.27) + 0.8 * math.sin(cx * 0.13 + cz * 0.11) + 0.5 * math.sin(cz * 0.47 - cx * 0.21))
        if v > 0.74:
            fade = min(1.0, dy * 8.0)
            cl = 0.75 + 0.5 * halo ** 3
            r = r * (1 - 0.85 * fade) + 1.12 * cl * 0.85 * fade
            g = g * (1 - 0.85 * fade) + 1.08 * cl * 0.85 * fade
            b = b * (1 - 0.85 * fade) + 1.05 * cl * 0.85 * fade
    return r, g, b


@njit(cache=True, fastmath=True)
def shade(W, PAL, ox, oy, oz, dx, dy, dz, sx, sy, sz, prof):
    t, m, ix, iy, iz, face = trace(W, ox, oy, oz, dx, dy, dz, 900.0, False)
    if t < 0:
        r, g, b = ceu(dx, dy, dz, sx, sy, sz)
        return r, g, b, 2000.0
    hx = ox + dx * t; hy = oy + dy * t; hz = oz + dz * t
    nxv = 0.0; nyv = 0.0; nzv = 0.0
    if face == 0: nxv = -1.0 if dx > 0 else 1.0
    elif face == 1: nyv = -1.0 if dy > 0 else 1.0
    else: nzv = -1.0 if dz > 0 else 1.0
    # textura de pixels 16x16 por face
    if face == 0: u = hz; v = hy
    elif face == 1: u = hx; v = hz
    else: u = hx; v = hy
    tu = int(math.floor((u - math.floor(u)) * 16)); tv = int(math.floor((v - math.floor(v)) * 16))
    tn = 0.82 + 0.3 * hash3(ix * 16 + tu, iy * 7 + m, iz * 16 + tv)
    cr = PAL[m, 0] * tn; cg = PAL[m, 1] * tn; cb = PAL[m, 2] * tn
    if m == 1 and face != 1:   # lado da relva: terra com faixa verde
        if v - math.floor(v) < 0.8:
            cr = PAL[2, 0] * tn; cg = PAL[2, 1] * tn; cb = PAL[2, 2] * tn
    px = hx + nxv * 0.01; py = hy + nyv * 0.01; pz = hz + nzv * 0.01
    if m == 6:   # água: reflexo + transparência
        fres = 0.04 + 0.96 * (1 - abs(dy)) ** 5
        rr, rg, rb = ceu(dx, -dy, dz, sx, sy, sz)
        if prof < 1:
            tr, tm, _, _, _, _ = trace(W, px, py, pz, dx, -dy, dz, 400.0, True)
            if tr > 0:
                rr *= 0.35; rg *= 0.38; rb *= 0.42
        tr2, tm2, jx, jy, jz, f2 = trace(W, px - nxv * 0.02, py - nyv * 0.02, pz - nzv * 0.02, dx, dy, dz, 60.0, True)
        prof_ag = tr2 if tr2 > 0 else 60.0
        ab = math.exp(-prof_ag * 0.09)
        fr_ = 0.07 + 0.25 * ab; fg = 0.25 + 0.25 * ab; fb = 0.33 + 0.2 * ab
        if tr2 > 0:
            fr_ += PAL[tm2, 0] * ab * 0.6; fg += PAL[tm2, 1] * ab * 0.6; fb += PAL[tm2, 2] * ab * 0.6
        spec = max(0.0, (dx * sx - dy * sy + dz * sz)) ** 400 * 6.0
        cr = fr_ * (1 - fres) + rr * fres + spec; cg = fg * (1 - fres) + rg * fres + spec * 0.85
        cb = fb * (1 - fres) + rb * fres + spec * 0.6
        return cr, cg, cb, t
    # sol direto + sombra
    ndl = nxv * sx + nyv * sy + nzv * sz
    luz = 0.0
    if ndl > 0:
        ts, _, _, _, _, _ = trace(W, px, py, pz, sx, sy, sz, 500.0, False)
        if ts < 0:
            luz = ndl
    # oclusão ambiente simples
    oc = 0
    for a in (-1, 1):
        if 0 <= ix + a < W.shape[0] and 0 <= iy + 1 < W.shape[1] and W[ix + a, iy + 1, iz] != 0: oc += 1
        if 0 <= iz + a < W.shape[2] and 0 <= iy + 1 < W.shape[1] and W[ix, iy + 1, iz + a] != 0: oc += 1
    ao = 1.0 - 0.13 * oc
    amb_r = 0.26 + 0.10 * nyv; amb_g = 0.32 + 0.12 * nyv; amb_b = 0.48 + 0.16 * nyv   # céu azulado nas sombras
    sol_r, sol_g, sol_b = 2.3, 1.55, 0.85
    if m == 8 or m == 9 or m == 20 or m >= 22:  # folhas: luz translúcida
        luz = max(luz, 0.25)
    lr = (amb_r * ao + sol_r * luz); lg = (amb_g * ao + sol_g * luz); lb = (amb_b * ao + sol_b * luz)
    cr *= lr; cg *= lg; cb *= lb
    if m == 11:
        cr += 0.15; cg += 0.02
    if m == 15:   # vidro com reflexo
        rr, rg, rb = ceu(dx, -dy, dz, sx, sy, sz)
        cr = cr * 0.5 + rr * 0.5; cg = cg * 0.5 + rg * 0.5; cb = cb * 0.5 + rb * 0.5
    return cr, cg, cb, t


@njit(parallel=True, cache=True, fastmath=True)
def render_face(W, PAL, cam, fwd, right, up, sun, res, out):
    for j in prange(res):
        for i in range(res):
            u = (i + 0.5) / res * 2 - 1; v = (j + 0.5) / res * 2 - 1
            dx = fwd[0] + u * right[0] - v * up[0]
            dy = fwd[1] + u * right[1] - v * up[1]
            dz = fwd[2] + u * right[2] - v * up[2]
            n = math.sqrt(dx * dx + dy * dy + dz * dz); dx /= n; dy /= n; dz /= n
            r, g, b, t = shade(W, PAL, cam[0], cam[1], cam[2], dx, dy, dz, sun[0], sun[1], sun[2], 0)
            # nevoeiro de altitude + raios de luz (dispersão para o lado do sol)
            dist = min(t, 1400.0)
            alt = cam[1] + dy * dist * 0.5
            dens = 0.0022 * math.exp(-(max(alt, 40.0) - 60.0) / 55.0)
            fog = 1 - math.exp(-dist * dens)
            cs = max(dx * sun[0] + dy * sun[1] + dz * sun[2], 0.0)
            fr = 0.85 + 0.9 * cs ** 6; fg = 0.80 + 0.55 * cs ** 6; fb = 0.82 + 0.2 * cs ** 6
            # god rays: amostras de sombra ao longo do raio
            if t > 0:
                lit = 0.0
                ns = 10
                for k in range(ns):
                    s = (k + hash3(i, j, k) ) / ns * min(dist, 260.0)
                    ts, _, _, _, _, _ = trace(W, cam[0] + dx * s, cam[1] + dy * s, cam[2] + dz * s, sun[0], sun[1], sun[2], 300.0, True)
                    if ts < 0:
                        lit += 1.0
                ray = lit / ns * 0.10 * cs ** 3 * min(dist, 260.0) / 260.0
                r += ray * 1.6; g += ray * 1.1; b += ray * 0.5
            out[j, i, 0] = r * (1 - fog) + fr * fog
            out[j, i, 1] = g * (1 - fog) + fg * fog
            out[j, i, 2] = b * (1 - fog) + fb * fog


def aces(x):
    a, b, c, d, e = 2.51, 0.03, 2.43, 0.59, 0.14
    return np.clip((x * (a * x + b)) / (x * (c * x + d) + e), 0, 1)


F0 = np.array([0, 0, -1.0]); R0 = np.array([1.0, 0, 0]); UP = np.array([0, 1.0, 0])
faces = []
for k in range(4):
    a = k * math.pi / 2
    fwd = np.array([math.sin(a), 0, -math.cos(a)])
    right = np.array([math.cos(a), 0, math.sin(a)])
    faces.append((fwd, right, UP))
faces.append((UP, R0, -F0))      # 4: cima (linha de baixo encosta na face 0)
faces.append((-UP, R0, F0))      # 5: baixo
t0 = time.time()
imgs = []
for k, (fwd, right, up) in enumerate(faces):
    out = np.zeros((RES, RES, 3), np.float32)
    render_face(W, PAL, CAM, fwd.astype(np.float64), right.astype(np.float64), up.astype(np.float64), SUN, RES, out)
    imgs.append(out)
    print('face', k, round(time.time() - t0, 1), 's', flush=True)
# bloom global (aplicado com as faces lado a lado para evitar costuras nas laterais)
tira = np.concatenate(imgs[:4] + [imgs[0]], axis=1)
brilho = np.clip(tira - 1.0, 0, None)
bl = np.asarray(Image.fromarray((np.clip(brilho / 4, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(RES / 40))).astype(np.float32) / 255 * 4
tira = tira + bl * 0.35
import os
os.makedirs(OUT, exist_ok=True)
final = []
for k in range(6):
    im = tira[:, k * RES:(k + 1) * RES] if k < 4 else imgs[k]
    im = aces(im * 1.05) ** (1 / 1.0)
    # gradação quente estilo BSL
    im = np.clip(im * np.array([1.04, 1.0, 0.95]) + np.array([0.01, 0.0, 0.015]), 0, 1)
    pil = Image.fromarray((im * 255).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS)
    pil.save(f'{OUT}/panorama_{k}.png')
    final.append(pil)
prev = Image.new('RGB', (4 * 512, 512))
for k in range(4):
    prev.paste(final[k].resize((512, 512)), (k * 512, 0))
prev.save('/tmp/panorama_preview.png')
print('ok', round(time.time() - t0, 1))
