"""Cápsula de Pesquisa (caiu no planeta): casco octogonal de 2 pisos, pernas de aterragem, propulsores,
antena, painéis solares, marcas de queimado à volta. Interior futurista (laboratório + módulos de descanso)."""
from nbtt import Template, be, String, NS
import random

random.seed(21)
t = Template()
O = 4                      # margem para pernas/propulsores (o centro fica em (11, 11))
C = 7 + O
FL, F2, RF = 10, 16, 21    # chão piso 1, laje piso 2, teto


def dentro(x, z, m=0):
    dx, dz = x - C, z - C
    return abs(dx) <= 7 - m and abs(dz) <= 7 - m and abs(dx) + abs(dz) <= 11 - m


def borda(x, z):
    return dentro(x, z) and any(not dentro(x + a, z + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))


def por(x, y, z, nm, pr=None, nbt=None, so_ar=True):
    if not so_ar or t.get(x, y, z) in ('minecraft:air', None):
        t.set(x, y, z, nm, pr, nbt)


R = range(0, 2 * C + 1)
# ---------------- casco
for x in R:
    for z in R:
        if not dentro(x, z):
            continue
        dx, dz = x - C, z - C
        b = borda(x, z)
        diag = abs(abs(dx) - abs(dz)) <= 1 and b               # cantos do octógono
        # chão piso 1: quartzo com faixas de luz ciano
        if b:
            t.set(x, FL, z, 'polished_deepslate')
        elif abs(dx) + abs(dz) == 7:
            t.set(x, FL, z, 'sea_lantern')
        elif (dx + dz) % 4 == 0 and abs(dx) + abs(dz) < 7:
            t.set(x, FL, z, 'light_gray_concrete')
        else:
            t.set(x, FL, z, 'smooth_quartz')
        t.set(x, F2, z, 'waxed_weathered_cut_copper' if b else ('sea_lantern' if (dx, dz) in ((0, 3), (0, -3), (3, 0), (-3, 0)) else 'smooth_quartz'))
        t.set(x, RF, z, 'waxed_weathered_cut_copper' if b else 'white_concrete')
        for y in list(range(FL + 1, F2)) + list(range(F2 + 1, RF)):
            if not b:
                t.set(x, y, z, 'air')
                continue
            if diag:
                nm = 'iron_block'
            elif y in (FL + 1, F2 + 1):
                nm = 'polished_deepslate'
            elif y in (FL + 2, FL + 3, F2 + 2, F2 + 3) and abs(dx) + abs(dz) >= 6 and not (abs(dx) == 7 and abs(dz) <= 1 and dz == 0):
                nm = 'light_blue_stained_glass' if (dz >= 0 or abs(dx) == 7) else 'white_concrete'
            elif y in (F2 - 1, RF - 1):
                nm = 'cyan_terracotta' if (x + z) % 2 else 'light_gray_concrete'
            else:
                nm = 'white_concrete' if (x * 3 + y + z) % 5 else 'smooth_quartz'
            t.set(x, y, z, nm)
# teto em degraus (cúpula) com claraboia, painéis solares e antena
for x in R:
    for z in R:
        if dentro(x, z, 1):
            dx, dz = x - C, z - C
            t.set(x, RF + 1, z, 'iron_block' if not dentro(x, z, 2) else 'white_concrete')
            if dentro(x, z, 3):
                t.set(x, RF + 2, z, 'light_blue_stained_glass' if abs(dx) <= 1 and abs(dz) <= 1 else 'smooth_quartz')
            if dentro(x, z, 2) and not dentro(x, z, 3) and dz < -1:
                t.set(x, RF + 2, z, 'daylight_detector')            # painéis solares
for z in range(C - 1, C + 2):
    t.set(C, RF + 1, z, 'sea_lantern')
mx, mz = C + 3, C + 3
for y in range(RF + 3, RF + 11):
    t.set(mx, y, mz, 'iron_bars')
t.set(mx, RF + 11, mz, 'lightning_rod')
t.set(mx, RF + 9, mz + 1, 'ochre_froglight')
# prato de antena
dxp, dzp = C - 3, C + 2
t.set(dxp, RF + 3, dzp, 'iron_block')
t.set(dxp, RF + 4, dzp, 'lightning_rod', {'facing': 'south'})
for a, b2 in ((1, 0), (-1, 0), (0, 1), (0, -1)):
    t.set(dxp + a, RF + 4, dzp + b2, 'iron_trapdoor', {'half': 'top', 'open': 'true', 'facing': {(1, 0): 'east', (-1, 0): 'west', (0, 1): 'south', (0, -1): 'north'}[(a, b2)]})

# ---------------- tubagens exteriores e luzes de presença
for x in R:
    for z in R:
        if borda(x, z):
            for a, b2 in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ox, oz = x + a, z + b2
                if 0 <= ox and 0 <= oz and not dentro(ox, oz) and abs(ox - C) + abs(oz - C) <= 12:
                    if (x + z) % 7 == 0:
                        for y in range(FL + 1, RF):
                            por(ox, y, oz, 'lightning_rod', {'facing': 'up'})
                    elif (x + z) % 7 == 3:
                        por(ox, F2, oz, 'waxed_copper_bulb', {'lit': 'true'})
# ---------------- pernas de aterragem (diagonais) e propulsores (atrás, norte)
for sx, sz in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
    bx, bz = C + sx * 5, C + sz * 5
    for k in range(1, 4):
        px, pz = bx + sx * k, bz + sz * k
        t.set(px, FL - k + 1, pz, 'polished_deepslate')
        t.set(px, FL - k + 2, pz, 'polished_deepslate_stairs', {'facing': 'north' if sz < 0 else 'south', 'half': 'bottom'})
    fx, fz = bx + sx * 4, bz + sz * 4
    for y in range(0, FL - 3):
        t.set(fx, y, fz, 'iron_block')
    for a in (-1, 0, 1):
        for b2 in (-1, 0, 1):
            t.set(fx + a, 0, fz + b2, 'polished_deepslate')
for nx in (C - 3, C + 3):
    for y in range(FL + 1, FL + 5):
        for x in range(nx - 1, nx + 2):
            for z in range(C - 10, C - 7):
                anel = x != nx or y not in (FL + 2, FL + 3)
                t.set(x, y, z, 'polished_blackstone' if anel else ('magma_block' if z == C - 8 else 'black_concrete'))
    for z in range(C - 10, C - 7):
        t.set(nx, FL + 5, z, 'iron_block')
# ---------------- marcas da queda: terra queimada e destroços
for x in range(0, 2 * C + 1):
    for z in range(0, 2 * C + 1):
        d = abs(x - C) + abs(z - C)
        if not dentro(x, z) and d <= 15 and t.get(x, FL, z) is None and random.random() < 0.75 - d * 0.03:
            t.set(x, FL, z, random.choice(['coarse_dirt', 'coarse_dirt', 'gravel', 'black_concrete_powder', 'tuff', 'rooted_dirt']))
for _ in range(12):
    x, z = random.randrange(0, 2 * C + 1), random.randrange(0, 2 * C + 1)
    if not dentro(x, z, -2) and t.get(x, FL + 1, z) is None and t.get(x, FL, z) is not None:
        t.set(x, FL + 1, z, random.choice(['white_concrete', 'polished_deepslate_slab', 'iron_block', 'smooth_quartz_slab']))

# ---------------- porta (sul) e alpendre
DZ = 2 * C       # z da parede sul no eixo
t.set(C, FL + 1, C + 7, 'iron_block'); t.set(C, FL + 2, C + 7, 'iron_block')
t.set(C, FL + 1, C + 7, 'waxed_copper_door', {'half': 'lower', 'facing': 'north'})
t.set(C, FL + 2, C + 7, 'waxed_copper_door', {'half': 'upper', 'facing': 'north'})
t.set(C, FL + 3, C + 7, 'polished_deepslate')
for x in range(C - 2, C + 3):
    for z in (C + 8, C + 9):
        t.set(x, FL, z, 'iron_block' if x in (C - 2, C + 2) else 'polished_deepslate')
        if x in (C - 2, C + 2):
            t.set(x, FL + 1, z, 'iron_bars')
t.set(C - 1, FL + 3, C + 8, 'end_rod', {'facing': 'south'})
t.set(C + 1, FL + 3, C + 8, 'end_rod', {'facing': 'south'})

# ---------------- escada interior (oeste, sobe para norte) + abertura na laje
for i in range(6):
    for x in (C - 6, C - 5):
        t.set(x, FL + 1 + i, C + 3 - i, 'polished_deepslate_stairs', {'facing': 'north'})
        for h in range(1, 4):
            if FL + 1 + i + h < RF:
                t.set(x, FL + 1 + i + h, C + 3 - i, 'air')
for z in range(C - 3, C + 4):
    for x in (C - 6, C - 5):
        if t.get(x, F2, z) != 'minecraft:polished_deepslate_stairs':
            t.set(x, F2, z, 'air')
for z in range(C - 2, C + 4):
    por(C - 4, F2 + 1, z, 'iron_bars')

# ---------------- PISO 1: laboratório / centro de comando
Y = FL + 1
por(C, Y, C, 'beacon')                                       # mesa holográfica
for a, b2 in ((1, 0), (-1, 0), (0, 1), (0, -1)):
    por(C + a, Y, C + b2, 'waxed_cut_copper_slab', {'type': 'top'})
por(C + 1, Y + 1, C, 'end_rod', {'facing': 'up'}); por(C - 1, Y + 1, C, 'end_rod', {'facing': 'up'})
# consolas ao longo da parede norte
consolas = ['crafter', 'observer', 'crafting_table', 'target', 'smithing_table', 'observer', 'cartography_table']
for k, nm in enumerate(consolas):
    x = C - 3 + k
    pr = {'orientation': 'south_up'} if nm == 'crafter' else ({'facing': 'up'} if nm == 'observer' else None)
    por(x, Y, C - 6, nm, pr)
    por(x, Y + 1, C - 6, 'daylight_detector' if k % 2 else 'waxed_copper_bulb', None if k % 2 else {'lit': 'true'})
    por(x, Y + 2, C - 6, 'light_blue_stained_glass')
# tanques de espécimes (vidro com água)
for x, z in ((C + 5, C - 3), (C + 5, C - 1), (C + 5, C + 1)):
    por(x, Y, z, 'polished_deepslate')
    por(x, Y + 1, z, 'water'); por(x, Y + 2, z, 'water')
    por(x, Y + 3, z, 'sea_lantern')
    for a, b2 in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for y in (Y + 1, Y + 2):
            if t.get(x + a, y, z + b2) == 'minecraft:air':
                t.set(x + a, y, z + b2, 'glass')
por(C + 5, Y + 1, C - 3, 'sea_pickle', {'pickles': '3', 'waterlogged': 'true'}, so_ar=False)
por(C + 5, Y + 1, C + 1, 'kelp_plant', so_ar=False)
# bancada de química e cacifos
por(C + 3, Y, C + 5, 'brewing_stand')
por(C + 2, Y, C + 5, 'water_cauldron', {'level': '3'})
por(C + 4, Y, C + 4, 'lectern', {'facing': 'west'})
por(C - 3, Y, C + 5, 'chest', {'facing': 'north'}, be('chest', LootTable=String(f'{NS}:chests/estacao')))
por(C - 2, Y, C + 5, 'barrel', {'facing': 'north'}, be('barrel', LootTable=String(f'{NS}:chests/mantimentos')))
por(C - 4, Y, C + 4, 'barrel', {'facing': 'east'})
por(C - 4, Y + 1, C + 4, 'barrel', {'facing': 'east'})
por(C + 2, Y, C - 4, 'blast_furnace', {'facing': 'south'})
# zona reservada para as bancadas do mod (grelha de cobre)
for x in range(C - 1, C + 2):
    for z in range(C + 2, C + 5):
        if t.get(x, FL, z) in ('minecraft:smooth_quartz', 'minecraft:light_gray_concrete'):
            t.set(x, FL, z, 'waxed_copper_grate')
# luzes no teto do piso 1
for a, b2 in ((3, 3), (-3, 3), (3, -3), (-2, -3)):
    por(C + a, F2 - 1, C + b2, 'iron_chain')
    por(C + a, F2 - 2, C + b2, 'lantern', {'hanging': 'true'})

# ---------------- PISO 2: módulos de descanso (2 cápsulas com camas laranja)
Y2 = F2 + 1
for px in (C - 1, C + 3):
    por(px, Y2, C - 5, 'orange_bed', {'part': 'head', 'facing': 'north'})
    por(px, Y2, C - 4, 'orange_bed', {'part': 'foot', 'facing': 'north'})
    for z in (C - 5, C - 4):
        for sx in (-1, 1):
            por(px + sx, Y2, z, 'light_blue_stained_glass')
            por(px + sx, Y2 + 1, z, 'light_blue_stained_glass')
    for z in (C - 5, C - 4):
        por(px, Y2 + 2, z, 'white_concrete')
        por(px - 1, Y2 + 2, z, 'white_concrete'); por(px + 1, Y2 + 2, z, 'white_concrete')
    por(px, Y2 + 1, C - 6, 'sea_lantern')
    por(px, Y2, C - 3, 'iron_trapdoor', {'half': 'bottom'})
# consola de comunicações entre as cápsulas
por(C + 1, Y2, C - 5, 'observer', {'facing': 'up'})
por(C + 1, Y2 + 1, C - 5, 'target')
# janela de observação (frente) com bancos
for x in (C - 1, C, C + 1):
    por(x, Y2, C + 5, 'quartz_stairs', {'facing': 'north'})
por(C + 4, Y2, C + 3, 'lectern', {'facing': 'west'})
por(C + 5, Y2, C + 1, 'chiseled_bookshelf', {'facing': 'west'})
por(C + 5, Y2, C, 'barrel', {'facing': 'west'})
por(C + 5, Y2, C - 1, 'barrel', {'facing': 'west'})
# hidroponia
for z in (C, C + 1, C + 2):
    por(C - 2, Y2, z, 'moss_block')
    por(C - 2, Y2 + 1, z, random.choice(['azalea', 'flowering_azalea', 'fern']))
for x in range(C - 1, C + 3):
    for z in range(C - 1, C + 3):
        por(x, Y2, z, 'cyan_carpet' if (x + z) % 2 else 'light_gray_carpet')

size = t.save('estacao')
print('centro (spawn) = (%d, %d, %d)' % (C, FL + 1, C))
