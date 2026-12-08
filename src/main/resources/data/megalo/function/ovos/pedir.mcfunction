execute if entity @s[gamemode=creative] run function megalo:ovos/dar
execute if entity @s[gamemode=creative] run give @s megalo:carro 1
execute if entity @s[gamemode=creative] run give @s megalo:submarino 1
execute unless entity @s[gamemode=creative] run tellraw @s {translate:"msg.megalo.so_criativo",fallback:"Creative mode only.",color:"red"}
scoreboard players set @s megalo_ovos 0
