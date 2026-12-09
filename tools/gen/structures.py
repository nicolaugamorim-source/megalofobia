import json, math, os, random
import nbtlib
from nbtlib import Compound, List, Int, String, Double, Float, Byte

OUT = '/home/claude/mod/src'
NS = 'megalo'
DATA_VERSION = 4903
BLOCKS = json.load(open('/home/claude/ref/summ/blocks/data.json'))
random.seed(42)


class Template:
    def __init__(self):
        self.blocks = {}
        self.entities = []

    def set(self, x, y, z, name, props=None, nbt=None, replace=True):
        if x < 0 or y < 0 or z < 0:
            return
        if not replace and (x, y, z) in self.blocks:
            return
        base = name.split(':')[-1]
        if base not in BLOCKS:
            raise ValueError('bloco inexistente: ' + name)
        valid, default = BLOCKS[base]
        p = dict(default)
        for k, v in (props or {}).items():
            if k not in valid or v not in valid[k]:
                raise ValueError(f'propriedade invalida {name} {k}={v}')
            p[k] = v
        self.blocks[(x, y, z)] = ('minecraft:' + base, tuple(sorted(p.items())), nbt)

    def get(self, x, y, z):
        b = self.blocks.get((x, y, z))
        return b[0] if b else None

    def entity(self, x, y, z, nbt):
        self.entities.append((x, y, z, nbt))

    def save(self, name):
        xs = [k[0] for k in self.blocks]; ys = [k[1] for k in self.blocks]; zs = [k[2] for k in self.blocks]
        size = [max(xs) + 1, max(ys) + 1, max(zs) + 1]
        palette, idx, blocks = [], {}, []
        for pos in sorted(self.blocks, key=lambda p: (p[1], p[2], p[0])):
            nm, props, nbt = self.blocks[pos]
            key = (nm, props)
            if key not in idx:
                idx[key] = len(palette)
                c = Compound({'Name': String(nm)})
                if props:
                    c['Properties'] = Compound({k: String(v) for k, v in props})
                palette.append(c)
            b = Compound({'pos': List[Int]([Int(v) for v in pos]), 'state': Int(idx[key])})
            if nbt is not None:
                b['nbt'] = nbt
            blocks.append(b)
        ents = []
        for x, y, z, nbt in self.entities:
            ents.append(Compound({
                'pos': List[Double]([Double(x), Double(y), Double(z)]),
                'blockPos': List[Int]([Int(int(math.floor(x))), Int(int(math.floor(y))), Int(int(math.floor(z)))]),
                'nbt': nbt}))
        root = Compound({
            'DataVersion': Int(DATA_VERSION),
            'size': List[Int]([Int(v) for v in size]),
            'palette': List[Compound](palette),
            'blocks': List[Compound](blocks),
            'entities': List[Compound](ents),
        })
        path = os.path.join(OUT, f'data/{NS}/structure/{name}.nbt')
        os.makedirs(os.path.dirname(path), exist_ok=True)
        nbtlib.File(root).save(path, gzipped=True)
        print(name, 'tamanho', size, 'blocos', len(blocks), 'entidades', len(ents))
        return size


def loot(table):
    return Compound({'LootTable': String(f'{NS}:{table}')})


def be(id_, **extra):
    c = Compound({'id': String('minecraft:' + id_)})
    c.update(extra)
    return c


# =============== 1. ESTAÇÃO DE PESQUISA (início) ===============
def estacao():
    t = Template()
    C = 8
    FLOOR = 8

    def dentro(x, z):
        dx, dz = x - C, z - C
        return abs(dx) <= 8 and abs(dz) <= 8 and abs(dx) + abs(dz) <= 11

    def borda(x, z):
        return dentro(x, z) and any(not dentro(x + a, z + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))

    # fundações (pilares enterrados)
    for px, pz in [(3, 3), (3, 13), (13, 3), (13, 13), (8, 1), (8, 15), (1, 8), (15, 8)]:
        for y in range(0, FLOOR):
            t.set(px, y, pz, 'polished_deepslate')
    for x in range(17):
        for z in range(17):
            if not dentro(x, z):
                continue
            dx, dz = x - C, z - C
            # chão
            if max(abs(dx), abs(dz)) <= 1:
                t.set(x, FLOOR, z, 'smooth_quartz')
            elif abs(dx) + abs(dz) in (6, 7):
                t.set(x, FLOOR, z, 'waxed_oxidized_copper')
            else:
                t.set(x, FLOOR, z, 'polished_deepslate')
            # paredes / interior
            for y in range(FLOOR + 1, FLOOR + 5):
                if borda(x, z):
                    janela = y in (FLOOR + 2, FLOOR + 3) and (x + z) % 2 == 0
                    t.set(x, y, z, 'light_blue_stained_glass' if janela else 'white_concrete')
                else:
                    t.set(x, y, z, 'air')
            # teto
            if borda(x, z):
                t.set(x, FLOOR + 5, z, 'smooth_quartz')
            elif (abs(dx), abs(dz)) in ((4, 4),) or (dx, dz) == (0, 0):
                t.set(x, FLOOR + 5, z, 'sea_lantern')
            else:
                t.set(x, FLOOR + 5, z, 'light_blue_stained_glass' if abs(dx) + abs(dz) <= 5 else 'white_concrete')
            if abs(dx) + abs(dz) <= 4:
                t.set(x, FLOOR + 6, z, 'white_concrete' if abs(dx) + abs(dz) > 1 else 'sea_lantern')
    # antena
    for y in range(FLOOR + 7, FLOOR + 11):
        t.set(C, y, C, 'iron_bars')
    t.set(C, FLOOR + 11, C, 'lightning_rod')
    t.set(C + 1, FLOOR + 9, C, 'end_rod', {'facing': 'east'})
    t.set(C - 1, FLOOR + 9, C, 'end_rod', {'facing': 'west'})

    # porta (lado sul)
    t.set(C, FLOOR + 1, 16, 'spruce_door', {'half': 'lower', 'facing': 'north'})
    t.set(C, FLOOR + 2, 16, 'spruce_door', {'half': 'upper', 'facing': 'north'})
    t.set(C, FLOOR, 16, 'polished_deepslate')
    # degrau exterior
    t.set(C, FLOOR - 1, 17, 'polished_deepslate_stairs', {'facing': 'north'})

    Y = FLOOR + 1
    mob = [
        ((C - 6, C - 2), 'red_bed', {'part': 'head', 'facing': 'north'}, None),
        ((C - 6, C - 1), 'red_bed', {'part': 'foot', 'facing': 'north'}, None),
        ((C - 6, C + 1), 'red_bed', {'part': 'head', 'facing': 'north'}, None),
        ((C - 6, C + 2), 'red_bed', {'part': 'foot', 'facing': 'north'}, None),
        ((C + 6, C - 1), 'chest', {'facing': 'west'}, be('chest', LootTable=String(f'{NS}:chests/estacao'))),
        ((C + 6, C + 1), 'barrel', {'facing': 'up'}, be('barrel', LootTable=String(f'{NS}:chests/estacao_mantimentos'))),
        ((C + 6, C), 'cartography_table', None, None),
        ((C + 3, C - 6), 'crafting_table', None, None),
        ((C + 2, C - 6), 'furnace', {'facing': 'south'}, None),
        ((C + 1, C - 6), 'smoker', {'facing': 'south'}, None),
        ((C - 2, C - 6), 'lectern', {'facing': 'south'}, None),
        ((C - 3, C - 6), 'potted_azalea_bush', None, None),
        ((C + 5, C + 4), 'potted_azalea_bush', None, None),
        ((C - 5, C + 4), 'brewing_stand', None, None),
    ]
    for (x, z), nm, pr, nbt in mob:
        assert dentro(x, z) and not borda(x, z), (nm, x, z)
        t.set(x, Y, z, nm, pr, nbt)
    t.save('estacao')


# =============== 2. ESQUELETO COLOSSAL ===============
def esqueleto():
    t = Template()
    L, W = 60, 27
    zc = W // 2

    def bola(cx, cy, cz, r, nome='bone_block'):
        ri = int(math.ceil(r))
        for x in range(int(cx) - ri, int(cx) + ri + 1):
            for y in range(int(cy) - ri, int(cy) + ri + 1):
                for z in range(int(cz) - ri, int(cz) + ri + 1):
                    if (x - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2 <= r * r and 0 <= z < W and 0 <= x < L:
                        t.set(x, y, z, nome if random.random() > 0.08 else 'calcite')

    def spine_y(x):
        if x < 12:
            return 4 + x * 0.8  # pescoço desce para o crânio
        if x <= 40:
            return 14
        return max(1, 14 - (x - 40) * 0.7)  # cauda

    def spine_z(x):
        return zc + (3 * math.sin((x - 40) / 5) if x > 40 else 0)

    for xi in range(10, L * 4):
        x = xi / 4
        if x >= L - 1:
            break
        r = 1.6 if 12 <= x <= 40 else 1.1
        bola(x, spine_y(x), spine_z(x), r)
    # vértebras
    for x in range(12, 56, 3):
        y = spine_y(x)
        bola(x, y + 2, spine_z(x), 1.0)
    # costelas
    for x in range(15, 40, 4):
        R = 11 if 20 <= x <= 34 else 9
        for s in (-1, 1):
            a = 0.0
            while a <= 1.95:
                z = zc + s * R * math.sin(a)
                y = 2 + 12 * math.cos(a)
                if y >= 0:
                    bola(x, y, z, 0.9)
                a += 0.05
    # crânio (oco, com órbitas)
    cx, cy, cz = 5, 5, zc
    for x in range(0, 12):
        for y in range(0, 12):
            for z in range(0, W):
                d = ((x - cx) / 5.5) ** 2 + ((y - cy) / 5.0) ** 2 + ((z - cz) / 6.5) ** 2
                if 0.72 <= d <= 1.0:
                    olho = (abs(y - 6) <= 1 and abs(abs(z - cz) - 3) <= 1 and x <= 3)
                    if not olho:
                        t.set(x, y, z, 'bone_block')
    # mandíbula / dentes
    for z in range(cz - 5, cz + 6):
        t.set(0, 0, z, 'bone_block')
        if z % 2 == 0:
            t.set(0, 1, z, 'calcite')
    return t


# =============== 3. MONÓLITO ===============
def monolito():
    t = Template()
    S = 13
    c = S // 2
    H = 110
    for x in range(S):
        for z in range(S):
            for y in range(0, 6):
                t.set(x, y, z, 'polished_blackstone_bricks')
    for y in range(6, H):
        half = 4 - (y - 6) // 30
        half = max(1, half)
        for x in range(c - half, c + half + 1):
            for z in range(c - half, c + half + 1):
                borda = abs(x - c) == half or abs(z - c) == half
                canto = abs(x - c) == half and abs(z - c) == half
                if canto:
                    t.set(x, y, z, 'polished_blackstone')
                elif borda:
                    t.set(x, y, z, 'crying_obsidian' if random.random() < 0.07 else 'obsidian')
                else:
                    t.set(x, y, z, 'obsidian')
    for x in range(c - 1, c + 2):
        for z in range(c - 1, c + 2):
            t.set(x, H, z, 'ochre_froglight')
    t.set(c, H + 1, c, 'ochre_froglight')
    # câmara na base
    for y in range(6, 11):
        for x in range(c - 2, c + 3):
            for z in range(c - 2, c + 3):
                t.set(x, y, z, 'air')
    for y in range(6, 9):
        for x in range(c - 1, c + 2):
            for zz in range(c + 3, c + 5):
                t.set(x, y, zz, 'air')
    t.set(c, 6, c - 2, 'chest', {'facing': 'south'}, be('chest', LootTable=String(f'{NS}:chests/monolito')))
    t.set(c - 2, 6, c - 2, 'soul_lantern')
    t.set(c + 2, 6, c - 2, 'soul_lantern')
    # pedras satélite
    for ang in range(0, 360, 60):
        x = int(c + 5.5 * math.cos(math.radians(ang)))
        z = int(c + 5.5 * math.sin(math.radians(ang)))
        for y in range(6, 6 + random.randint(3, 7)):
            t.set(x, y, z, 'polished_blackstone', replace=False)
    t.save('monolito')


# =============== 4. TITÃ AFOGADO ===============
def tita():
    t = Template()
    S = 17
    c = S // 2
    for x in range(S):
        for z in range(S):
            d = math.hypot(x - c, z - c)
            if d <= 8.3 and random.random() > 0.12:
                t.set(x, 0, z, 'dark_prismarine' if d > 6 else 'prismarine_bricks')
    for ang in range(0, 360, 45):
        x = round(c + 7 * math.cos(math.radians(ang)))
        z = round(c + 7 * math.sin(math.radians(ang)))
        for y in range(1, random.randint(3, 9)):
            t.set(x, y, z, 'prismarine_bricks' if y % 3 else 'sea_lantern')
    t.set(c, 0, c - 5, 'chest', {'facing': 'south', 'waterlogged': 'true'},
          be('chest', LootTable=String(f'{NS}:chests/tita')))
    giant = Compound({
        'id': String('minecraft:giant'),
        'NoAI': Byte(1), 'PersistenceRequired': Byte(1), 'Silent': Byte(1), 'Invulnerable': Byte(1),
        'Rotation': List[Float]([Float(180.0), Float(0.0)]),
        'Tags': List[String]([String('mg_ok'), String('mg_tita')]),
        'attributes': List[Compound]([Compound({'id': String('minecraft:scale'), 'base': Double(2.5)})]),
    })
    t.entity(c + 0.5, 1.0, c + 0.5, giant)
    t.save('tita_afogado')


# =============== 5. ANEL COLOSSAL ===============
def anel():
    t = Template()
    R, th = 22, 2.6
    D = 2 * (R + 3) + 1
    c = D // 2
    for x in range(D):
        for y in range(D):
            r = math.hypot(x - c, y - c)
            if abs(r - R) <= th:
                for z in range(0, 5):
                    if abs(r - R) + abs(z - 2) * 0.9 <= th:
                        ang = math.degrees(math.atan2(y - c, x - c)) % 45
                        if ang < 2.5 and abs(r - R) < 1 and z in (0, 4):
                            nm = 'sea_lantern'
                        elif abs(r - R) > th - 0.8:
                            nm = 'waxed_oxidized_copper' if random.random() < 0.15 else 'deepslate_tiles'
                        else:
                            nm = 'cracked_deepslate_tiles' if random.random() < 0.3 else 'deepslate_tiles'
                        t.set(x, y, z, nm)
    t.save('anel_colossal')


estacao()
esq = esqueleto()
esq.save('esqueleto_colossal')
monolito()
tita()
anel()
