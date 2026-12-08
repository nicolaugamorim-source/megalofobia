# cutscene (por jogador)
execute as @a[tag=mg_cena] at @s run function megalo:cena/tick
execute as @a[tag=mg_espera] at @s run function megalo:inicio/esperar
execute as @a run function megalo:passo/verificar
# ovos de spawn usados
# /trigger megalo_ovos
execute as @a[scores={megalo_ovos=1..}] run function megalo:ovos/pedir
scoreboard players enable @a megalo_ovos
# animação da lula (um frame a cada 4 ticks)
scoreboard players add #anim mg_tmp 1
execute if score #anim mg_tmp matches 4.. run function megalo:lula/anim/passo
