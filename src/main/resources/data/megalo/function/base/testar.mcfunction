execute positioned ~-8 ~ ~-8 unless loaded ~ ~ ~ run return 0
execute positioned ~4 ~ ~-8 unless loaded ~ ~ ~ run return 0
execute positioned ~15 ~ ~-4 unless loaded ~ ~ ~ run return 0
execute positioned ~-8 ~ ~1 unless loaded ~ ~ ~ run return 0
execute positioned ~4 ~ ~1 unless loaded ~ ~ ~ run return 0
execute positioned ~15 ~ ~1 unless loaded ~ ~ ~ run return 0
execute positioned ~-8 ~ ~10 unless loaded ~ ~ ~ run return 0
execute positioned ~4 ~ ~10 unless loaded ~ ~ ~ run return 0
execute positioned ~15 ~ ~6 unless loaded ~ ~ ~ run return 0
execute positioned ~-8 ~ ~-8 positioned over motion_blocking_no_leaves run summon marker ~ ~ ~ {Tags:["mg_h"]}
execute positioned ~4 ~ ~-8 positioned over motion_blocking_no_leaves run summon marker ~ ~ ~ {Tags:["mg_h"]}
execute positioned ~15 ~ ~-4 positioned over motion_blocking_no_leaves run summon marker ~ ~ ~ {Tags:["mg_h"]}
execute positioned ~-8 ~ ~1 positioned over motion_blocking_no_leaves run summon marker ~ ~ ~ {Tags:["mg_h"]}
execute positioned ~4 ~ ~1 positioned over motion_blocking_no_leaves run summon marker ~ ~ ~ {Tags:["mg_h"]}
execute positioned ~15 ~ ~1 positioned over motion_blocking_no_leaves run summon marker ~ ~ ~ {Tags:["mg_h"]}
execute positioned ~-8 ~ ~10 positioned over motion_blocking_no_leaves run summon marker ~ ~ ~ {Tags:["mg_h"]}
execute positioned ~4 ~ ~10 positioned over motion_blocking_no_leaves run summon marker ~ ~ ~ {Tags:["mg_h"]}
execute positioned ~15 ~ ~6 positioned over motion_blocking_no_leaves run summon marker ~ ~ ~ {Tags:["mg_h"]}
execute as @e[type=marker,tag=mg_h] store result score @s mg_tmp run data get entity @s Pos[1]
scoreboard players set #max mg_tmp -9999
scoreboard players set #min mg_tmp 9999
scoreboard players operation #max mg_tmp > @e[type=marker,tag=mg_h] mg_tmp
scoreboard players operation #min mg_tmp < @e[type=marker,tag=mg_h] mg_tmp
kill @e[type=marker,tag=mg_h]
scoreboard players operation #dif mg_tmp = #max mg_tmp
scoreboard players operation #dif mg_tmp -= #min mg_tmp
execute unless score #dif mg_tmp matches ..4 run return 0
execute unless score #min mg_tmp matches 66.. run return 0
execute positioned over motion_blocking_no_leaves if block ~ ~-1 ~ #megalo:agua run return 0
execute positioned over motion_blocking_no_leaves if block ~ ~-1 ~ #minecraft:logs run return 0
scoreboard players operation #y mg_tmp = #max mg_tmp
scoreboard players operation #y mg_tmp += #min mg_tmp
scoreboard players set #2 mg_tmp 2
scoreboard players operation #y mg_tmp /= #2 mg_tmp
scoreboard players add #y mg_tmp 1
execute store result storage megalo:tmp y int 1 run scoreboard players get #y mg_tmp
function megalo:base/marcar with storage megalo:tmp
scoreboard players set #achou mg_tmp 1
