scoreboard objectives add mg_idx dummy
scoreboard objectives add mg_cena dummy
scoreboard objectives add mg_tmp dummy
scoreboard objectives add megalo_ovos trigger
scoreboard objectives add mg_vel dummy
function megalo:lula/anim/carregar
execute unless data storage megalo:anim f run data modify storage megalo:anim f set value 0
gamerule spawn_phantoms false
gamerule spawn_patrols false
gamerule spawn_wandering_traders false
gamerule spawn_wardens false
gamerule allow_entering_nether_using_portals false
schedule function megalo:ciclo/segundo 20t replace
schedule function megalo:ciclo/lula_ia 20t replace
schedule function megalo:ciclo/lula_procurar 200t replace
