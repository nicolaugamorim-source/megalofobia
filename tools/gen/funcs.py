import json, math, os
import numpy as np

OUT = '/home/claude/mod/src'
NS = 'megalo'
META = json.load(open('/home/claude/gen/lula_meta.json'))
MOBS = json.load(open('/home/claude/gen/mobs.json'))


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


# ======================= carregamento e ciclos =======================
j('data/minecraft/tags/function/load.json', {"values": [f"{NS}:carregar"]})
j('data/minecraft/tags/function/tick.json', {"values": [f"{NS}:tick"]})

fn('carregar', f'''
scoreboard objectives add mg_idx dummy
scoreboard objectives add mg_cena dummy
scoreboard objectives add mg_tmp dummy
scoreboard objectives add megalo_ovos trigger
scoreboard objectives add mg_vel dummy
function {NS}:lula/anim/carregar
execute unless data storage {NS}:anim f run data modify storage {NS}:anim f set value 0
gamerule spawn_phantoms false
gamerule spawn_patrols false
gamerule spawn_wandering_traders false
gamerule spawn_wardens false
gamerule allow_entering_nether_using_portals false
schedule function {NS}:ciclo/segundo 20t replace
schedule function {NS}:ciclo/lula_ia 20t replace
schedule function {NS}:ciclo/lula_procurar 200t replace
''')

fn('tick', f'''
# cutscene (por jogador)
execute as @a[tag=mg_cena] at @s run function {NS}:cena/tick
execute as @a[tag=mg_espera] at @s run function {NS}:inicio/esperar
execute as @a run function {NS}:passo/verificar
# ovos de spawn usados
# /trigger megalo_ovos
execute as @a[scores={{megalo_ovos=1..}}] run function {NS}:ovos/pedir
scoreboard players enable @a megalo_ovos
# animação da lula (um frame a cada {META['ticks']} ticks)
scoreboard players add #anim mg_tmp 1
execute if score #anim mg_tmp matches {META['ticks']}.. run function {NS}:lula/anim/passo
''')

# ---------- a cada segundo: sem mobs vanilla, sem portais, base protegida ----------
j(f'data/{NS}/tags/entity_type/vanilla.json', {"values": [f"minecraft:{m}" for m in MOBS]})
fn('ciclo/segundo', f'''
schedule function {NS}:ciclo/segundo 20t replace
# 1) nenhum mob vanilla no planeta (removidos sem drops)
execute as @e[type=#{NS}:vanilla,tag=!mg_veic] run function {NS}:regras/remover_mob
# 2) portais do Nether e do End não funcionam
execute as @a at @s run function {NS}:regras/portais
# 3) estação inquebrável: modo Aventura dentro da zona da base
# (a proteção da base é feita pelo Java: blocos inquebráveis sem modo Aventura)
execute as @a[tag=mg_adv,gamemode=adventure] run gamemode survival @s
tag @a remove mg_adv
''')
fn('regras/remover_mob', '''
data merge entity @s {DeathLootTable:"minecraft:empty",Silent:1b}
tp @s ~ -2200 ~
kill @s
''')
fn('regras/portais', f'''
execute store result score #p mg_tmp run fill ~-6 ~-6 ~-6 ~6 ~6 ~6 air replace minecraft:nether_portal
execute if score #p mg_tmp matches 1.. run title @s actionbar {{translate:"msg.megalo.portal",color:"dark_purple"}}
execute if score #p mg_tmp matches 1.. run playsound minecraft:block.fire.extinguish master @s ~ ~ ~ 1 0.6
fill ~-6 ~-6 ~-6 ~6 ~6 ~6 air replace minecraft:end_portal
fill ~-6 ~-6 ~-6 ~6 ~6 ~6 air replace minecraft:end_gateway
''')
fn('base/entrar', '''
tag @s add mg_adv
gamemode adventure @s
title @s actionbar {translate:"msg.megalo.base_protegida",color:"gray"}
''')
fn('base/sair', '''
tag @s remove mg_adv
execute if entity @s[gamemode=adventure] run gamemode survival @s
''')

# ======================= chegada / primeira entrada =======================
j(f'data/{NS}/advancement/chegada.json', {"criteria": {"entrou": {"trigger": "minecraft:tick"}},
                                           "rewards": {"function": f"{NS}:inicio/entrar"}})
fn('inicio/entrar', f'''
execute if data storage {NS}:estado {{base:1b}} run return run function {NS}:cena/comecar
tag @s add mg_espera
scoreboard players set @s mg_cena 0
effect give @s minecraft:blindness infinite 0 true
effect give @s minecraft:resistance infinite 4 true
effect give @s minecraft:slow_falling infinite 0 true
''')
fn('inicio/esperar', f'''
scoreboard players add @s mg_cena 1
execute if data storage {NS}:estado {{base:1b}} run return run function {NS}:inicio/pronto
execute unless score @s mg_cena matches 40.. run return 0
title @s actionbar {{translate:"msg.megalo.a_preparar",color:"gray"}}
execute if score @s mg_cena matches ..600 unless loaded ~48 ~ ~48 run return 0
execute if score @s mg_cena matches ..600 unless loaded ~-48 ~ ~-48 run return 0
execute if score @s mg_cena matches ..600 unless loaded ~48 ~ ~-48 run return 0
execute if score @s mg_cena matches ..600 unless loaded ~-48 ~ ~48 run return 0
execute if loaded ~ ~ ~ run function {NS}:inicio/construir
''')
fn('inicio/pronto', f'''
tag @s remove mg_espera
effect clear @s minecraft:blindness
effect clear @s minecraft:resistance
effect clear @s minecraft:slow_falling
function {NS}:cena/comecar
''')
fn('inicio/construir', f'''
# procura um sítio plano e seco perto do spawn
scoreboard players set #achou mg_tmp 0
execute if score #achou mg_tmp matches 0 positioned ~0 ~ ~0 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~10 ~ ~0 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~7 ~ ~7 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~0 ~ ~10 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-7 ~ ~7 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-10 ~ ~0 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-7 ~ ~-7 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~0 ~ ~-10 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~7 ~ ~-7 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~20 ~ ~0 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~16 ~ ~12 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~6 ~ ~19 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-6 ~ ~19 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-16 ~ ~12 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-20 ~ ~0 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-16 ~ ~-12 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-6 ~ ~-19 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~6 ~ ~-19 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~16 ~ ~-12 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~30 ~ ~0 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~27 ~ ~12 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~20 ~ ~22 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~9 ~ ~29 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-3 ~ ~30 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-15 ~ ~26 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-24 ~ ~18 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-29 ~ ~6 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-29 ~ ~-6 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-24 ~ ~-18 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-15 ~ ~-26 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-3 ~ ~-30 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~9 ~ ~-29 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~20 ~ ~-22 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~27 ~ ~-12 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~40 ~ ~0 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~38 ~ ~12 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~32 ~ ~24 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~24 ~ ~32 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~12 ~ ~38 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~0 ~ ~40 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-12 ~ ~38 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-24 ~ ~32 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-32 ~ ~24 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-38 ~ ~12 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-40 ~ ~0 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-38 ~ ~-12 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-32 ~ ~-24 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-24 ~ ~-32 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-12 ~ ~-38 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~0 ~ ~-40 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~12 ~ ~-38 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~24 ~ ~-32 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~32 ~ ~-24 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~38 ~ ~-12 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~50 ~ ~0 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~49 ~ ~12 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~44 ~ ~23 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~37 ~ ~33 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~28 ~ ~41 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~18 ~ ~47 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~6 ~ ~50 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-6 ~ ~50 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-18 ~ ~47 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-28 ~ ~41 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-37 ~ ~33 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-44 ~ ~23 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-49 ~ ~12 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-50 ~ ~0 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-49 ~ ~-12 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-44 ~ ~-23 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-37 ~ ~-33 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-28 ~ ~-41 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-18 ~ ~-47 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-6 ~ ~-50 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~6 ~ ~-50 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~18 ~ ~-47 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~28 ~ ~-41 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~37 ~ ~-33 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~44 ~ ~-23 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~49 ~ ~-12 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~60 ~ ~0 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~59 ~ ~12 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~55 ~ ~24 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~49 ~ ~34 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~41 ~ ~43 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~32 ~ ~51 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~21 ~ ~56 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~9 ~ ~59 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-3 ~ ~60 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-15 ~ ~58 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-26 ~ ~54 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-37 ~ ~47 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-46 ~ ~39 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-52 ~ ~29 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-57 ~ ~18 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-60 ~ ~6 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-60 ~ ~-6 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-57 ~ ~-18 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-52 ~ ~-29 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-46 ~ ~-39 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-37 ~ ~-47 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-26 ~ ~-54 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-15 ~ ~-58 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-3 ~ ~-60 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~9 ~ ~-59 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~21 ~ ~-56 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~32 ~ ~-51 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~41 ~ ~-43 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~49 ~ ~-34 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~55 ~ ~-24 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~59 ~ ~-12 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~70 ~ ~0 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~69 ~ ~12 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~66 ~ ~24 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~61 ~ ~35 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~54 ~ ~45 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~45 ~ ~54 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~35 ~ ~61 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~24 ~ ~66 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~12 ~ ~69 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~0 ~ ~70 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-12 ~ ~69 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-24 ~ ~66 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-35 ~ ~61 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-45 ~ ~54 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-54 ~ ~45 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-61 ~ ~35 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-66 ~ ~24 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-69 ~ ~12 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-70 ~ ~0 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-69 ~ ~-12 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-66 ~ ~-24 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-61 ~ ~-35 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-54 ~ ~-45 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-45 ~ ~-54 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-35 ~ ~-61 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-24 ~ ~-66 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-12 ~ ~-69 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~0 ~ ~-70 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~12 ~ ~-69 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~24 ~ ~-66 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~35 ~ ~-61 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~45 ~ ~-54 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~54 ~ ~-45 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~61 ~ ~-35 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~66 ~ ~-24 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~69 ~ ~-12 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~80 ~ ~0 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~79 ~ ~12 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~76 ~ ~24 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~72 ~ ~35 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~65 ~ ~46 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~58 ~ ~55 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~48 ~ ~64 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~38 ~ ~70 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~27 ~ ~75 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~15 ~ ~79 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~3 ~ ~80 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-9 ~ ~79 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-21 ~ ~77 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-33 ~ ~73 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-43 ~ ~67 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-53 ~ ~60 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-62 ~ ~51 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-69 ~ ~41 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-74 ~ ~30 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-78 ~ ~18 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-80 ~ ~6 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-80 ~ ~-6 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-78 ~ ~-18 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-74 ~ ~-30 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-69 ~ ~-41 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-62 ~ ~-51 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-53 ~ ~-60 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-43 ~ ~-67 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-33 ~ ~-73 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-21 ~ ~-77 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-9 ~ ~-79 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~3 ~ ~-80 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~15 ~ ~-79 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~27 ~ ~-75 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~38 ~ ~-70 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~48 ~ ~-64 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~58 ~ ~-55 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~65 ~ ~-46 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~72 ~ ~-35 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~76 ~ ~-24 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~79 ~ ~-12 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~90 ~ ~0 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~89 ~ ~12 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~87 ~ ~24 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~83 ~ ~35 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~77 ~ ~46 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~71 ~ ~56 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~63 ~ ~65 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~53 ~ ~72 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~43 ~ ~79 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~32 ~ ~84 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~21 ~ ~88 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~9 ~ ~90 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-3 ~ ~90 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-15 ~ ~89 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-27 ~ ~86 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-38 ~ ~82 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-48 ~ ~76 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-58 ~ ~69 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-67 ~ ~60 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-74 ~ ~51 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-80 ~ ~41 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-85 ~ ~30 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-88 ~ ~18 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-90 ~ ~6 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-90 ~ ~-6 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-88 ~ ~-18 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-85 ~ ~-30 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-80 ~ ~-41 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-74 ~ ~-51 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-67 ~ ~-60 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-58 ~ ~-69 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-48 ~ ~-76 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-38 ~ ~-82 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-27 ~ ~-86 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-15 ~ ~-89 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-3 ~ ~-90 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~9 ~ ~-90 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~21 ~ ~-88 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~32 ~ ~-84 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~43 ~ ~-79 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~53 ~ ~-72 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~63 ~ ~-65 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~71 ~ ~-56 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~77 ~ ~-46 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~83 ~ ~-35 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~87 ~ ~-24 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~89 ~ ~-12 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~100 ~ ~0 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~99 ~ ~12 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~97 ~ ~24 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~94 ~ ~35 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~89 ~ ~46 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~82 ~ ~57 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~75 ~ ~66 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~66 ~ ~75 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~57 ~ ~82 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~46 ~ ~89 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~35 ~ ~94 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~24 ~ ~97 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~12 ~ ~99 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~0 ~ ~100 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-12 ~ ~99 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-24 ~ ~97 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-35 ~ ~94 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-46 ~ ~89 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-57 ~ ~82 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-66 ~ ~75 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-75 ~ ~66 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-82 ~ ~57 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-89 ~ ~46 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-94 ~ ~35 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-97 ~ ~24 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-99 ~ ~12 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-100 ~ ~0 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-99 ~ ~-12 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-97 ~ ~-24 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-94 ~ ~-35 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-89 ~ ~-46 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-82 ~ ~-57 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-75 ~ ~-66 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-66 ~ ~-75 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-57 ~ ~-82 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-46 ~ ~-89 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-35 ~ ~-94 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-24 ~ ~-97 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~-12 ~ ~-99 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~0 ~ ~-100 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~12 ~ ~-99 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~24 ~ ~-97 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~35 ~ ~-94 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~46 ~ ~-89 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~57 ~ ~-82 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~66 ~ ~-75 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~75 ~ ~-66 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~82 ~ ~-57 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~89 ~ ~-46 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~94 ~ ~-35 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~97 ~ ~-24 run function {NS}:base/testar\nexecute if score #achou mg_tmp matches 0 positioned ~99 ~ ~-12 run function {NS}:base/testar
# sem sítio bom: usa a posição do jogador
execute if score #achou mg_tmp matches 0 if loaded ~ ~ ~ positioned over motion_blocking_no_leaves align xz positioned ~0.5 ~ ~0.5 run summon marker ~ ~ ~ {{Tags:["megalo_base"]}}
execute as @e[type=marker,tag=megalo_base] at @s if entity @s[y=-4000,dy=3955] run kill @s
execute unless entity @e[type=marker,tag=megalo_base] run return 0
execute at @e[type=marker,tag=megalo_base,limit=1] run forceload add ~-16 ~-16 ~24 ~20
execute at @e[type=marker,tag=megalo_base,limit=1] run function {NS}:base/terraplanar
execute at @e[type=marker,tag=megalo_base,limit=1] run place template {NS}:estacao ~-8 ~-11 ~-8
execute at @e[type=marker,tag=megalo_base,limit=1] run setworldspawn ~ ~ ~
execute as @e[type=marker,tag=megalo_base,limit=1] store result storage {NS}:estado bx int 1 run data get entity @s Pos[0]
execute as @e[type=marker,tag=megalo_base,limit=1] store result storage {NS}:estado by int 1 run data get entity @s Pos[1]
execute as @e[type=marker,tag=megalo_base,limit=1] store result storage {NS}:estado bz int 1 run data get entity @s Pos[2]
gamerule respawn_radius 0
data modify storage {NS}:estado base set value 1b
''')
# mede a altura do terreno em 9 pontos da área da base; aceita se a diferença for <= 4 e estiver fora de água
PONTOS = [(-8, -8), (4, -8), (15, -4), (-8, 1), (4, 1), (15, 1), (-8, 10), (4, 10), (15, 6)]
fn('base/testar', '\n'.join(
    [f'execute positioned ~{x} ~ ~{z} unless loaded ~ ~ ~ run return 0' for x, z in PONTOS] + [f'execute positioned ~{x} ~ ~{z} positioned over motion_blocking_no_leaves run summon marker ~ ~ ~ {{Tags:["mg_h"]}}' for x, z in PONTOS] + [
    'execute as @e[type=marker,tag=mg_h] store result score @s mg_tmp run data get entity @s Pos[1]',
    'scoreboard players set #max mg_tmp -9999',
    'scoreboard players set #min mg_tmp 9999',
    'scoreboard players operation #max mg_tmp > @e[type=marker,tag=mg_h] mg_tmp',
    'scoreboard players operation #min mg_tmp < @e[type=marker,tag=mg_h] mg_tmp',
    'kill @e[type=marker,tag=mg_h]',
    'scoreboard players operation #dif mg_tmp = #max mg_tmp',
    'scoreboard players operation #dif mg_tmp -= #min mg_tmp',
    'execute unless score #dif mg_tmp matches ..4 run return 0',
    'execute unless score #min mg_tmp matches 66.. run return 0',
    'execute positioned over motion_blocking_no_leaves if block ~ ~-1 ~ #megalo:agua run return 0',
    'execute positioned over motion_blocking_no_leaves if block ~ ~-1 ~ #minecraft:logs run return 0',
    'scoreboard players operation #y mg_tmp = #max mg_tmp',
    'scoreboard players operation #y mg_tmp += #min mg_tmp',
    'scoreboard players set #2 mg_tmp 2',
    'scoreboard players operation #y mg_tmp /= #2 mg_tmp',
    'scoreboard players add #y mg_tmp 1',
    'execute store result storage megalo:tmp y int 1 run scoreboard players get #y mg_tmp',
    'function megalo:base/marcar with storage megalo:tmp',
    'scoreboard players set #achou mg_tmp 1']))
fn('base/marcar', '''
$execute align xz positioned ~0.5 $(y) ~0.5 run summon marker ~ ~ ~ {Tags:["megalo_base"]}
''')
# aplana o terreno: limpa por cima, enche por baixo, relva à volta
fn('base/terraplanar', '''
# limpa só o volume da cápsula (+ margem) e árvores por cima
fill ~-10 ~ ~-10 ~17 ~22 ~12 air
fill ~-10 ~23 ~-10 ~17 ~60 ~12 air replace #megalo:vegetacao
# alicerces só onde o terreno é mais baixo que o chão
fill ~-8 ~-1 ~-8 ~15 ~-1 ~10 polished_deepslate replace #megalo:vazio
fill ~-8 ~-14 ~-8 ~15 ~-2 ~10 stone_bricks replace #megalo:vazio
''')
# ======================= cutscene (10 s) =======================
DUR = 200
keys = [  # (tick, posição da câmara, alvo) relativos ao centro da base
    (0, (70, 70, 75), (0, 10, 0)),
    (60, (-45, 48, 70), (0, 8, 0)),
    (120, (-38, 22, 30), (0, 6, 4)),
    (165, (0, 7, 22), (0, 2, 7)),
    (DUR, (0, 1.6, 3), (0, 1.6, -6)),
]


def catmull(p0, p1, p2, p3, t):
    p0, p1, p2, p3 = map(np.array, (p0, p1, p2, p3))
    return 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)


def amostra(idx, tick):
    ks = [k[0] for k in keys]
    for i in range(len(keys) - 1):
        if ks[i] <= tick <= ks[i + 1]:
            u = (tick - ks[i]) / (ks[i + 1] - ks[i])
            u = u * u * (3 - 2 * u) if i in (0, len(keys) - 2) else u
            pts = [keys[max(0, min(len(keys) - 1, i + o))][idx] for o in (-1, 0, 1, 2)]
            return catmull(*pts, u)
    return np.array(keys[-1][idx])


caminho = []
for t in range(DUR + 1):
    p, a = amostra(1, t), amostra(2, t)
    d = a - p
    yaw = math.degrees(math.atan2(-d[0], d[2]))
    pitch = -math.degrees(math.atan2(d[1], math.hypot(d[0], d[2])))
    caminho.append('{x:"%.3f",y:"%.3f",z:"%.3f",r:"%.2f",p:"%.2f"}' % (p[0], p[1], p[2], yaw, pitch))
fn('cena/caminho', f'data modify storage {NS}:cena caminho set value [{",".join(caminho)}]')

LEG = [(12, 'cena.megalo.l1'), (40, 'cena.megalo.l2'), (75, 'cena.megalo.l3'), (120, 'cena.megalo.l4'), (165, 'cena.megalo.l5')]
leg_cmds = '\n'.join(
    f'execute if score @s mg_cena matches {t} run title @s subtitle {{text:"",extra:[{{text:"LYRA  ",color:"aqua",bold:true}},{{translate:"{txt}",color:"white"}}]}}\n'
    f'execute if score @s mg_cena matches {t} run title @s title {{text:""}}'
    for t, txt in LEG)

fn('cena/comecar', f'''
function {NS}:cena/caminho
tag @s add mg_cena
tag @s remove mg_era_criativo
execute if entity @s[gamemode=creative] run tag @s add mg_era_criativo
tag @s remove mg_adv
scoreboard players set @s mg_cena 0
gamemode spectator @s
effect give @s minecraft:blindness 2 0 true
title @s times 5 40 8
execute at @e[type=marker,tag=megalo_base,limit=1] run summon minecraft:item_display ~70 ~70 ~75 {{Tags:["mg_cam"],teleport_duration:2}}
playsound minecraft:block.beacon.activate master @s ~ ~ ~ 1 0.6
''')
fn('cena/tick', f'''
scoreboard players add @s mg_cena 1
execute if score @s mg_cena matches {DUR}.. run return run function {NS}:cena/acabar
execute store result storage {NS}:tmp t int 1 run scoreboard players get @s mg_cena
function {NS}:cena/mover with storage {NS}:tmp
execute if score @s mg_cena matches 2 run spectate @e[type=item_display,tag=mg_cam,limit=1,sort=nearest] @s
execute if score @s mg_cena matches 40 run spectate @e[type=item_display,tag=mg_cam,limit=1,sort=nearest] @s
execute if score @s mg_cena matches 100 run spectate @e[type=item_display,tag=mg_cam,limit=1,sort=nearest] @s
execute if score @s mg_cena matches 30 run playsound minecraft:ambient.cave master @s ~ ~ ~ 0.7 0.5
{leg_cmds}
''')
fn('cena/mover', f'''
$data modify storage {NS}:tmp p set from storage {NS}:cena caminho[$(t)]
function {NS}:cena/tp with storage {NS}:tmp p
''')
fn('cena/tp', '''
$execute at @e[type=marker,tag=megalo_base,limit=1] run tp @e[type=item_display,tag=mg_cam,limit=1,sort=nearest] ~$(x) ~$(y) ~$(z) $(r) $(p)
''')
fn('cena/acabar', f'''
spectate
kill @e[type=item_display,tag=mg_cam]
tag @s remove mg_cena
execute if entity @s[tag=mg_era_criativo] run gamemode creative @s
execute unless entity @s[tag=mg_era_criativo] run gamemode survival @s
execute at @e[type=marker,tag=megalo_base,limit=1] if entity @e[type=marker,tag=megalo_base,y=-40,dy=3000] run tp @s ~ ~ ~ 180 0
title @s times 10 60 20
title @s subtitle {{translate:"msg.megalo.dia1",color:"gray"}}
title @s title {{text:"YMIR",color:"gold",bold:true}}
playsound minecraft:block.beacon.power_select master @s ~ ~ ~ 1 0.8
function {NS}:inicio/kit
execute if entity @s[gamemode=creative] run function {NS}:ovos/dar
''')
fn('inicio/kit', '''
give @s written_book[custom_name={translate:"item.megalo.diario",italic:false,color:"aqua"},written_book_content={title:"Log",author:"LYRA",pages:[{translate:"livro.megalo.p1"},{translate:"livro.megalo.p2"},{translate:"livro.megalo.p3"},{translate:"livro.megalo.p4"}]}] 1
give @s minecraft:spyglass 1
give @s minecraft:compass 1
tellraw @s {translate:"msg.megalo.passo_dica",color:"gray"}
''')

# ======================= Lula Colossal =======================
F = META['frames']
fn('lula/anim/passo', f'''
scoreboard players set #anim mg_tmp 0
execute store result score #f mg_tmp run data get storage {NS}:anim f
scoreboard players add #f mg_tmp 1
execute if score #f mg_tmp matches {F}.. run scoreboard players set #f mg_tmp 0
execute store result storage {NS}:anim f int 1 run scoreboard players get #f mg_tmp
execute as @e[type=item_display,tag=mg_lula_p] run function {NS}:lula/anim/parte
''')
fn('lula/anim/parte', f'''
execute store result storage {NS}:anim i int 1 run scoreboard players get @s mg_idx
function {NS}:lula/anim/aplicar with storage {NS}:anim
''')
fn('lula/anim/aplicar', f'''
$data modify entity @s transformation set from storage {NS}:lula f$(f)[$(i)]
data modify entity @s start_interpolation set value 0
''')

# IA: nada debaixo de água, fica entre o fundo e a superfície, persegue o jogador à distância
fn('ciclo/lula_ia', f"""
schedule function {NS}:ciclo/lula_ia 10t replace
execute as @e[type=item_display,tag=mg_lula] at @s run function {NS}:lula/ia
""")
fn('lula/ia', f"""
execute unless entity @a[distance=..400] run return run function {NS}:lula/remover
# rumo: jogador próximo (com desvio para circular à volta) ou deriva aleatória
execute if entity @a[distance=..140,gamemode=!spectator] run rotate @s facing entity @p[gamemode=!spectator]
execute if entity @a[distance=..140,gamemode=!spectator] run rotate @s ~35 0
execute unless entity @a[distance=..140,gamemode=!spectator] if predicate {NS}:chance_10 run function {NS}:lula/virar_aleatorio
rotate @s ~ 0
# profundidade: o eixo do corpo fica 16 blocos acima da raiz
execute unless block ~ ~27 ~ #{NS}:agua run tp @s ~ ~-0.6 ~
execute unless block ~ ~5 ~ #{NS}:agua run tp @s ~ ~0.6 ~
# avança só com água à frente
execute if block ^ ^16 ^22 #{NS}:agua if block ^ ^7 ^16 #{NS}:agua if block ^ ^25 ^16 #{NS}:agua run tp @s ^ ^ ^0.9
execute unless block ^ ^16 ^22 #{NS}:agua run rotate @s ~70 0
execute rotated as @s on passengers run rotate @s ~ 0
# tentáculos agarram quem estiver demasiado perto
execute positioned ^ ^16 ^-18 as @a[distance=..16,gamemode=!creative,gamemode=!spectator] run function {NS}:lula/agarrar
execute if predicate {NS}:chance_10 if predicate {NS}:chance_50 run playsound minecraft:entity.elder_guardian.ambient hostile @a[distance=..120] ~ ~16 ~ 4 0.3
""")
fn('lula/virar_aleatorio', f"""
execute store result storage {NS}:tmp r int 1 run random value -60..60
function {NS}:lula/virar with storage {NS}:tmp
""")
fn('lula/virar', '$rotate @s ~$(r) 0')
j(f'data/{NS}/tags/block/vazio.json', {"values": ["minecraft:air", "minecraft:cave_air", "minecraft:water", "#minecraft:leaves", "#minecraft:replaceable_by_trees", "minecraft:vine"]})
j(f'data/{NS}/tags/block/vegetacao.json', {"values": ["#minecraft:logs", "#minecraft:leaves", "minecraft:vine", "minecraft:cocoa", "minecraft:moss_carpet", "minecraft:cave_vines", "minecraft:cave_vines_plant"]})
j(f'data/{NS}/tags/block/agua.json', {"values": ["minecraft:water", "minecraft:seagrass", "minecraft:tall_seagrass", "minecraft:kelp", "minecraft:kelp_plant", "minecraft:bubble_column"]})
fn('lula/agarrar', """
damage @s 4 minecraft:mob_attack
effect give @s minecraft:slowness 2 2 true
playsound minecraft:entity.elder_guardian.hurt hostile @s ~ ~ ~ 1 0.4
""")
fn('lula/remover', """
execute on passengers run kill @s
kill @s
""")
# aparecer naturalmente em oceanos fundos perto dos jogadores
j(f'data/{NS}/tags/worldgen/biome/lula.json', {"values": [f"{NS}:fossa_abissal", f"{NS}:oceano_antigo", f"{NS}:mar_glacial"]})
fn('ciclo/lula_procurar', f"""
schedule function {NS}:ciclo/lula_procurar 200t replace
execute unless entity @e[type=item_display,tag=mg_lula] as @a[gamemode=!spectator,tag=!mg_cena,limit=1,sort=random] at @s if predicate {NS}:chance_50 run function {NS}:lula/tentar
""")
fn('lula/tentar', f"""
execute store result storage {NS}:tmp yaw int 1 run random value -180..179
execute store result storage {NS}:tmp d int 1 run random value 70..120
function {NS}:lula/tentar_pos with storage {NS}:tmp
""")
fn('lula/tentar_pos', f"""
$execute rotated $(yaw) 0 positioned ^ ^ ^$(d) positioned ~ 20 ~ if biome ~ ~ ~ #{NS}:lula if block ~ ~5 ~ #{NS}:agua if block ~ ~16 ~ #{NS}:agua if block ~ ~27 ~ #{NS}:agua rotated ~ 0 run function {NS}:lula/invocar
""")
j(f'data/{NS}/predicate/chance_10.json', {"condition": "minecraft:random_chance", "chance": 0.1})
j(f'data/{NS}/predicate/chance_50.json', {"condition": "minecraft:random_chance", "chance": 0.5})

# ovos de spawn: ovo vanilla com modelo/nome próprios que cria um suporte invisível com tag (sem aparecer mob vanilla)
OVOS = [('lula_colossal', 'squid_spawn_egg', 'red')]
fn('ovos/dar', '''
give @s megalo:ovo_lula_colossal 1
''')
fn('ovos/pedir', f'''
execute if entity @s[gamemode=creative] run function {NS}:ovos/dar
execute if entity @s[gamemode=creative] run give @s megalo:carro 1
execute if entity @s[gamemode=creative] run give @s megalo:submarino 1
execute unless entity @s[gamemode=creative] run tellraw @s {{translate:"msg.megalo.so_criativo",fallback:"Creative mode only.",color:"red"}}
scoreboard players set @s megalo_ovos 0
''')
fn('lula/do_ovo', f"""
# na água: o corpo fica à altura onde usaste o ovo; em terra: pousada no chão
execute if block ~ ~ ~ #{NS}:agua positioned ~ ~-16 ~ rotated ~ 0 run return run function {NS}:lula/invocar
execute positioned ~ ~-9 ~ rotated ~ 0 run function {NS}:lula/invocar
""")
fn('lula/teste', f"""
# /function {NS}:lula/teste  -> invoca a Lula Colossal 50 blocos à tua frente, ao teu nível
execute rotated ~ 0 positioned ^ ^-16 ^50 run function {NS}:lula/invocar
""")

# ======================= step assist (Shift + Saltar liga/desliga) =======================
j(f'data/{NS}/predicate/input/combo_passo.json', {"condition": "minecraft:entity_properties", "entity": "this",
    "predicate": {"type_specific": {"type": "minecraft:player", "input": {"sneak": True, "jump": True}}}})
fn('passo/verificar', f'''
execute if predicate {NS}:input/combo_passo unless entity @s[tag=mg_combo] unless predicate {NS}:a_conduzir run function {NS}:passo/alternar
execute if predicate {NS}:input/combo_passo run return run tag @s add mg_combo
tag @s remove mg_combo
''')
fn('passo/alternar', f'''
tag @s add mg_combo
execute if entity @s[tag=mg_passo] run return run function {NS}:passo/desligar
tag @s add mg_passo
attribute @s minecraft:step_height modifier add {NS}:passo 0.65 add_value
title @s actionbar {{translate:"msg.megalo.passo_on",color:"green"}}
playsound minecraft:block.note_block.pling master @s ~ ~ ~ 0.6 1.6
''')
fn('passo/desligar', f'''
tag @s remove mg_passo
attribute @s minecraft:step_height modifier remove {NS}:passo
title @s actionbar {{translate:"msg.megalo.passo_off",color:"gray"}}
playsound minecraft:block.note_block.pling master @s ~ ~ ~ 0.6 0.8
''')

# ======================= loot =======================


def item(nome, w, lo=1, hi=1):
    e = {"type": "minecraft:item", "name": f"minecraft:{nome}", "weight": w}
    if hi > 1:
        e["functions"] = [{"function": "minecraft:set_count", "count": {"type": "minecraft:uniform", "min": float(lo), "max": float(hi)}}]
    return e


def fixo(nome, lo, hi):
    return {"rolls": 1.0, "entries": [item(nome, 1, lo, hi)]}


j(f'data/{NS}/loot_table/chests/estacao.json', {"type": "minecraft:chest", "pools": [
    fixo('wheat_seeds', 8, 14), fixo('torch', 16, 32), fixo('oak_boat', 1, 1), fixo('bread', 6, 10),
    {"rolls": {"type": "minecraft:uniform", "min": 4.0, "max": 6.0}, "entries": [
        item('iron_ingot', 8, 3, 8), item('coal', 8, 6, 12), item('bone_meal', 6, 4, 10),
        item('oak_sapling', 6, 2, 4), item('jungle_sapling', 4, 2, 4), item('water_bucket', 3),
        item('iron_pickaxe', 3), item('iron_axe', 3), item('iron_shovel', 3), item('iron_hoe', 4),
        item('map', 4), item('glow_berries', 4, 3, 6), item('sugar_cane', 4, 2, 5)]}]})
j(f'data/{NS}/loot_table/chests/mantimentos.json', {"type": "minecraft:chest", "pools": [
    fixo('carrot', 4, 8), fixo('potato', 4, 8), fixo('beetroot_seeds', 4, 8), fixo('melon_seeds', 2, 4),
    fixo('pumpkin_seeds', 2, 4), fixo('baked_potato', 6, 12), fixo('apple', 3, 6)]})

# ======================= textos =======================
BIOMAS_PT = {"floresta_jurassica": "Floresta Jurássica", "vale_nebuloso": "Vale Nebuloso", "planalto_mistico": "Planalto Místico",
    "fossa_abissal": "Fossa Abissal", "oceano_antigo": "Oceano Antigo", "picos_rochosos": "Picos Rochosos",
    "montanhas_geladas": "Montanhas Geladas", "tundra_gelada": "Tundra Gelada", "mar_glacial": "Mar Glacial",
    "deserto_colossal": "Deserto Colossal", "canions": "Canhões Escarlate", "savana_ancestral": "Savana Ancestral", "rio_largo": "Rio Largo"}
BIOMAS_EN = {"floresta_jurassica": "Jurassic Forest", "vale_nebuloso": "Misty Valley", "planalto_mistico": "Mystic Plateau",
    "fossa_abissal": "Abyssal Trench", "oceano_antigo": "Ancient Ocean", "picos_rochosos": "Rocky Peaks",
    "montanhas_geladas": "Frozen Mountains", "tundra_gelada": "Frozen Tundra", "mar_glacial": "Glacial Sea",
    "deserto_colossal": "Colossal Desert", "canions": "Scarlet Canyons", "savana_ancestral": "Ancient Savanna", "rio_largo": "Wide River"}
pt = {f"biome.megalo.{k}": v for k, v in BIOMAS_PT.items()}
en = {f"biome.megalo.{k}": v for k, v in BIOMAS_EN.items()}
pt.update({
    "itemGroup.megalo.ymir": "Megalofobia: Ymir",
    "item.megalo.lula_colossal": "Lula Colossal", "item.megalo.carro": "Carro Todo-o-Terreno", "item.megalo.submarino": "Mini-Submarino",
    "item.megalo.diario": "Diário de Missão",
    "lore.megalo.criatura": "Criatura do planeta Ymir", "lore.megalo.veiculo": "Veículo do planeta Ymir",
    "lore.megalo.controlos": "Clique direito: entrar · Shift: sair · Shift + soco: recolher",
    "lore.megalo.tingir": "Junta com um corante na bancada para mudar a cor",
    "msg.megalo.portal": "O portal não reage. A energia deste planeta é instável.",
    "msg.megalo.base_protegida": "Cápsula de Pesquisa — estrutura protegida",
    "msg.megalo.a_preparar": "A preparar a cápsula de pesquisa...",
    "msg.megalo.dia1": "Dia 1 — Missão de exploração",
    "msg.megalo.so_criativo": "Os ovos de spawn só estão disponíveis no modo criativo.",
    "msg.megalo.passo_on": "Assistência de passo: LIGADA", "msg.megalo.passo_off": "Assistência de passo: DESLIGADA",
    "msg.megalo.passo_dica": "Dica: Shift + Saltar liga/desliga a assistência de passo (sobes 1 bloco sem saltar).",
    "cena.megalo.l1": "Acordaste.", "cena.megalo.l2": "Bem-vindo a Ymir.",
    "cena.megalo.l3": "Sou a Lyra, a tua assistente de viagem.",
    "cena.megalo.l4": "A cápsula caiu inteira. É o teu abrigo e laboratório.",
    "cena.megalo.l5": "A tua missão: explorar este mundo colossal.",
    "livro.megalo.p1": "Diário de Missão — Dia 1\n\nPlaneta: YMIR\n\nAcordaste depois da queda. A Cápsula de Pesquisa é o teu abrigo: módulos de descanso em cima, laboratório em baixo.",
    "livro.megalo.p2": "A CÁPSULA\n\nA estrutura está protegida: podes usar portas, baús, camas e bancadas, mas não partir os blocos.\n\nNos cacifos há mantimentos e sementes. Cultiva fora da cápsula.",
    "livro.megalo.p3": "AVISOS\n\nNão há animais neste planeta. A comida vem das plantações.\n\nOs portais não funcionam aqui.\n\nShift + Saltar: assistência de passo.",
    "livro.megalo.p4": "SONAR\n\nAlgo com quase 100 blocos de comprimento nada nos oceanos profundos.\n\nNão mergulhes sozinho.",
})
en.update({
    "itemGroup.megalo.ymir": "Megalophobia: Ymir",
    "item.megalo.lula_colossal": "Colossal Squid", "item.megalo.carro": "All-Terrain Buggy", "item.megalo.submarino": "Mini Submarine",
    "item.megalo.diario": "Mission Log",
    "lore.megalo.criatura": "Creature of planet Ymir", "lore.megalo.veiculo": "Vehicle of planet Ymir",
    "lore.megalo.controlos": "Right-click: enter · Shift: exit · Shift + punch: pick up",
    "lore.megalo.tingir": "Combine with a dye in a crafting table to recolor",
    "msg.megalo.portal": "The portal does not respond. This planet's energy is unstable.",
    "msg.megalo.base_protegida": "Research Pod — protected structure",
    "msg.megalo.a_preparar": "Preparing the research pod...",
    "msg.megalo.dia1": "Day 1 — Exploration mission",
    "msg.megalo.so_criativo": "Spawn eggs are only available in creative mode.",
    "msg.megalo.passo_on": "Step assist: ON", "msg.megalo.passo_off": "Step assist: OFF",
    "msg.megalo.passo_dica": "Tip: Shift + Jump toggles step assist (walk up 1 block without jumping).",
    "cena.megalo.l1": "You're awake.", "cena.megalo.l2": "Welcome to Ymir.",
    "cena.megalo.l3": "I'm Lyra, your travel assistant.",
    "cena.megalo.l4": "The pod landed in one piece. It's your shelter and lab.",
    "cena.megalo.l5": "Your mission: explore this colossal world.",
    "livro.megalo.p1": "Mission Log — Day 1\n\nPlanet: YMIR\n\nYou woke up after the crash. The Research Pod is your shelter: rest modules upstairs, lab downstairs.",
    "livro.megalo.p2": "THE POD\n\nThe structure is protected: you can use doors, chests, beds and workstations, but not break blocks.\n\nThe lockers hold supplies and seeds. Farm outside the pod.",
    "livro.megalo.p3": "WARNINGS\n\nThere are no animals on this planet. Food comes from farming.\n\nPortals don't work here.\n\nShift + Jump: step assist.",
    "livro.megalo.p4": "SONAR\n\nSomething almost 100 blocks long swims in the deep oceans.\n\nDon't dive alone.",
})
for lang, d in [('pt_pt', pt), ('pt_br', pt), ('en_us', en)]:
    j(f'assets/{NS}/lang/{lang}.json', d)

j('fabric.mod.json', {
    "schemaVersion": 1, "id": "megalofobia", "version": "0.6.0",
    "name": "Megalofobia: Planeta Ymir",
    "description": "Acordas no planeta Ymir: um mundo colossal, sem mobs vanilla, com uma estação de pesquisa protegida e uma Lula Colossal de 100 blocos nas fossas oceânicas.",
    "authors": ["Nicolau"], "license": "All-Rights-Reserved", "icon": "assets/megalofobia/icon.png",
    "environment": "*",
    "depends": {"fabricloader": ">=0.16.0", "minecraft": "~26.2", "fabric-api": "*"}})
print('funcs ok')
