spectate
kill @e[type=item_display,tag=mg_cam]
tag @s remove mg_cena
execute if entity @s[tag=mg_era_criativo] run gamemode creative @s
execute unless entity @s[tag=mg_era_criativo] run gamemode survival @s
execute at @e[type=marker,tag=megalo_base,limit=1] if entity @e[type=marker,tag=megalo_base,y=-40,dy=3000] run tp @s ~ ~ ~ 180 0
title @s times 10 60 20
title @s subtitle {translate:"msg.megalo.dia1",color:"gray"}
title @s title {text:"YMIR",color:"gold",bold:true}
playsound minecraft:block.beacon.power_select master @s ~ ~ ~ 1 0.8
function megalo:inicio/kit
execute if entity @s[gamemode=creative] run function megalo:ovos/dar
