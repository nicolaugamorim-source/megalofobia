scoreboard players add @s mg_cena 1
execute if score @s mg_cena matches 200.. run return run function megalo:cena/acabar
execute store result storage megalo:tmp t int 1 run scoreboard players get @s mg_cena
function megalo:cena/mover with storage megalo:tmp
execute if score @s mg_cena matches 2 run spectate @e[type=item_display,tag=mg_cam,limit=1,sort=nearest] @s
execute if score @s mg_cena matches 40 run spectate @e[type=item_display,tag=mg_cam,limit=1,sort=nearest] @s
execute if score @s mg_cena matches 100 run spectate @e[type=item_display,tag=mg_cam,limit=1,sort=nearest] @s
execute if score @s mg_cena matches 30 run playsound minecraft:ambient.cave master @s ~ ~ ~ 0.7 0.5
execute if score @s mg_cena matches 12 run title @s subtitle {text:"",extra:[{text:"LYRA  ",color:"aqua",bold:true},{translate:"cena.megalo.l1",color:"white"}]}
execute if score @s mg_cena matches 12 run title @s title {text:""}
execute if score @s mg_cena matches 40 run title @s subtitle {text:"",extra:[{text:"LYRA  ",color:"aqua",bold:true},{translate:"cena.megalo.l2",color:"white"}]}
execute if score @s mg_cena matches 40 run title @s title {text:""}
execute if score @s mg_cena matches 75 run title @s subtitle {text:"",extra:[{text:"LYRA  ",color:"aqua",bold:true},{translate:"cena.megalo.l3",color:"white"}]}
execute if score @s mg_cena matches 75 run title @s title {text:""}
execute if score @s mg_cena matches 120 run title @s subtitle {text:"",extra:[{text:"LYRA  ",color:"aqua",bold:true},{translate:"cena.megalo.l4",color:"white"}]}
execute if score @s mg_cena matches 120 run title @s title {text:""}
execute if score @s mg_cena matches 165 run title @s subtitle {text:"",extra:[{text:"LYRA  ",color:"aqua",bold:true},{translate:"cena.megalo.l5",color:"white"}]}
execute if score @s mg_cena matches 165 run title @s title {text:""}
