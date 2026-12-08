tag @s add mg_combo
execute if entity @s[tag=mg_passo] run return run function megalo:passo/desligar
tag @s add mg_passo
attribute @s minecraft:step_height modifier add megalo:passo 0.65 add_value
title @s actionbar {translate:"msg.megalo.passo_on",color:"green"}
playsound minecraft:block.note_block.pling master @s ~ ~ ~ 0.6 1.6
