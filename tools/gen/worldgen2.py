import json, copy, os, shutil

REF = '/home/claude/ref/data/data/minecraft'
OUT = '/home/claude/mod/src'
NS = 'megalo'


def load(p):
    return json.load(open(os.path.join(REF, p)))


def save(rel, obj):
    p = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)


# ---------- transformação dos density functions (terreno 1.33x mais alto) ----------
STRETCH = 2.35
TOP = 640


def transform(n):
    if isinstance(n, dict):
        n = {k: transform(v) for k, v in n.items()}
        if n.get('type') == 'minecraft:y_clamped_gradient':
            if n['from_y'] == -64 and n['to_y'] == 320 and n['from_value'] == 1.5:
                n['from_y'], n['to_y'] = int(63 - 127 * STRETCH), int(63 + 257 * STRETCH)  # pivô no nível do mar
            elif n['to_y'] - n['from_y'] == 16 and n['from_value'] == 1.0 and n['to_value'] == 0.0:
                n['from_y'], n['to_y'] = TOP - 16, TOP     # teto do terreno
        if n.get('type') == 'minecraft:add' and n.get('argument1') == 128.0 and isinstance(n.get('argument2'), dict) \
                and n['argument2'].get('argument1') == -128.0 * STRETCH:
            n['argument1'] = 63 + 65 * STRETCH
        if n.get('type') == 'minecraft:mul' and n.get('argument1') == -128.0:
            n['argument1'] = -128.0 * STRETCH
        if n.get('type') == 'minecraft:clamp' and n.get('max') == 320.0:
            n['max'] = float(TOP)
        return n
    if isinstance(n, list):
        return [transform(v) for v in n]
    if isinstance(n, str) and n.startswith('minecraft:overworld_large_biomes/'):
        return n.replace('minecraft:overworld_large_biomes/', f'{NS}:ymir/')
    return n


for f in ['depth', 'factor', 'jaggedness', 'offset', 'sloped_cheese', 'erosion']:
    dfn = transform(load(f'worldgen/density_function/overworld_large_biomes/{f}.json'))
    save(f'data/{NS}/worldgen/density_function/ymir/{f}.json', dfn)
# mais terra: continentes deslocados para cima (oceanos continuam grandes, mas há mais continente)
save(f'data/{NS}/worldgen/density_function/ymir/continents.json', {
    "type": "minecraft:add", "argument1": 0.12,
    "argument2": load('worldgen/density_function/overworld_large_biomes/continents.json')})

# fossa abissal: onde a continentalidade é muito baixa, escava até y≈-45
fossa_mask = {"type": "minecraft:clamp", "min": 0.0, "max": 1.0, "input": {
    "type": "minecraft:mul", "argument1": -5.0,
    "argument2": {"type": "minecraft:add", "argument1": 0.5, "argument2": f"{NS}:ymir/continents"}}}
save(f'data/{NS}/worldgen/density_function/ymir/fossa.json', {
    "type": "minecraft:mul", "argument1": {"type": "minecraft:cache_2d", "argument": fossa_mask},
    "argument2": {"type": "minecraft:y_clamped_gradient", "from_y": -50, "to_y": -36,
                  "from_value": 0.0, "to_value": -4.0}})

ns = transform(load('worldgen/noise_settings/large_biomes.json'))
ns['noise']['height'] = TOP + 64
r = ns['noise_router']
r['final_density'] = {"type": "minecraft:add", "argument1": r['final_density'], "argument2": f"{NS}:ymir/fossa"}
r['preliminary_surface_level']['density'] = {"type": "minecraft:add",
                                             "argument1": r['preliminary_surface_level']['density'],
                                             "argument2": f"{NS}:ymir/fossa"}
r['preliminary_surface_level']['lower_bound'] = -64
ns['spawn_target'] = [{"continentalness": [0.05, 1.0], "depth": 0.0, "erosion": [-0.2, 0.8],
                       "humidity": [-1.0, 1.0], "offset": 0.0, "temperature": [-1.0, 1.0],
                       "weirdness": [-1.0, 1.0]}]
ns['disable_mob_generation'] = True

MAPA = {
    'desert': 'deserto_colossal', 'badlands': 'canions', 'eroded_badlands': 'canions', 'wooded_badlands': 'canions',
    'frozen_peaks': 'montanhas_geladas', 'jagged_peaks': 'montanhas_geladas', 'snowy_slopes': 'montanhas_geladas',
    'stony_peaks': 'picos_rochosos', 'snowy_plains': 'tundra_gelada', 'ice_spikes': 'tundra_gelada',
    'frozen_ocean': 'mar_glacial', 'deep_frozen_ocean': 'mar_glacial', 'savanna': 'savana_ancestral',
    'savanna_plateau': 'savana_ancestral', 'windswept_savanna': 'savana_ancestral', 'jungle': 'floresta_jurassica',
    'old_growth_pine_taiga': 'vale_nebuloso', 'old_growth_spruce_taiga': 'vale_nebuloso', 'cherry_grove': 'planalto_mistico',
    'deep_ocean': 'fossa_abissal', 'warm_ocean': 'oceano_antigo', 'lukewarm_ocean': 'oceano_antigo', 'river': 'rio_largo',
    'frozen_river': 'rio_largo', 'beach': 'oceano_antigo',
}


def remap(n):
    if isinstance(n, dict):
        n = {k: remap(v) for k, v in n.items()}
        if n.get('type') == 'minecraft:biome':
            lst = n['biome_is'] if isinstance(n['biome_is'], list) else [n['biome_is']]
            extra = [f'{NS}:{MAPA[b.split(":")[1]]}' for b in lst if b.split(':')[1] in MAPA]
            n['biome_is'] = sorted(set(lst + extra))
        return n
    if isinstance(n, list):
        return [remap(v) for v in n]
    return n


ns['surface_rule'] = remap(ns['surface_rule'])



def regra(biomas, topo, baixo, extra_cond=None):
    cond_topo = {"type": "minecraft:stone_depth", "add_surface_depth": False, "offset": 0,
                 "secondary_depth_range": 0, "surface_type": "floor"}
    seq = [{"type": "minecraft:condition", "if_true": cond_topo,
            "then_run": {"type": "minecraft:block", "result_state": {"Name": topo}}},
           {"type": "minecraft:condition",
            "if_true": {"type": "minecraft:stone_depth", "add_surface_depth": True, "offset": 0,
                        "secondary_depth_range": 0, "surface_type": "floor"},
            "then_run": {"type": "minecraft:block", "result_state": {"Name": baixo}}}]
    inner = {"type": "minecraft:sequence", "sequence": seq}
    if extra_cond:
        inner = {"type": "minecraft:condition", "if_true": extra_cond, "then_run": inner}
    return {"type": "minecraft:condition",
            "if_true": {"type": "minecraft:biome", "biome_is": [f"{NS}:{b}" for b in biomas]},
            "then_run": inner}


acima = lambda y: {"type": "minecraft:y_above", "anchor": {"absolute": y}, "surface_depth_multiplier": 0,
                   "add_stone_depth": False}
extra = {"type": "minecraft:condition", "if_true": {"type": "minecraft:above_preliminary_surface"},
         "then_run": {"type": "minecraft:sequence", "sequence": [
             regra(['fossa_abissal'], 'minecraft:smooth_basalt', 'minecraft:tuff'),
             regra(['picos_rochosos'], 'minecraft:snow_block', 'minecraft:packed_ice', acima(330)),
             regra(['floresta_jurassica', 'vale_nebuloso', 'planalto_mistico'], 'minecraft:snow_block',
                   'minecraft:stone', acima(420)),
         ]}}

# ---------- estratos de rocha nas encostas (as faces das montanhas deixam de ser só stone) ----------
import random as _rnd
_rnd.seed(26)


def estratos(biomas_, paleta, y0=70, y1=448, esp=(4, 9)):
    camadas = []
    y = y1
    while y > y0:
        camadas.append((y, _rnd.choices([b for b, w in paleta], [w for b, w in paleta])[0]))
        y -= _rnd.randint(*esp)
    seq = [{"type": "minecraft:condition",
            "if_true": {"type": "minecraft:y_above", "anchor": {"absolute": yy}, "surface_depth_multiplier": 1,
                        "add_stone_depth": True},
            "then_run": blk if isinstance(blk, dict) else {"type": "minecraft:block", "result_state": {"Name": f"minecraft:{blk}"}}}
           for yy, blk in camadas]
    profundo = {"type": "minecraft:not", "invert": {"type": "minecraft:stone_depth", "add_surface_depth": True,
                                                    "offset": 0, "secondary_depth_range": 0, "surface_type": "floor"}}
    return {"type": "minecraft:condition",
            "if_true": {"type": "minecraft:biome", "biome_is": [f"{NS}:{b}" for b in biomas_]},
            "then_run": {"type": "minecraft:condition", "if_true": profundo,
                         "then_run": {"type": "minecraft:sequence", "sequence": seq}}}


ROCHA = [('stone', 10), ('andesite', 6), ('tuff', 4), ('calcite', 2), ('diorite', 2), ('granite', 1),
         ('dripstone_block', 1), ('cobblestone', 1), ('gravel', 1)]
GELO = [('stone', 8), ('andesite', 5), ('calcite', 4), ('tuff', 3), ('packed_ice', 2), ('diorite', 2)]
VERDE = [('stone', 10), ('andesite', 6), ('tuff', 4), ('granite', 2), ('mossy_cobblestone', 1), ('dirt', 1)]
AREIA = [('sandstone', 8), ('smooth_sandstone', 3), ('terracotta', 2), ('stone', 3), ('yellow_terracotta', 1)]
ESTRATOS = [
    estratos(['picos_rochosos'], ROCHA),
    estratos(['montanhas_geladas', 'tundra_gelada'], GELO),
    estratos(['floresta_jurassica', 'vale_nebuloso', 'planalto_mistico', 'savana_ancestral', 'rio_largo'], VERDE, y0=60),
    estratos(['deserto_colossal'], AREIA, y0=55),
    {"type": "minecraft:condition", "if_true": {"type": "minecraft:biome", "biome_is": [f"{NS}:canions"]},
     "then_run": {"type": "minecraft:condition", "if_true": {"type": "minecraft:y_above", "anchor": {"absolute": 50},
                  "surface_depth_multiplier": 0, "add_stone_depth": False}, "then_run": {"type": "minecraft:bandlands"}}},
]
# gradiente de altitude no topo: relva -> terra grossa/cascalho -> rocha -> neve
TOPO_ALT = {"type": "minecraft:condition",
            "if_true": {"type": "minecraft:biome", "biome_is": [f"{NS}:{b}" for b in ['picos_rochosos', 'vale_nebuloso', 'floresta_jurassica', 'planalto_mistico', 'savana_ancestral']]},
            "then_run": {"type": "minecraft:condition", "if_true": {"type": "minecraft:stone_depth", "add_surface_depth": False, "offset": 0, "secondary_depth_range": 0, "surface_type": "floor"},
                         "then_run": {"type": "minecraft:sequence", "sequence": [
                             {"type": "minecraft:condition", "if_true": acima(420), "then_run": {"type": "minecraft:block", "result_state": {"Name": "minecraft:snow_block"}}},
                             {"type": "minecraft:condition", "if_true": acima(340), "then_run": {"type": "minecraft:sequence", "sequence": [
                                 {"type": "minecraft:condition", "if_true": {"type": "minecraft:noise_threshold", "noise": "minecraft:surface", "min_threshold": 0.0, "max_threshold": 9.0}, "then_run": {"type": "minecraft:block", "result_state": {"Name": "minecraft:snow_block"}}},
                                 {"type": "minecraft:block", "result_state": {"Name": "minecraft:stone"}}]}},
                             {"type": "minecraft:condition", "if_true": acima(270), "then_run": {"type": "minecraft:sequence", "sequence": [
                                 {"type": "minecraft:condition", "if_true": {"type": "minecraft:noise_threshold", "noise": "minecraft:surface", "min_threshold": 0.2, "max_threshold": 9.0}, "then_run": {"type": "minecraft:block", "result_state": {"Name": "minecraft:gravel"}}},
                                 {"type": "minecraft:condition", "if_true": {"type": "minecraft:noise_threshold", "noise": "minecraft:surface", "min_threshold": -0.3, "max_threshold": 0.2}, "then_run": {"type": "minecraft:block", "result_state": {"Name": "minecraft:andesite"}}},
                                 {"type": "minecraft:block", "result_state": {"Name": "minecraft:stone"}}]}},
                             {"type": "minecraft:condition", "if_true": acima(210), "then_run": {"type": "minecraft:sequence", "sequence": [
                                 {"type": "minecraft:condition", "if_true": {"type": "minecraft:noise_threshold", "noise": "minecraft:surface", "min_threshold": 0.1, "max_threshold": 9.0}, "then_run": {"type": "minecraft:block", "result_state": {"Name": "minecraft:coarse_dirt"}}},
                                 {"type": "minecraft:condition", "if_true": {"type": "minecraft:noise_threshold", "noise": "minecraft:surface", "min_threshold": -0.4, "max_threshold": -0.1}, "then_run": {"type": "minecraft:block", "result_state": {"Name": "minecraft:gravel"}}}]}},
                         ]}}}
extra['then_run']['sequence'].insert(0, TOPO_ALT)
extra['then_run']['sequence'] += ESTRATOS
ns['surface_rule']['sequence'].insert(1, extra)
save(f'data/{NS}/worldgen/noise_settings/ymir.json', ns)

# ---------- altura de construção máxima ----------
dt = load('dimension_type/overworld.json')
dt['min_y'] = -2032
dt['height'] = 4064
dt['logical_height'] = 4064
dt['attributes']['minecraft:visual/cloud_height'] = 560.33
save('data/minecraft/dimension_type/overworld.json', dt)

# ---------- biomas ----------
MUSICA = load('worldgen/biome/deep_ocean.json')['attributes']['minecraft:audio/background_music']
CATS = ["ambient", "axolotls", "creature", "misc", "monster", "underground_water_creature",
        "water_ambient", "water_creature"]
BIOMAS = {
    'floresta_jurassica': ('jungle', {
        "minecraft:visual/sky_color": "#86b6e8", "minecraft:visual/fog_color": "#cfe3e6",
        "minecraft:visual/fog_start_distance": 20.0, "minecraft:visual/fog_end_distance": 160.0},
        {"water_color": "#3fa7c4", "grass_color": "#59c93c", "foliage_color": "#2f9e2a"}, 0.95, 0.9),
    'vale_nebuloso': ('old_growth_pine_taiga', {
        "minecraft:visual/sky_color": "#9ab2cc", "minecraft:visual/fog_color": "#b9c7cf",
        "minecraft:visual/fog_start_distance": 4.0, "minecraft:visual/fog_end_distance": 70.0,
        "minecraft:visual/ambient_particles": [{"particle": {"type": "minecraft:white_ash"}, "probability": 0.015}]},
        {"water_color": "#3f76e4", "grass_color": "#6fae4f", "foliage_color": "#4b8f3a"}, 0.3, 0.8),
    'planalto_mistico': ('cherry_grove', {
        "minecraft:visual/sky_color": "#a9c4f0", "minecraft:visual/fog_color": "#e8d9f0",
        "minecraft:visual/ambient_particles": [{"particle": {"type": "minecraft:end_rod"}, "probability": 0.0015}]},
        {"water_color": "#5db7de", "grass_color": "#8fd15f", "foliage_color": "#6cbf4a"}, 0.5, 0.8),
    'picos_rochosos': ('stony_peaks', {
        "minecraft:visual/sky_color": "#9fc0f5", "minecraft:visual/fog_color": "#e6eef8"},
        {"water_color": "#3f76e4"}, 0.0, 0.5),
    'fossa_abissal': ('deep_ocean', {
        "minecraft:audio/ambient_sounds": {"additions": {"sound": "minecraft:entity.elder_guardian.ambient",
                                                         "tick_chance": 0.0006}},
        "minecraft:visual/sky_color": "#7ba4ff", "minecraft:visual/fog_color": "#c0d8ff",
        "minecraft:visual/water_fog_color": "#010812",
        "minecraft:visual/water_fog_end_distance": {"argument": 0.5, "modifier": "multiply"}},
        {"water_color": "#0d2c5a"}, 0.5, 0.5),
    'oceano_antigo': ('lukewarm_ocean', {
        "minecraft:visual/sky_color": "#7ba4ff", "minecraft:visual/fog_color": "#c0d8ff",
        "minecraft:visual/water_fog_color": "#0a3a52"},
        {"water_color": "#2b9ccf"}, 0.6, 0.5),
    'montanhas_geladas': ('frozen_peaks', {
        "minecraft:visual/sky_color": "#a9c8f5", "minecraft:visual/fog_color": "#eef4fb"},
        None, -0.7, 0.9),
    'tundra_gelada': ('ice_spikes', {
        "minecraft:visual/sky_color": "#b3cdf2", "minecraft:visual/fog_color": "#f0f6fc"},
        None, -0.6, 0.5),
    'mar_glacial': ('deep_frozen_ocean', {
        "minecraft:visual/sky_color": "#b3cdf2", "minecraft:visual/fog_color": "#eef4fb"},
        None, -0.5, 0.5),
    'deserto_colossal': ('desert', {
        "minecraft:visual/sky_color": "#8fbbe8", "minecraft:visual/fog_color": "#f0dfb8"},
        None, 2.0, 0.0),
    'canions': ('badlands', {
        "minecraft:visual/sky_color": "#8fb4e0", "minecraft:visual/fog_color": "#e8b98a"},
        None, 2.0, 0.0),
    'savana_ancestral': ('savanna_plateau', {
        "minecraft:visual/sky_color": "#8fb8e8", "minecraft:visual/fog_color": "#e6dcb8"},
        None, 1.5, 0.0),
    'rio_largo': ('river', {
        "minecraft:visual/sky_color": "#86b6e8", "minecraft:visual/fog_color": "#cfe3e6"},
        None, 0.5, 0.5),
}
for nome, (base, attrs, eff, temp, down) in BIOMAS.items():
    b = load(f'worldgen/biome/{base}.json')
    a = {"minecraft:audio/background_music": b['attributes'].get("minecraft:audio/background_music", MUSICA)}
    a.update(attrs)
    b['attributes'] = dict(sorted(a.items()))
    if eff is not None:
        b['effects'] = eff
    if nome in ('montanhas_geladas', 'tundra_gelada', 'mar_glacial', 'deserto_colossal', 'canions', 'savana_ancestral', 'rio_largo'):
        a = dict(b['attributes']); a.update(attrs); b['attributes'] = dict(sorted(a.items()))
    b['spawners'] = {c: [] for c in CATS}   # nenhum mob vanilla
    b['spawn_costs'] = {}
    b['temperature'] = temp
    b['downfall'] = down
    b['has_precipitation'] = temp < 1.0
    save(f'data/{NS}/worldgen/biome/{nome}.json', b)

F = [-2.0, 2.0]


def par(cont=F, ero=F, hum=F):
    return {"continentalness": cont, "depth": 0.0, "erosion": ero, "humidity": hum, "offset": 0.0,
            "temperature": F, "weirdness": F}


def par(cont=F, ero=F, hum=F, temp=F, weird=F):
    return {"continentalness": cont, "depth": 0.0, "erosion": ero, "humidity": hum, "offset": 0.0,
            "temperature": temp, "weirdness": weird}


entradas = []


def bio(nome, **k):
    entradas.append({"biome": f"{NS}:{nome}", "parameters": par(**k)})


FRIO, TEMP, QUENTE = [-2.0, -0.35], [-0.35, 0.3], [0.3, 2.0]
# oceanos
bio('mar_glacial', cont=[-2.0, -0.19], temp=FRIO)
bio('fossa_abissal', cont=[-2.0, -0.5], temp=[-0.35, 2.0])
bio('oceano_antigo', cont=[-0.5, -0.19], temp=[-0.35, 2.0])
# rios largos (vales de weirdness perto de 0)
bio('rio_largo', cont=[-0.19, 2.0], ero=[-0.2, 2.0], weird=[-0.06, 0.06])
for W in ([-2.0, -0.06], [0.06, 2.0]):
    bio('rio_largo', cont=[-0.19, -0.11], weird=W, ero=[-0.2, 2.0])  # foz larga junto à costa
    # montanhas
    bio('montanhas_geladas', cont=[-0.11, 2.0], ero=[-2.0, -0.45], temp=FRIO, weird=W)
    bio('canions', cont=[-0.11, 2.0], ero=[-2.0, -0.1], temp=QUENTE, hum=[-2.0, -0.1], weird=W)
    bio('picos_rochosos', cont=[-0.11, 2.0], ero=[-2.0, -0.45], temp=TEMP, weird=W)
    bio('picos_rochosos', cont=[-0.11, 2.0], ero=[-2.0, -0.45], temp=QUENTE, hum=[-0.1, 2.0], weird=W)
    # terras baixas
    bio('tundra_gelada', cont=[-0.11, 2.0], ero=[-0.45, 2.0], temp=FRIO, hum=[-2.0, 0.0], weird=W)
    bio('vale_nebuloso', cont=[-0.11, 2.0], ero=[-0.45, 2.0], temp=FRIO, hum=[0.0, 2.0], weird=W)
    bio('planalto_mistico', cont=[-0.11, 2.0], ero=[-0.45, 2.0], temp=TEMP, hum=[-2.0, -0.1], weird=W)
    bio('vale_nebuloso', cont=[-0.11, 2.0], ero=[-0.45, 2.0], temp=TEMP, hum=[-0.1, 0.25], weird=W)
    bio('floresta_jurassica', cont=[-0.11, 2.0], ero=[-0.45, 2.0], temp=TEMP, hum=[0.25, 2.0], weird=W)
    bio('deserto_colossal', cont=[-0.11, 2.0], ero=[-0.1, 2.0], temp=QUENTE, hum=[-2.0, -0.1], weird=W)
    bio('savana_ancestral', cont=[-0.11, 2.0], ero=[-0.45, 2.0], temp=QUENTE, hum=[-0.1, 0.25], weird=W)
    bio('floresta_jurassica', cont=[-0.11, 2.0], ero=[-0.45, 2.0], temp=QUENTE, hum=[0.25, 2.0], weird=W)
biome_source = {"type": "minecraft:multi_noise", "biomes": entradas}

# substitui o mundo "Normal" (não é preciso escolher tipo de mundo)
wp = load('worldgen/world_preset/normal.json')
wp['dimensions']['minecraft:overworld']['generator'] = {
    "type": "minecraft:noise", "biome_source": biome_source, "settings": f"{NS}:ymir"}
save('data/minecraft/worldgen/world_preset/normal.json', wp)

save(f'data/{NS}/tags/worldgen/biome/planeta.json', {"values": [f"{NS}:{n}" for n in BIOMAS]})
save(f'data/{NS}/tags/worldgen/biome/lula.json', {"values": [f"{NS}:fossa_abissal"]})
print('worldgen ok')
