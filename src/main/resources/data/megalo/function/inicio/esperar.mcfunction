scoreboard players add @s mg_cena 1
execute if data storage megalo:estado {base:1b} run return run function megalo:inicio/pronto
execute unless score @s mg_cena matches 40.. run return 0
title @s actionbar {translate:"msg.megalo.a_preparar",color:"gray"}
execute if score @s mg_cena matches ..600 unless loaded ~48 ~ ~48 run return 0
execute if score @s mg_cena matches ..600 unless loaded ~-48 ~ ~-48 run return 0
execute if score @s mg_cena matches ..600 unless loaded ~48 ~ ~-48 run return 0
execute if score @s mg_cena matches ..600 unless loaded ~-48 ~ ~48 run return 0
execute if loaded ~ ~ ~ run function megalo:inicio/construir
