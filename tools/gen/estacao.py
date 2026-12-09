"""Estação de Pesquisa — design original (bloco industrial de 2 pisos + varanda + estufa) melhorado:
mais detalhe exterior (pilares salientes, tubagens, painéis variados, toldo, equipamento no telhado),
interior de cápsula de pesquisa futurista (2 camas laranja) e estufa com plantações de comida."""
from nbtt import Template, be, String, NS
import random

random.seed(7)
t = Template()
O = 1                      # margem para os pilares salientes (x=-1 → 0)
FL, F2, RF = 10, 16, 21
PIL = {0, 5, 9, 14}


def S(x, y, z, nm, pr=None, nbt=None):
    t.set(x + O, y, z + O, nm, pr, nbt)


def G(x, y, z):
    return t.get(x + O, y, z + O)


def caixa(x0, x1, y0, y1, z0, z1, nome, props=None):
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            for z in range(z0, z1 + 1):
                S(x, y, z, nome, props)


def por(x, y, z, nm, pr=None, nbt=None):
    if G(x, y, z) in ('minecraft:air', None):
        S(x, y, z, nm, pr, nbt)


# ---------------- fundações
for x, z in [(0, 0), (0, 14), (14, 0), (14, 14), (7, 0), (7, 14), (0, 7), (14, 7), (22, 4), (22, 14), (18, 14)]:
    caixa(x, x, 0, FL - 1, z, z, 'polished_deepslate')

# ---------------- bloco principal
for x in range(0, 15):
    for z in range(0, 15):
        borda = x in (0, 14) or z in (0, 14)
        if borda:
            S(x, FL, z, 'polished_deepslate')
        elif (x + z) % 6 == 0:
            S(x, FL, z, 'sea_lantern' if x % 4 == 1 else 'light_gray_concrete')
        else:
            S(x, FL, z, 'smooth_quartz')
        S(x, F2, z, 'iron_block' if borda else 'smooth_quartz')
        S(x, RF, z, 'iron_block' if borda else 'smooth_stone')
        for y in list(range(FL + 1, F2)) + list(range(F2 + 1, RF)):
            if not borda:
                S(x, y, z, 'air')
                continue
            pilar = (x in PIL and z in (0, 14)) or (z in PIL and x in (0, 14))
            if pilar:
                S(x, y, z, 'iron_block')
            elif y in (FL + 1, F2 + 1):
                S(x, y, z, 'polished_deepslate')
            elif y in (F2 - 1, RF - 1):
                S(x, y, z, 'waxed_copper_grate' if (x + z) % 2 else 'cyan_terracotta')
            else:
                janela = z == 14 or (y in (FL + 2, FL + 3, F2 + 2, F2 + 3) and x not in (0, 14) and z == 0) \
                    or (x in (0, 14) and 3 <= z <= 11 and y in (FL + 2, FL + 3, F2 + 2, F2 + 3))
                S(x, y, z, 'light_blue_stained_glass' if janela else
                  random.choice(['light_gray_concrete', 'light_gray_concrete', 'white_concrete', 'smooth_quartz']))

# pilares salientes (contrafortes) → fachada com relevo
for (x, z, dx, dz) in [(0, 0, -1, 0), (0, 14, -1, 0), (14, 0, 1, 0), (5, 14, 0, 1), (9, 14, 0, 1),
                       (5, 0, 0, -1), (9, 0, 0, -1), (0, 5, -1, 0), (0, 9, -1, 0)]:
    for y in range(FL, RF + 1):
        S(x + dx, y, z + dz, 'polished_deepslate' if y in (FL, RF) else 'iron_block')
    S(x + dx, RF + 1, z + dz, 'lightning_rod')
    S(x + dx, F2, z + dz, 'waxed_copper_bulb', {'lit': 'true'})
# tubagens na parede oeste
for z in range(1, 14):
    if z not in (5, 9):
        S(-1, F2 - 1, z, 'lightning_rod', {'facing': 'south'})
for y in range(FL + 1, RF):
    S(-1, y, 2, 'lightning_rod')
# cornija do telhado
for x in range(-1, 16):
    for z in (-1, 15):
        if G(x, RF, z) is None:
            S(x, RF, z, 'polished_deepslate_slab', {'type': 'top'})
for z in range(0, 15):
    if G(-1, RF, z) is None:
        S(-1, RF, z, 'polished_deepslate_slab', {'type': 'top'})

# telhado: jardim, painéis solares, prato de antena, mastro
for x in range(0, 15):
    for z in range(0, 15):
        if x in (0, 14) or z in (0, 14):
            S(x, RF + 1, z, 'iron_bars')
        elif x <= 4 or z <= 3:
            S(x, RF, z, 'moss_block')
            rr = random.random()
            S(x, RF + 1, z, 'flowering_azalea' if rr < 0.15 else 'azalea' if rr < 0.3 else 'short_grass' if rr < 0.7 else 'moss_carpet')
        elif 6 <= x <= 12 and 5 <= z <= 8:
            S(x, RF + 1, z, 'daylight_detector')
caixa(10, 12, RF + 1, RF + 1, 10, 12, 'iron_block')
caixa(11, 11, RF + 1, RF + 9, 11, 11, 'iron_bars')
S(11, RF + 10, 11, 'lightning_rod')
S(11, RF + 8, 12, 'ochre_froglight')
S(7, RF + 1, 11, 'iron_block'); S(7, RF + 2, 11, 'lightning_rod', {'facing': 'up'})
for a, b2, f in ((1, 0, 'east'), (-1, 0, 'west'), (0, 1, 'south'), (0, -1, 'north')):
    S(7 + a, RF + 2, 11 + b2, 'iron_trapdoor', {'half': 'top', 'open': 'true', 'facing': f})

# ---------------- entrada (sul) com toldo e luzes
S(7, FL + 1, 14, 'waxed_copper_door', {'half': 'lower', 'facing': 'north'})
S(7, FL + 2, 14, 'waxed_copper_door', {'half': 'upper', 'facing': 'north'})
for x in range(5, 10):
    for z in (15, 16):
        if G(x, FL + 4, z) is None:
            S(x, FL + 4, z, 'polished_deepslate_slab', {'type': 'top'})
S(6, FL + 3, 15, 'end_rod', {'facing': 'down'}); S(8, FL + 3, 15, 'end_rod', {'facing': 'down'})
for z in (15, 16, 17):
    S(7, FL, z, 'polished_deepslate')
    S(6, FL, z, 'iron_trapdoor', {'half': 'top'}); S(8, FL, z, 'iron_trapdoor', {'half': 'top'})

# ---------------- varanda do piso 2
for x in range(2, 13):
    for z in range(15, 18):
        if G(x, F2, z) is None:
            S(x, F2, z, 'smooth_stone_slab', {'type': 'top'})
        if (z == 17 or x in (2, 12)) and G(x, F2 + 1, z) is None:
            S(x, F2 + 1, z, 'iron_bars')
for y in (F2 + 1, F2 + 2):
    S(7, y, 14, 'air')
S(3, F2 + 1, 16, 'potted_azalea_bush'); S(11, F2 + 1, 16, 'potted_azalea_bush'); S(10, F2 + 1, 16, 'lantern')

# ---------------- escada interior (oeste)
for i in range(6):
    for x in (1, 2):
        S(x, FL + 1 + i, 12 - i, 'polished_deepslate_stairs', {'facing': 'north'})
        for h in range(1, 4):
            if FL + 1 + i + h < RF:
                S(x, FL + 1 + i + h, 12 - i, 'air')
for z in range(6, 13):
    for x in (1, 2):
        if G(x, F2, z) == 'minecraft:smooth_quartz':
            S(x, F2, z, 'air')
for z in range(7, 13):
    S(3, F2 + 1, z, 'iron_bars')

# ---------------- ligação à estufa (leste)
for z in (8, 9, 10):
    for y in (FL + 1, FL + 2, FL + 3):
        S(14, y, z, 'air')

# ---------------- ESTUFA com plantações de comida
for x in range(15, 23):
    for z in range(4, 15):
        borda = x == 22 or z in (4, 14)
        S(x, FL, z, 'polished_deepslate' if borda else 'farmland', None if borda else {'moisture': '7'})
        topo = x in (15, 22) or z in (4, 14) or x == 18
        S(x, FL + 5, z, 'waxed_weathered_cut_copper' if topo else 'glass')
        for y in range(FL + 1, FL + 5):
            if borda:
                canto = (x == 22 and z in (4, 9, 14)) or (z in (4, 14) and x in (18, 22))
                S(x, y, z, 'waxed_weathered_cut_copper' if canto else 'glass')
            else:
                S(x, y, z, 'air')
culturas = [('wheat', 7), ('carrots', 7), ('potatoes', 7), ('beetroots', 3)]
for x in range(16, 22):
    for z in range(5, 14):
        if z == 9:
            S(x, FL, z, 'water')
            continue
        if z in (5, 6):
            S(x, FL, z, 'grass_block'); S(x, FL + 1, z, 'sweet_berry_bush', {'age': '3'})
            continue
        nome, mx = culturas[(x + (z > 9)) % len(culturas)]
        S(x, FL + 1, z, nome, {'age': str(random.randint(mx - 2, mx))})
S(16, FL, 13, 'moss_block'); S(16, FL + 1, 13, 'composter')
for x, z in ((17, 8), (20, 8), (17, 10), (20, 10)):
    S(x, FL + 4, z, 'iron_chain'); S(x, FL + 3, z, 'lantern', {'hanging': 'true'})

# ---------------- iluminação interior
for x, z in [(4, 4), (10, 4), (4, 10), (10, 10)]:
    S(x, F2 - 1, z, 'pearlescent_froglight')
    S(x, RF - 1, z, 'pearlescent_froglight')

# ---------------- PISO 1: laboratório futurista
Y = FL + 1
for k, (nm, pr) in enumerate([('crafter', {'orientation': 'south_up'}), ('observer', {'facing': 'up'}), ('target', None),
                              ('observer', {'facing': 'up'}), ('cartography_table', None), ('crafting_table', None),
                              ('smithing_table', None), ('target', None)]):
    x = 5 + k
    por(x, Y, 1, nm, pr)
    por(x, Y + 1, 1, 'daylight_detector' if k % 2 else 'waxed_copper_bulb', None if k % 2 else {'lit': 'true'})
    por(x, Y + 2, 1, 'light_blue_stained_glass')
for x in range(5, 13):
    por(x, F2 - 1, 1, 'lightning_rod', {'facing': 'east'})
por(7, Y, 7, 'beacon')
for a, b2 in ((1, 0), (-1, 0), (0, 1), (0, -1)):
    por(7 + a, Y, 7 + b2, 'waxed_cut_copper_slab', {'type': 'top'})
por(6, Y + 1, 7, 'end_rod', {'facing': 'up'}); por(8, Y + 1, 7, 'end_rod', {'facing': 'up'})
for z in (3, 5):     # tanques de espécimes
    por(13, Y, z, 'polished_deepslate'); por(13, Y + 3, z, 'sea_lantern')
    S(13, Y + 1, z, 'water'); S(13, Y + 2, z, 'water')
    por(12, Y + 1, z, 'glass'); por(12, Y + 2, z, 'glass')
S(13, Y + 1, 3, 'sea_pickle', {'pickles': '4', 'waterlogged': 'true'})
S(13, Y + 1, 5, 'kelp_plant')
por(13, Y, 11, 'chest', {'facing': 'west'}, be('chest', LootTable=String(f'{NS}:chests/estacao')))
por(13, Y, 12, 'barrel', {'facing': 'west'}, be('barrel', LootTable=String(f'{NS}:chests/mantimentos')))
por(13, Y + 1, 12, 'barrel', {'facing': 'west'})
por(12, Y, 13, 'brewing_stand'); por(11, Y, 13, 'water_cauldron', {'level': '3'})
por(10, Y, 13, 'lectern', {'facing': 'north'})
por(4, Y, 1, 'blast_furnace', {'facing': 'south'})
for x in (4, 5, 6):      # zona das máquinas do mod
    for z in (10, 11, 12):
        S(x, FL, z, 'waxed_copper_grate')
por(3, Y, 13, 'big_dripleaf', {'facing': 'north'})

# ---------------- PISO 2: módulos de descanso (2 cápsulas com camas laranja)
Y2 = F2 + 1
for px in (6, 10):
    por(px, Y2, 1, 'orange_bed', {'part': 'head', 'facing': 'north'})
    por(px, Y2, 2, 'orange_bed', {'part': 'foot', 'facing': 'north'})
    for z in (1, 2):
        for sx in (-1, 1):
            por(px + sx, Y2, z, 'light_blue_stained_glass'); por(px + sx, Y2 + 1, z, 'light_blue_stained_glass')
        por(px, Y2 + 2, z, 'white_concrete'); por(px - 1, Y2 + 2, z, 'white_concrete'); por(px + 1, Y2 + 2, z, 'white_concrete')
    por(px, Y2 + 1, 1, 'sea_lantern')
    por(px, Y2, 3, 'iron_trapdoor', {'half': 'bottom'})
por(8, Y2, 1, 'observer', {'facing': 'up'}); por(8, Y2 + 1, 1, 'target')
for x in range(5, 10):
    for z in range(6, 11):
        por(x, Y2, z, 'cyan_carpet' if (x + z) % 2 else 'light_gray_carpet')
por(13, Y2, 9, 'chiseled_bookshelf', {'facing': 'west'})
por(13, Y2, 4, 'barrel', {'facing': 'west'}); por(13, Y2, 5, 'barrel', {'facing': 'west'})
for x in (9, 10):
    por(x, Y2, 13, 'polished_deepslate_slab', {'type': 'top'})
    por(x, Y2, 12, 'quartz_stairs', {'facing': 'north'})
por(11, Y2, 13, 'lectern', {'facing': 'north'})
por(9, Y2 + 1, 13, 'potted_fern'); por(10, Y2 + 1, 13, 'white_candle', {'candles': '3', 'lit': 'true'})
for z in (6, 7, 8):
    por(12, Y2, z, 'moss_block'); por(12, Y2 + 1, z, random.choice(['azalea', 'flowering_azalea']))

size = t.save('estacao')
print('centro (spawn) = (%d, %d, %d)' % (7 + O, FL + 1, 7 + O))
