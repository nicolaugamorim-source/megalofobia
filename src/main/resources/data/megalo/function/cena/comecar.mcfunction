function megalo:cena/caminho
tag @s add mg_cena
tag @s remove mg_era_criativo
execute if entity @s[gamemode=creative] run tag @s add mg_era_criativo
tag @s remove mg_adv
scoreboard players set @s mg_cena 0
gamemode spectator @s
effect give @s minecraft:blindness 2 0 true
title @s times 5 40 8
execute at @e[type=marker,tag=megalo_base,limit=1] run summon minecraft:item_display ~70 ~70 ~75 {Tags:["mg_cam"],teleport_duration:2}
playsound minecraft:block.beacon.activate master @s ~ ~ ~ 1 0.6
