schedule function megalo:ciclo/segundo 20t replace
# 1) nenhum mob vanilla no planeta (removidos sem drops)
execute as @e[type=#megalo:vanilla,tag=!mg_veic] run function megalo:regras/remover_mob
# 2) portais do Nether e do End não funcionam
execute as @a at @s run function megalo:regras/portais
# 3) estação inquebrável: modo Aventura dentro da zona da base
# (a proteção da base é feita pelo Java: blocos inquebráveis sem modo Aventura)
execute as @a[tag=mg_adv,gamemode=adventure] run gamemode survival @s
tag @a remove mg_adv
