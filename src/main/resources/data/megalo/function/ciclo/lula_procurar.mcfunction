schedule function megalo:ciclo/lula_procurar 200t replace
execute unless entity @e[type=item_display,tag=mg_lula] as @a[gamemode=!spectator,tag=!mg_cena,limit=1,sort=random] at @s if predicate megalo:chance_50 run function megalo:lula/tentar
