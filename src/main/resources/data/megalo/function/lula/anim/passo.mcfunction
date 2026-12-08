scoreboard players set #anim mg_tmp 0
execute store result score #f mg_tmp run data get storage megalo:anim f
scoreboard players add #f mg_tmp 1
execute if score #f mg_tmp matches 24.. run scoreboard players set #f mg_tmp 0
execute store result storage megalo:anim f int 1 run scoreboard players get #f mg_tmp
execute as @e[type=item_display,tag=mg_lula_p] run function megalo:lula/anim/parte
