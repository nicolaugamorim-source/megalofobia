execute unless entity @a[distance=..400] run return run function megalo:lula/remover
# rumo: jogador próximo (com desvio para circular à volta) ou deriva aleatória
execute if entity @a[distance=..140,gamemode=!spectator] run rotate @s facing entity @p[gamemode=!spectator]
execute if entity @a[distance=..140,gamemode=!spectator] run rotate @s ~35 0
execute unless entity @a[distance=..140,gamemode=!spectator] if predicate megalo:chance_10 run function megalo:lula/virar_aleatorio
rotate @s ~ 0
# profundidade: o eixo do corpo fica 16 blocos acima da raiz
execute unless block ~ ~27 ~ #megalo:agua run tp @s ~ ~-0.6 ~
execute unless block ~ ~5 ~ #megalo:agua run tp @s ~ ~0.6 ~
# avança só com água à frente
execute if block ^ ^16 ^22 #megalo:agua if block ^ ^7 ^16 #megalo:agua if block ^ ^25 ^16 #megalo:agua run tp @s ^ ^ ^0.9
execute unless block ^ ^16 ^22 #megalo:agua run rotate @s ~70 0
execute rotated as @s on passengers run rotate @s ~ 0
# tentáculos agarram quem estiver demasiado perto
execute positioned ^ ^16 ^-18 as @a[distance=..16,gamemode=!creative,gamemode=!spectator] run function megalo:lula/agarrar
execute if predicate megalo:chance_10 if predicate megalo:chance_50 run playsound minecraft:entity.elder_guardian.ambient hostile @a[distance=..120] ~ ~16 ~ 4 0.3
