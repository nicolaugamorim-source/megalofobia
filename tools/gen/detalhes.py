"""Detalhe do terreno: superfícies variadas (musgo, podzol...), árvores gigantes, vegetação rasteira
e árvores colossais (estruturas)."""
import json, os, math, random
from nbtt import Template, NS

REF = '/home/claude/ref/data/data/minecraft'
OUT = '/home/claude/mod/src'


def load(p):
    return json.load(open(os.path.join(REF, p)))


def lo(rel):
    return json.load(open(os.path.join(OUT, rel)))


def save(rel, obj):
    p = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(obj, open(p, 'w', encoding='utf-8'), indent=2, ensure_ascii=False)


B = lambda n: {"Name": f"minecraft:{n}"}

# =================================================== superfícies
def ruido(lo_, hi, noise="minecraft:surface"):
    return {"type": "minecraft:noise_threshold", "noise": noise, "min_threshold": lo_, "max_threshold": hi}


def bloco(n):
    return {"type": "minecraft:block", "result_state": B(n)}


def se(cond, then):
    return {"type": "minecraft:condition", "if_true": cond, "then_run": then}


TOPO = {"type": "minecraft:stone_depth", "add_surface_depth": False, "offset": 0, "secondary_depth_range": 0,
        "surface_type": "floor"}
SECO = {"type": "minecraft:water", "add_stone_depth": False, "offset": -1, "surface_depth_multiplier": 0}
STEEP = {"type": "minecraft:steep"}


def biomas(*n):
    return {"type": "minecraft:biome", "biome_is": [f"{NS}:{x}" for x in n]}


def manchas(lista):
    return {"type": "minecraft:sequence", "sequence": [se(ruido(a, b, nz), bloco(blk)) for a, b, blk, nz in lista]}


S, G = "minecraft:surface", "minecraft:gravel"
regras_terra = se(biomas('floresta_jurassica', 'vale_nebuloso', 'planalto_mistico'), se(TOPO, se(SECO, {
    "type": "minecraft:sequence", "sequence": [
        # falésias cobertas de musgo e pedra musgosa
        se(STEEP, manchas([(0.15, 9, 'moss_block', S), (-0.25, 0.15, 'mossy_cobblestone', S),
                           (-9, -0.25, 'stone', S)])),
        se(biomas('floresta_jurassica'), manchas([(0.15, 0.5, 'moss_block', S), (-0.55, -0.25, 'podzol', S),
                                                   (0.75, 9, 'rooted_dirt', S), (-9, -0.9, 'coarse_dirt', S),
                                                   (0.3, 0.6, 'moss_block', G)])),
        se(biomas('vale_nebuloso'), manchas([(0.0, 0.4, 'podzol', S), (-0.5, -0.2, 'moss_block', S),
                                             (0.7, 9, 'coarse_dirt', S), (-9, -0.85, 'gravel', S),
                                             (0.4, 0.7, 'mossy_cobblestone', G)])),
        se(biomas('planalto_mistico'), manchas([(0.4, 0.7, 'moss_block', S), (-9, -0.9, 'coarse_dirt', S),
                                                (-0.3, -0.1, 'podzol', G)])),
    ]})))
regras_picos = se(biomas('picos_rochosos'), se(TOPO, manchas([
    (0.4, 0.8, 'calcite', S), (-0.3, 0.1, 'andesite', S), (-0.8, -0.5, 'tuff', S), (0.9, 9, 'gravel', S),
    (0.2, 0.45, 'mossy_cobblestone', G)])))
regras_mar = se(biomas('oceano_antigo'), se(TOPO, manchas([
    (0.3, 0.7, 'gravel', S), (-0.7, -0.4, 'clay', S), (-9, -0.85, 'mud', S)])))
regras_fossa = se(biomas('fossa_abissal'), se(TOPO, manchas([
    (0.3, 9, 'deepslate', S), (-0.6, -0.3, 'tuff', S), (0.5, 0.65, 'magma_block', G)])))

ns_path = f'data/{NS}/worldgen/noise_settings/ymir.json'
ns = lo(ns_path)
extra = ns['surface_rule']['sequence'][1]
assert extra['if_true']['type'] == 'minecraft:above_preliminary_surface'
extra['then_run']['sequence'][0:0] = [regras_terra, regras_picos, regras_mar, regras_fossa]
save(ns_path, ns)

# =================================================== árvores gigantes (features)
def folhas(n, persist=False):
    return {"Name": f"minecraft:{n}", "Properties": {"distance": "7", "persistent": "true" if persist else "false",
                                                    "waterlogged": "false"}}


def tronco(n):
    return {"type": "minecraft:simple_state_provider", "state": {"Name": f"minecraft:{n}", "Properties": {"axis": "y"}}}


DIRT_BELOW = load('worldgen/configured_feature/mega_jungle_tree.json')['config']['below_trunk_provider']
PODZOL = load('worldgen/configured_feature/mega_spruce.json')['config']['decorators'][0]


def arvore(nome, trunk_placer, foliage_placer, log, leaves, decorators, size, leaf_provider=None):
    save(f'data/{NS}/worldgen/configured_feature/{nome}.json', {"type": "minecraft:tree", "config": {
        "below_trunk_provider": DIRT_BELOW, "decorators": decorators, "foliage_placer": foliage_placer,
        "foliage_provider": leaf_provider or {"type": "minecraft:simple_state_provider", "state": folhas(leaves)},
        "ignore_vines": True, "minimum_size": size, "trunk_placer": trunk_placer, "trunk_provider": tronco(log)}})


DUAS = {"type": "minecraft:two_layers_feature_size", "lower_size": 1, "upper_size": 2}
arvore('titan_selva', {"type": "minecraft:mega_jungle_trunk_placer", "base_height": 30, "height_rand_a": 12, "height_rand_b": 14},
       {"type": "minecraft:jungle_foliage_placer", "height": 4, "offset": 0, "radius": 5},
       'jungle_log', 'jungle_leaves',
       [{"type": "minecraft:trunk_vine"}, {"type": "minecraft:leave_vine", "probability": 0.35},
        {"type": "minecraft:cocoa", "probability": 0.2}], DUAS)
arvore('sequoia', {"type": "minecraft:giant_trunk_placer", "base_height": 32, "height_rand_a": 16, "height_rand_b": 14},
       {"type": "minecraft:mega_pine_foliage_placer", "crown_height": {"type": "minecraft:uniform", "min_inclusive": 18, "max_inclusive": 24},
        "offset": 0, "radius": 1},
       'spruce_log', 'spruce_leaves', [PODZOL], DUAS)
arvore('carvalho_ancestral', {"type": "minecraft:dark_oak_trunk_placer", "base_height": 16, "height_rand_a": 8, "height_rand_b": 6},
       {"type": "minecraft:dark_oak_foliage_placer", "offset": 0, "radius": 2},
       'dark_oak_log', 'dark_oak_leaves', [{"type": "minecraft:leave_vine", "probability": 0.2}],
       {"type": "minecraft:three_layers_feature_size", "upper_size": 2},
       leaf_provider={"type": "minecraft:weighted_state_provider", "entries": [
           {"data": folhas('dark_oak_leaves'), "weight": 4}, {"data": folhas('azalea_leaves'), "weight": 2},
           {"data": folhas('flowering_azalea_leaves'), "weight": 1}]})
cherry = load('worldgen/configured_feature/cherry.json')['config']
cherry['trunk_placer'].update({"base_height": 14, "height_rand_a": 6, "height_rand_b": 4})
cherry['trunk_placer']['branch_horizontal_length'] = {"type": "minecraft:uniform", "min_inclusive": 5, "max_inclusive": 9}
cherry['trunk_placer']['branch_start_offset_from_top'] = {"min_inclusive": -9, "max_inclusive": -5}
cherry['foliage_placer'].update({"radius": 7, "height": 7})
cherry['ignore_vines'] = True
save(f'data/{NS}/worldgen/configured_feature/cerejeira_gigante.json', {"type": "minecraft:tree", "config": cherry})


def colocar(nome, feature, por_chunk, sapling=None, raro=None, heightmap="OCEAN_FLOOR"):
    pl = []
    if raro:
        pl.append({"type": "minecraft:rarity_filter", "chance": raro})
    if por_chunk:
        pl.append({"type": "minecraft:count", "count": por_chunk})
    pl += [{"type": "minecraft:in_square"}, {"type": "minecraft:surface_water_depth_filter", "max_water_depth": 0},
           {"type": "minecraft:heightmap", "heightmap": heightmap}, {"type": "minecraft:biome"}]
    if sapling:
        pl.append({"type": "minecraft:block_predicate_filter", "predicate": {"type": "minecraft:would_survive",
                   "state": {"Name": f"minecraft:{sapling}", "Properties": {"stage": "0"}}}})
    save(f'data/{NS}/worldgen/placed_feature/{nome}.json', {"feature": feature, "placement": pl})
    return f'{NS}:{nome}'


def copiar_vanilla(nome, vanilla, mult=1):
    d = load(f'worldgen/placed_feature/{vanilla}.json')
    for p in d['placement']:
        if p['type'] == 'minecraft:count' and isinstance(p['count'], int) and mult != 1:
            p['count'] = max(1, int(p['count'] * mult))
            break
    save(f'data/{NS}/worldgen/placed_feature/{nome}.json', d)
    return f'{NS}:{nome}'


F = {
    'titan_selva': colocar('titan_selva', f'{NS}:titan_selva', 2, 'jungle_sapling'),
    'sequoia': colocar('sequoia', f'{NS}:sequoia', 2, 'spruce_sapling'),
    'carvalho': colocar('carvalho_ancestral', f'{NS}:carvalho_ancestral', 1, 'dark_oak_sapling'),
    'cerejeira': colocar('cerejeira_gigante', f'{NS}:cerejeira_gigante', 1, 'cherry_sapling'),
    'rochas': colocar('rochas_musgo', 'minecraft:forest_rock', 2, heightmap="MOTION_BLOCKING"),
    'tronco_selva': colocar('tronco_caido_selva', 'minecraft:fallen_jungle_tree', 1, 'jungle_sapling'),
    'tronco_abeto': colocar('tronco_caido_abeto', 'minecraft:fallen_spruce_tree', 1, 'spruce_sapling'),
    'musgo': colocar('manta_musgo', 'minecraft:moss_patch', 3, heightmap="WORLD_SURFACE_WG"),
    'fetos': copiar_vanilla('fetos_grandes', 'patch_large_fern'),
    'folhas': copiar_vanilla('folhas_chao', 'patch_leaf_litter'),
    'arbustos': copiar_vanilla('arbustos', 'patch_bush'),
    'liquenes': copiar_vanilla('liquen', 'glow_lichen'),
}
# ordem global fixa (evita ciclos de ordem de features)
ORDEM = ['titan_selva', 'sequoia', 'carvalho', 'cerejeira', 'rochas', 'tronco_selva', 'tronco_abeto',
         'musgo', 'fetos', 'folhas', 'arbustos', 'liquenes']
POR_BIOMA = {
    'floresta_jurassica': ['titan_selva', 'carvalho', 'rochas', 'tronco_selva', 'musgo', 'fetos', 'folhas', 'arbustos', 'liquenes'],
    'vale_nebuloso': ['sequoia', 'rochas', 'tronco_abeto', 'musgo', 'fetos', 'folhas', 'liquenes'],
    'planalto_mistico': ['cerejeira', 'carvalho', 'rochas', 'musgo', 'arbustos', 'folhas'],
    'picos_rochosos': ['rochas'],
    'savana_ancestral': ['carvalho', 'rochas', 'arbustos'],
    'tundra_gelada': ['rochas'],
}
for bio, lst in POR_BIOMA.items():
    p = f'data/{NS}/worldgen/biome/{bio}.json'
    b = lo(p)
    b['features'][9] += [F[k] for k in ORDEM if k in lst]
    save(p, b)

# =================================================== árvores colossais (estruturas)
VIDE = {'up': 'true'}


def colossal(nome, estilo, seed):
    r = random.Random(seed)
    t = Template()
    W = 70
    c = W // 2
    BASE = 14
    H = {'selva': r.randint(90, 115), 'sequoia': r.randint(110, 130), 'mistica': r.randint(60, 78)}[estilo]
    R0 = {'selva': 4.2, 'sequoia': 5.0, 'mistica': 4.6}[estilo]
    madeira = {'selva': 'jungle_wood', 'sequoia': 'mangrove_wood', 'mistica': 'dark_oak_wood'}[estilo]
    folha_n = {'selva': ['jungle_leaves'] * 5 + ['oak_leaves'], 'sequoia': ['spruce_leaves'],
               'mistica': ['azalea_leaves'] * 3 + ['flowering_azalea_leaves', 'dark_oak_leaves']}[estilo]
    ph = [r.uniform(0, 6.28) for _ in range(12)]

    def ruido(x, y, z, s=0.22):   # ruído suave (soma de senos) para bordos irregulares
        return (math.sin(x * s + ph[0]) * math.sin(z * s * 1.3 + ph[1]) + math.sin(y * s * 0.9 + ph[2]) *
                math.sin((x + z) * s * 0.7 + ph[3]) + 0.5 * math.sin(x * s * 2.1 + y * s * 1.7 + ph[4])) / 2.5

    def madeira_em(x, y, z):
        x, y, z = int(round(x)), int(round(y)), int(round(z))
        if 0 <= x < W and 0 <= z < W and y >= 0:
            t.set(x, y, z, madeira)

    def esfera(cx, cy, cz, rad):
        ri = int(rad) + 1
        for x in range(int(cx) - ri, int(cx) + ri + 2):
            for y in range(int(cy) - ri, int(cy) + ri + 2):
                for z in range(int(cz) - ri, int(cz) + ri + 2):
                    if (x - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2 <= rad * rad:
                        madeira_em(x, y, z)

    def folha(x, y, z):
        if 0 <= x < W and 0 <= z < W and y >= 0 and t.get(x, y, z) is None:
            t.set(x, y, z, r.choice(folha_n), {'persistent': 'true'})

    def nuvem(cx, cy, cz, rx, ry):
        """copa irregular: várias bolhas sobrepostas, base achatada, bordos com ruído"""
        for _ in range(r.randint(3, 5)):
            ox, oy, oz = r.uniform(-rx * 0.5, rx * 0.5), r.uniform(-ry * 0.3, ry * 0.4), r.uniform(-rx * 0.5, rx * 0.5)
            sx, sy = rx * r.uniform(0.55, 0.85), ry * r.uniform(0.6, 1.0)
            bx, by, bz = cx + ox, cy + oy, cz + oz
            for x in range(int(bx - sx) - 2, int(bx + sx) + 3):
                for y in range(int(by - sy) - 1, int(by + sy) + 3):
                    for z in range(int(bz - sx) - 2, int(bz + sx) + 3):
                        dy = (y - by) / sy
                        if dy < -0.55:          # parte de baixo achatada
                            continue
                        d = ((x - bx) / sx) ** 2 + dy ** 2 + ((z - bz) / sx) ** 2
                        if d <= 1 + 0.45 * ruido(x, y, z, 0.45) and r.random() > 0.04:
                            folha(x, y, z)

    # eixo do tronco: inclina e curva ligeiramente
    lx, lz = r.uniform(-1, 1), r.uniform(-1, 1)

    def eixo(y):
        f = (y - BASE) / H
        return (c + lx * 5 * f ** 1.5 + 1.2 * math.sin(f * 5 + ph[5]), c + lz * 5 * f ** 1.5 + 1.2 * math.sin(f * 4 + ph[6]))

    for y in range(BASE - 6, BASE + H):
        f = max(0.0, (y - BASE) / H)
        rad = R0 * (1 - 0.62 * f) + 0.5 + 3.2 * math.exp(-max(0, y - BASE) / 3.5)   # alarga na base
        ex, ez = eixo(max(y, BASE))
        ri = int(rad * 1.3) + 1
        for x in range(int(ex) - ri, int(ex) + ri + 2):
            for z in range(int(ez) - ri, int(ez) + ri + 2):
                th = math.atan2(z - ez, x - ex)
                rr = rad * (1 + 0.16 * math.sin(4 * th + ph[7] + y * 0.08) + 0.08 * math.sin(7 * th + ph[8] - y * 0.05))
                if (x - ex) ** 2 + (z - ez) ** 2 <= rr * rr:
                    madeira_em(x, y, z)

    # raízes curvas que mergulham no chão
    nraiz = r.randint(5, 8)
    for k in range(nraiz):
        ang = 2 * math.pi * k / nraiz + r.uniform(-0.35, 0.35)
        L = r.uniform(11, 18)
        h0 = r.uniform(5, 9)
        passo = 0.5
        i = 0.0
        while i < L:
            f = i / L
            a2 = ang + 0.25 * math.sin(f * 4 + k)
            x = c + math.cos(a2) * (R0 * 0.8 + i)
            z = c + math.sin(a2) * (R0 * 0.8 + i)
            y = BASE + h0 * (1 - f) ** 2 - 7 * f ** 1.4
            esfera(x, y, z, 1.9 * (1 - 0.65 * f) + 0.5)
            i += passo

    def ramo(x, y, z, ang, inc, comp, esp, nivel):
        """ramo que curva para fora e pode bifurcar"""
        dx, dy, dz = math.cos(ang) * math.cos(inc), math.sin(inc), math.sin(ang) * math.cos(inc)
        n = int(comp / 0.6)
        for s in range(n):
            f = s / n
            x += dx * 0.6; y += dy * 0.6; z += dz * 0.6
            dy -= 0.012 if estilo == 'sequoia' else 0.006          # pende com o peso
            ang += r.uniform(-0.05, 0.05)
            dx, dz = math.cos(ang) * math.hypot(dx, dz), math.sin(ang) * math.hypot(dx, dz)
            esfera(x, y, z, esp * (1 - 0.6 * f) + 0.35)
            if nivel < 2 and s == n // 2 and r.random() < 0.7:
                ramo(x, y, z, ang + r.choice([-1, 1]) * r.uniform(0.5, 1.0), inc * 0.8, comp * 0.55, esp * 0.6, nivel + 1)
        return x, y, z

    if estilo == 'sequoia':
        y = BASE + int(H * 0.45)
        while y < BASE + H - 6:
            frac = (y - BASE) / H
            for _ in range(r.randint(2, 3)):
                ang = r.uniform(0, 2 * math.pi)
                ex, ez = eixo(y)
                comp = (1 - frac) * 14 + 4
                fx, fy, fz = ramo(ex, y, ez, ang, r.uniform(-0.1, 0.25), comp, 0.9, 1)
                nuvem(fx, fy + 1, fz, 3.5 + (1 - frac) * 3, 2.4)
            ex, ez = eixo(y)
            nuvem(ex, y, ez, 2.5 + (1 - frac) ** 1.3 * 9, 2.8)
            y += r.randint(4, 7)
        ex, ez = eixo(BASE + H)
        nuvem(ex, BASE + H, ez, 4, 5)
    else:
        nr = r.randint(7, 10)
        for k in range(nr):
            y = BASE + int(H * r.uniform(0.5, 0.9))
            ang = 2 * math.pi * k / nr + r.uniform(-0.4, 0.4)
            ex, ez = eixo(y)
            comp = r.uniform(12, 22)
            fx, fy, fz = ramo(ex, y, ez, ang, r.uniform(0.35, 0.8), comp, 1.7, 0)
            nuvem(fx, fy + 2, fz, r.uniform(6, 9), r.uniform(3, 4.5))
        ex, ez = eixo(BASE + H)
        nuvem(ex, BASE + H + 1, ez, 11 if estilo == 'selva' else 13, 5)
    # folhas que nasceram nas pontas dos ramos secundários
    for (x, y, z), v in list(t.blocks.items()):
        if v[0].endswith('_wood') and y > BASE + H * 0.5 and r.random() < 0.02:
            nuvem(x, y + 1, z, r.uniform(2.5, 4), 2)
    # trepadeiras e bagas brilhantes
    folhas_pos = [p for p, v in list(t.blocks.items()) if 'leaves' in v[0]]
    for (x, y, z) in folhas_pos:
        if r.random() < (0.05 if estilo == 'selva' else 0.025) and t.get(x, y - 1, z) is None:
            n = r.randint(2, 10)
            for i in range(1, n):
                if y - i < 0 or t.get(x, y - i, z) is not None:
                    break
                if estilo == 'mistica':
                    t.set(x, y - i, z, 'cave_vines_plant' if i < n - 1 else 'cave_vines', {'berries': 'true' if r.random() < 0.5 else 'false'})
                else:
                    t.set(x, y - i, z, 'vine', VIDE)
    # musgo e líquenes no tronco/raízes
    for (x, y, z), v in list(t.blocks.items()):
        if v[0].endswith('_wood') and BASE - 2 <= y <= BASE + 12 and t.get(x, y + 1, z) is None and r.random() < 0.55:
            t.set(x, y + 1, z, 'moss_carpet')
    t.save(nome, size_min=[W, 1, W])


TIPOS = {
    'selva': ('floresta_jurassica', 7, 3, 81234),
    'sequoia': ('vale_nebuloso', 6, 3, 81235),
    'mistica': ('planalto_mistico', 8, 3, 81236),
}
for estilo, (bioma, spacing, sep, salt) in TIPOS.items():
    nomes = []
    for v in range(2):
        nm = f'arvore_colossal/{estilo}_{v}'
        colossal(nm, estilo, salt + v * 17)
        nomes.append(nm)
    save(f'data/{NS}/worldgen/template_pool/arvore_colossal/{estilo}.json', {
        "elements": [{"element": {"element_type": "minecraft:single_pool_element", "location": f"{NS}:{n}",
                                  "processors": {"processors": []}, "projection": "rigid"}, "weight": 1} for n in nomes],
        "fallback": "minecraft:empty"})
    save(f'data/{NS}/tags/worldgen/biome/tem_arvore_colossal/{estilo}.json', {"values": [f"{NS}:{bioma}"]})
    save(f'data/{NS}/worldgen/structure/arvore_colossal_{estilo}.json', {
        "type": "minecraft:jigsaw", "biomes": f"#{NS}:tem_arvore_colossal/{estilo}", "max_distance_from_center": 80,
        "project_start_to_heightmap": "WORLD_SURFACE_WG", "size": 1, "spawn_overrides": {},
        "start_height": {"absolute": -14}, "start_pool": f"{NS}:arvore_colossal/{estilo}",
        "step": "surface_structures", "terrain_adaptation": "none", "use_expansion_hack": False})
    save(f'data/{NS}/worldgen/structure_set/arvore_colossal_{estilo}.json', {
        "placement": {"type": "minecraft:random_spread", "salt": salt, "separation": sep, "spacing": spacing},
        "structures": [{"structure": f"{NS}:arvore_colossal_{estilo}", "weight": 1}]})
print('detalhes ok')


# =================================================== icebergs colossais e arcos de arenito
def iceberg(nome, seed):
    r = random.Random(seed)
    t = Template()
    R = r.uniform(14, 20)
    W = int(2 * R) + 6
    c = W / 2
    MAR = 32               # nível do mar dentro do template
    H = r.uniform(45, 75)
    picos = [(c + r.uniform(-R / 2, R / 2), c + r.uniform(-R / 2, R / 2), r.uniform(0.6, 1.0)) for _ in range(r.randint(2, 4))]
    ph = [r.uniform(0, 6.28) for _ in range(4)]
    for x in range(W):
        for z in range(W):
            d = math.hypot(x - c, z - c)
            rr = R * (1 + 0.18 * math.sin(3 * math.atan2(z - c, x - c) + ph[0]) + 0.1 * math.sin(7 * math.atan2(z - c, x - c) + ph[1]))
            if d > rr:
                continue
            h = 0
            for px, pz, k in picos:
                dp = math.hypot(x - px, z - pz)
                h = max(h, H * k * max(0, 1 - dp / (R * 0.75)) ** 1.6)
            h = max(h, 4 * (1 - d / rr))
            h += 2 * math.sin(x * 0.7 + ph[2]) * math.sin(z * 0.6 + ph[3])
            fundo = MAR - int(4 + 28 * (1 - d / rr) ** 0.8)
            topo = MAR + int(h)
            for y in range(max(0, fundo), topo + 1):
                azul = math.sin(x * 0.4 + y * 0.3 + ph[0]) * math.sin(z * 0.35 - y * 0.2 + ph[1]) > 0.55
                if y >= topo - 1 and y > MAR:
                    nm = 'snow_block'
                else:
                    nm = 'blue_ice' if azul else 'packed_ice'
                t.set(x, y, z, nm)
    t.save(nome, size_min=[W, 1, W])


def arco(nome, seed):
    r = random.Random(seed)
    t = Template()
    L = r.randint(34, 46)
    Hh = r.randint(26, 36)
    esp = r.randint(5, 7)
    W = L + 12
    camadas = ['sandstone', 'smooth_sandstone', 'sandstone', 'terracotta', 'sandstone', 'orange_terracotta']
    for x in range(W):
        u = (x - 6) / L
        for y in range(0, Hh + esp + 4):
            for z in range(0, esp + 6):
                # pilares nas pontas + arco parabólico em cima
                arco_y = Hh * (1 - (2 * u - 1) ** 2) if 0 <= u <= 1 else -99
                pilar = (u < 0.12 or u > 0.88) and y <= Hh
                tampo = arco_y - 1 <= y <= arco_y + esp
                dz = abs(z - (esp + 6) / 2)
                larg = esp / 2 + 1.5 * (1 if pilar else 0) - (0.6 if tampo and not pilar else 0)
                if (pilar or tampo) and dz <= larg + r.uniform(-0.6, 0.6):
                    t.set(x, y, z, camadas[(y // 3) % len(camadas)])
    t.save(nome)


def estrutura_simples(nome, templates, biomas_tag, spacing, sep, salt, start, heightmap="WORLD_SURFACE_WG"):
    save(f'data/{NS}/worldgen/template_pool/{nome}.json', {
        "elements": [{"element": {"element_type": "minecraft:single_pool_element", "location": f"{NS}:{n}",
                                  "processors": {"processors": []}, "projection": "rigid"}, "weight": 1} for n in templates],
        "fallback": "minecraft:empty"})
    save(f'data/{NS}/worldgen/structure/{nome}.json', {
        "type": "minecraft:jigsaw", "biomes": biomas_tag, "max_distance_from_center": 80,
        "project_start_to_heightmap": heightmap, "size": 1, "spawn_overrides": {},
        "start_height": {"absolute": start}, "start_pool": f"{NS}:{nome}",
        "step": "surface_structures", "terrain_adaptation": "none", "use_expansion_hack": False})
    save(f'data/{NS}/worldgen/structure_set/{nome}.json', {
        "placement": {"type": "minecraft:random_spread", "salt": salt, "separation": sep, "spacing": spacing},
        "structures": [{"structure": f"{NS}:{nome}", "weight": 1}]})


ices = []
for v in range(3):
    iceberg(f'iceberg/colossal_{v}', 500 + v)
    ices.append(f'iceberg/colossal_{v}')
save(f'data/{NS}/tags/worldgen/biome/tem_iceberg.json', {"values": [f"{NS}:mar_glacial"]})
estrutura_simples('iceberg_colossal', ices, f"#{NS}:tem_iceberg", 5, 2, 66001, -32)
arcos = []
for v in range(2):
    arco(f'arco_arenito/arco_{v}', 700 + v)
    arcos.append(f'arco_arenito/arco_{v}')
save(f'data/{NS}/tags/worldgen/biome/tem_arco.json', {"values": [f"{NS}:deserto_colossal", f"{NS}:canions"]})
estrutura_simples('arco_arenito', arcos, f"#{NS}:tem_arco", 9, 4, 66002, -4)
print('icebergs e arcos ok')


# =================================================== lajes / camadas para suavizar degraus do terreno
def suavizar(nome, sobre, bloco):
    vizinho = {"type": "minecraft:any_of", "predicates": [
        {"type": "minecraft:solid", "offset": o} for o in ([1, 0, 0], [-1, 0, 0], [0, 0, 1], [0, 0, -1])]}
    save(f'data/{NS}/worldgen/configured_feature/{nome}.json', {"type": "minecraft:simple_block", "config": {
        "to_place": {"type": "minecraft:simple_state_provider", "state": bloco}}})
    save(f'data/{NS}/worldgen/placed_feature/{nome}.json', {"feature": f"{NS}:{nome}", "placement": [
        {"type": "minecraft:count", "count": 160}, {"type": "minecraft:in_square"},
        {"type": "minecraft:heightmap", "heightmap": "MOTION_BLOCKING_NO_LEAVES"}, {"type": "minecraft:biome"},
        {"type": "minecraft:block_predicate_filter", "predicate": {"type": "minecraft:all_of", "predicates": [
            {"type": "minecraft:matching_blocks", "blocks": "minecraft:air"},
            {"type": "minecraft:matching_blocks", "offset": [0, -1, 0], "blocks": sobre},
            vizinho]}}]})
    return f'{NS}:{nome}'


LAJE = lambda n: {"Name": f"minecraft:{n}", "Properties": {"type": "bottom", "waterlogged": "false"}}
S1 = suavizar('laje_pedra', ["minecraft:stone", "minecraft:gravel"], LAJE('stone_slab'))
S2 = suavizar('laje_andesito', ["minecraft:andesite"], LAJE('andesite_slab'))
S3 = suavizar('laje_tufo', ["minecraft:tuff"], LAJE('tuff_slab'))
S4 = suavizar('laje_areia', ["minecraft:sand", "minecraft:sandstone"], LAJE('smooth_sandstone_slab'))
S5 = suavizar('laje_areia_vermelha', ["minecraft:red_sand", "minecraft:terracotta", "minecraft:orange_terracotta"], LAJE('smooth_red_sandstone_slab'))
S6 = suavizar('camada_neve', ["minecraft:snow_block", "minecraft:packed_ice"], {"Name": "minecraft:snow", "Properties": {"layers": "4"}})
S7 = suavizar('laje_musgo', ["minecraft:mossy_cobblestone", "minecraft:moss_block"], LAJE('mossy_cobblestone_slab'))
S8 = suavizar('tapete_musgo', ["minecraft:grass_block", "minecraft:podzol", "minecraft:coarse_dirt"], {"Name": "minecraft:moss_carpet"})
LAJES = {'picos_rochosos': [S1, S2, S3, S6], 'montanhas_geladas': [S1, S6], 'tundra_gelada': [S6],
         'deserto_colossal': [S4], 'canions': [S5, S4], 'floresta_jurassica': [S1, S7, S8], 'vale_nebuloso': [S1, S2, S7, S8],
         'planalto_mistico': [S1, S7], 'savana_ancestral': [S1, S2]}
ORD = [S1, S2, S3, S4, S5, S6, S7, S8]
for bio, lst in LAJES.items():
    p = f'data/{NS}/worldgen/biome/{bio}.json'
    b = lo(p)
    b['features'][9] += [x for x in ORD if x in lst]
    save(p, b)
print('lajes ok')
