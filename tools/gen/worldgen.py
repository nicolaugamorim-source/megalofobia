import json, copy, os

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


def sp(t, w, lo, hi):
    return {"type": f"minecraft:{t}", "maxCount": hi, "minCount": lo, "weight": w}


MONSTROS = [sp('spider', 100, 4, 4), sp('zombie', 95, 4, 4), sp('skeleton', 100, 4, 4),
            sp('creeper', 100, 4, 4), sp('enderman', 15, 1, 2), sp('witch', 5, 1, 1)]

MUSICA = {
    "creative": {"max_delay": 24000, "min_delay": 12000, "sound": "minecraft:music.creative"},
    "default": {"max_delay": 24000, "min_delay": 12000, "sound": "minecraft:music.game"},
    "underwater": {"max_delay": 24000, "min_delay": 12000, "sound": "minecraft:music.under_water"},
}

# nome: (bioma vanilla base, atributos, efeitos, spawners, temperatura)
BIOMAS = {
    'abismo_profundo': dict(
        base='deep_ocean',
        attributes={
            "minecraft:audio/background_music": MUSICA,
            "minecraft:audio/ambient_sounds": {
                "additions": {"sound": "minecraft:entity.elder_guardian.ambient", "tick_chance": 0.0007}
            },
            "minecraft:visual/sky_color": "#4f9fb8",
            "minecraft:visual/fog_color": "#8fc9cf",
            "minecraft:visual/water_fog_color": "#01060d",
            "minecraft:visual/water_fog_end_distance": {"argument": 0.45, "modifier": "multiply"},
        },
        effects={"water_color": "#0b2347"},
        spawners={
            "water_creature": [sp('squid', 10, 1, 2), sp('dolphin', 3, 1, 3), sp('nautilus', 4, 1, 1)],
            "underground_water_creature": [sp('glow_squid', 10, 1, 2)],
            "water_ambient": [sp('cod', 10, 3, 5)],
            "monster": [sp('drowned', 8, 1, 1)],
        }),
    'mar_raso': dict(
        base='lukewarm_ocean',
        attributes={
            "minecraft:audio/background_music": MUSICA,
            "minecraft:visual/sky_color": "#6cc9c0",
            "minecraft:visual/fog_color": "#a9e3d9",
            "minecraft:visual/water_fog_color": "#06363d",
            "minecraft:visual/water_fog_end_distance": {"argument": 0.7, "modifier": "multiply"},
        },
        effects={"water_color": "#1fb5a8"},
        spawners={
            "water_creature": [sp('dolphin', 6, 2, 3), sp('squid', 3, 1, 2)],
            "water_ambient": [sp('cod', 10, 3, 5), sp('salmon', 5, 2, 4), sp('pufferfish', 4, 1, 2)],
            "monster": [sp('drowned', 5, 1, 1)],
        }),
    'planicie_colossal': dict(
        base='plains',
        attributes={
            "minecraft:visual/sky_color": "#7fd6c8",
            "minecraft:visual/fog_color": "#b6efe2",
        },
        effects={"water_color": "#2ec4b6", "grass_color": "#a56be0", "foliage_color": "#6a3fb0",
                 "dry_foliage_color": "#5a3b7a"},
        spawners={
            "creature": [sp('llama', 8, 2, 3), sp('horse', 5, 2, 3), sp('sheep', 8, 2, 4), sp('cow', 6, 2, 4)],
            "monster": MONSTROS,
        }),
    'floresta_gigante': dict(
        base='dark_forest',
        attributes={
            "minecraft:visual/sky_color": "#5f8fa8",
            "minecraft:visual/fog_color": "#6f7f8f",
            "minecraft:visual/fog_start_distance": 6.0,
            "minecraft:visual/fog_end_distance": 72.0,
            "minecraft:visual/ambient_particles": [
                {"particle": {"type": "minecraft:white_ash"}, "probability": 0.02}
            ],
        },
        effects={"water_color": "#2ec4b6", "grass_color": "#5e3fa3", "foliage_color": "#3a1f7a",
                 "dry_foliage_color": "#3b2a5a"},
        spawners={
            "creature": [sp('pig', 8, 2, 4), sp('chicken', 8, 2, 4)],
            "monster": [sp('spider', 140, 2, 3), sp('zombie', 80, 2, 4), sp('skeleton', 80, 2, 4),
                        sp('creeper', 80, 2, 4), sp('enderman', 20, 1, 1)],
        }),
    'picos_monoliticos': dict(
        base='stony_peaks',
        attributes={
            "minecraft:visual/sky_color": "#8a7fd6",
            "minecraft:visual/fog_color": "#c9c3f0",
        },
        effects={"water_color": "#2ec4b6", "grass_color": "#8f6bd0", "foliage_color": "#6a3fb0"},
        spawners={
            "creature": [sp('goat', 10, 1, 2)],
            "monster": MONSTROS,
        }),
}

CATEGORIAS = ["ambient", "axolotls", "creature", "misc", "monster", "underground_water_creature",
              "water_ambient", "water_creature"]

for nome, cfg in BIOMAS.items():
    b = load(f'worldgen/biome/{cfg["base"]}.json')
    attrs = {k: v for k, v in b['attributes'].items() if k == "minecraft:audio/background_music"}
    attrs.update(cfg['attributes'])
    b['attributes'] = dict(sorted(attrs.items()))
    b['effects'] = cfg['effects']
    spawners = {c: [] for c in CATEGORIAS}
    spawners['ambient'] = [sp('bat', 10, 8, 8)]
    spawners.update(cfg['spawners'])
    b['spawners'] = spawners
    b['spawn_costs'] = {}
    b['temperature'] = 0.6
    b['downfall'] = 0.6
    b['has_precipitation'] = True
    save(f'data/{NS}/worldgen/biome/{nome}.json', b)

# ---------------- Clima (multi_noise) ----------------
F = [-2.0, 2.0]


def par(cont=F, ero=F, hum=F):
    return {"continentalness": cont, "depth": 0.0, "erosion": ero, "humidity": hum,
            "offset": 0.0, "temperature": F, "weirdness": F}


biome_source = {"type": "minecraft:multi_noise", "biomes": [
    {"biome": f"{NS}:abismo_profundo", "parameters": par(cont=[-2.0, -0.4])},
    {"biome": f"{NS}:mar_raso", "parameters": par(cont=[-0.4, 0.15])},
    {"biome": f"{NS}:picos_monoliticos", "parameters": par(cont=[0.15, 2.0], ero=[-2.0, -0.35])},
    {"biome": f"{NS}:floresta_gigante", "parameters": par(cont=[0.15, 2.0], ero=[-0.35, 2.0], hum=[0.1, 2.0])},
    {"biome": f"{NS}:planicie_colossal", "parameters": par(cont=[0.15, 2.0], ero=[-0.35, 2.0], hum=[-2.0, 0.1])},
]}

# ---------------- Terreno ----------------
ns = load('worldgen/noise_settings/overworld.json')
ns['sea_level'] = 80
ns['spawn_target'] = [{"continentalness": [0.3, 1.0], "depth": 0.0, "erosion": [-1.0, -0.2],
                       "humidity": [-1.0, 1.0], "offset": 0.0, "temperature": [-1.0, 1.0],
                       "weirdness": [-1.0, 1.0]}]


def regra_superficie(bioma, topo, baixo):
    return {"type": "minecraft:condition",
            "if_true": {"type": "minecraft:biome", "biome_is": [f"{NS}:{bioma}"]},
            "then_run": {"type": "minecraft:sequence", "sequence": [
                {"type": "minecraft:condition",
                 "if_true": {"type": "minecraft:stone_depth", "add_surface_depth": False, "offset": 0,
                             "secondary_depth_range": 0, "surface_type": "floor"},
                 "then_run": {"type": "minecraft:block", "result_state": {"Name": topo}}},
                {"type": "minecraft:condition",
                 "if_true": {"type": "minecraft:stone_depth", "add_surface_depth": True, "offset": 0,
                             "secondary_depth_range": 0, "surface_type": "floor"},
                 "then_run": {"type": "minecraft:block", "result_state": {"Name": baixo}}},
            ]}}


extra = {"type": "minecraft:condition", "if_true": {"type": "minecraft:above_preliminary_surface"},
         "then_run": {"type": "minecraft:sequence", "sequence": [
             regra_superficie('abismo_profundo', 'minecraft:smooth_basalt', 'minecraft:tuff'),
             regra_superficie('mar_raso', 'minecraft:sand', 'minecraft:sandstone'),
             regra_superficie('picos_monoliticos', 'minecraft:calcite', 'minecraft:tuff'),
         ]}}
ns['surface_rule']['sequence'].insert(1, extra)
save(f'data/{NS}/worldgen/noise_settings/talassa.json', ns)

# ---------------- World preset ----------------
wp = load('worldgen/world_preset/normal.json')
wp['dimensions']['minecraft:overworld']['generator'] = {
    "type": "minecraft:noise", "biome_source": biome_source, "settings": f"{NS}:talassa"}
save(f'data/{NS}/worldgen/world_preset/talassa.json', wp)
save('data/minecraft/tags/worldgen/world_preset/normal.json', {"values": [f"{NS}:talassa"]})

# ---------------- Tags de biomas ----------------
TODOS = [f"{NS}:{n}" for n in BIOMAS]
TERRA = [f"{NS}:planicie_colossal", f"{NS}:floresta_gigante", f"{NS}:picos_monoliticos"]
MAR = [f"{NS}:abismo_profundo", f"{NS}:mar_raso"]
save(f'data/{NS}/tags/worldgen/biome/planeta.json', {"values": TODOS})
save(f'data/{NS}/tags/worldgen/biome/tem_estrutura/monolito.json',
     {"values": [f"{NS}:picos_monoliticos", f"{NS}:planicie_colossal"]})
save(f'data/{NS}/tags/worldgen/biome/tem_estrutura/esqueleto_terra.json',
     {"values": [f"{NS}:planicie_colossal", f"{NS}:floresta_gigante"]})
save(f'data/{NS}/tags/worldgen/biome/tem_estrutura/esqueleto_mar.json', {"values": MAR})
save(f'data/{NS}/tags/worldgen/biome/tem_estrutura/tita.json', {"values": [f"{NS}:abismo_profundo"]})
save(f'data/{NS}/tags/worldgen/biome/tem_estrutura/anel.json', {"values": MAR})
# progressão vanilla (Nether/End) continua possível
for t, vals in [('has_structure/stronghold', TERRA), ('has_structure/mineshaft', TODOS),
                ('has_structure/ruined_portal_standard', TERRA),
                ('has_structure/shipwreck', MAR), ('stronghold_biased_to', TERRA)]:
    save(f'data/minecraft/tags/worldgen/biome/{t}.json', {"values": vals})

print('worldgen ok')
